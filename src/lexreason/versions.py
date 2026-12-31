"""Selection of the version of a provision that applied on the day of a fact.

The selection names exactly one version or the reason why it names none. It never falls back
to the current text, to another date or to the most similar interval.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from bb_contracts import CalendarDay, Digest, EvidenceId, Timestamp

from lexreason.case import DATES, Case, FactKey, FactState, ReviewState, _match
from lexreason.snapshots import Ledger

_NAME = re.compile(r"(?=.{1,128}$)[a-z0-9]+(?:[/-][a-z0-9]+)*")


class Reason(StrEnum):
    """Why no version was selected."""

    UNKNOWN_DATE = "unknown_date"
    DISPUTED_DATE = "disputed_date"
    MISSING_VERSION = "missing_version"
    UNREVIEWED_VERSION = "unreviewed_version"
    OVERLAPPING_VERSIONS = "overlapping_versions"
    MISSING_SOURCE = "missing_source"


_QUESTIONS = frozenset({Reason.UNKNOWN_DATE, Reason.DISPUTED_DATE})


@dataclass(frozen=True, slots=True)
class Version:
    """Version of a provision with its period of validity.

    Both intervals are half-open. The first day or moment belongs to the interval, and the
    end does not.

    Attributes:
        id: Name of the version.
        provision: Address of the provision, for example `bgb/par-477`.
        jurisdiction: Legal system, for example `DE`.
        valid_from: First day on which the version applied.
        valid_to: First day on which it no longer applied, or `None` without a known end.
        known_from: Time at which this record was added.
        known_to: Time at which it was replaced by a corrected record, or `None`.
        snapshot: Identity of the snapshot that contains the text of this version.
        evidence_ids: Evidence for the interval. The snapshot alone does not prove it.
        review: Only a reviewed interval can be selected.
    """

    id: str
    provision: str
    jurisdiction: str
    valid_from: date
    valid_to: date | None
    known_from: Timestamp
    known_to: Timestamp | None
    snapshot: Digest
    evidence_ids: frozenset[EvidenceId]
    review: ReviewState

    def __post_init__(self) -> None:
        _match(_NAME, self.id, "id")
        _match(_NAME, self.provision, "provision")
        CalendarDay(self.valid_from, self.jurisdiction)
        if self.valid_to is not None:
            CalendarDay(self.valid_to, self.jurisdiction)
            if self.valid_to <= self.valid_from:
                raise ValueError(f"{self.id}: valid_to is not after valid_from")
        if self.known_to is not None and self.known_to.moment <= self.known_from.moment:
            raise ValueError(f"{self.id}: known_to is not after known_from")
        if self.review is ReviewState.REVIEWED and not self.evidence_ids:
            raise ValueError(f"{self.id}: a reviewed interval needs evidence")

    def applies_on(self, day: CalendarDay) -> bool:
        """Return whether the version applied on this day in this legal system."""
        return (
            self.jurisdiction == day.jurisdiction
            and self.valid_from <= day.day
            and (self.valid_to is None or day.day < self.valid_to)
        )

    def known_at(self, time: Timestamp) -> bool:
        """Return whether the record was in use at this time."""
        return self.known_from.moment <= time.moment and (
            self.known_to is None or time.moment < self.known_to.moment
        )


@dataclass(frozen=True, slots=True)
class Selection:
    """Exactly one version or exactly one reason.

    Attributes:
        date_key: Fact whose day decided the selection.
        date_state: State of this fact. The selection is conditional on a reported day.
        version_id: Selected version, or `None`.
        reason_code: Reason for the abstention, or `None`.
        evidence_ids: Evidence for the intervals that led to the result.
    """

    date_key: FactKey
    date_state: FactState
    version_id: str | None = None
    reason_code: Reason | None = None
    evidence_ids: frozenset[EvidenceId] = frozenset()

    def __post_init__(self) -> None:
        if (self.version_id is None) == (self.reason_code is None):
            raise ValueError("a selection has either a version or a reason")

    @property
    def question(self) -> FactKey | None:
        """The fact to ask for, or `None` if an answer would not change the result."""
        return self.date_key if self.reason_code in _QUESTIONS else None


def select_version(  # noqa: PLR0911, PLR0913
    case: Case,
    date_key: FactKey,
    provision: str,
    *,
    versions: Iterable[Version],
    ledgers: Iterable[Ledger],
    known_at: Timestamp,
) -> Selection:
    """Select the version of a provision that applied on the day of a fact.

    Args:
        case: Case file.
        date_key: Fact whose day decides. The caller has to name it, because the contract
            and the delivery can lead to different versions.
        provision: Exact address of the provision.
        versions: All recorded versions. Those of other provisions are ignored.
        ledgers: Ledgers of the sources. Only a snapshot that was active at `known_at`
            can supply a text.
        known_at: State of knowledge. Later records and activations are ignored.

    Raises:
        ValueError: If `date_key` does not name a date or the address is malformed.
    """
    if date_key not in DATES:
        raise ValueError(f"{date_key} is not a date")
    _match(_NAME, provision, "provision")
    fact = case.fact(date_key)

    def abstain(reason: Reason, found: Iterable[Version] = ()) -> Selection:
        return Selection(date_key, fact.state, None, reason, _evidence(found))

    if not isinstance(fact.value, date):
        return abstain(Reason.UNKNOWN_DATE)
    if date_key in case.disputed:
        return abstain(Reason.DISPUTED_DATE)
    day = CalendarDay(fact.value, case.jurisdiction)
    found = [
        version
        for version in versions
        if version.provision == provision and version.known_at(known_at) and version.applies_on(day)
    ]
    reviewed = [version for version in found if version.review is ReviewState.REVIEWED]
    if not found:
        return abstain(Reason.MISSING_VERSION)
    if not reviewed:
        return abstain(Reason.UNREVIEWED_VERSION, found)
    if len(reviewed) > 1:
        return abstain(Reason.OVERLAPPING_VERSIONS, reviewed)
    active = [ledger.active_at(known_at) for ledger in ledgers]
    if all(snapshot is None or snapshot.id != reviewed[0].snapshot for snapshot in active):
        return abstain(Reason.MISSING_SOURCE, reviewed)
    return Selection(date_key, fact.state, reviewed[0].id, None, _evidence(reviewed))


def _evidence(versions: Iterable[Version]) -> frozenset[EvidenceId]:
    return frozenset(id_ for version in versions for id_ in version.evidence_ids)
