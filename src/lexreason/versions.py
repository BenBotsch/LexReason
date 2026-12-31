"""Selection of the version of a provision that applied on the day of a fact.

The selection names exactly one version or the reason why it names none. It never falls back
to the current text, to another date or to the most similar interval.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from itertools import groupby

from bb_contracts import CalendarDay, Digest, EvidenceId, Timestamp

from lexreason.case import ADDRESS, DATES, Case, FactKey, FactState, ReviewState, _match
from lexreason.snapshots import Ledger
from lexreason.transitions import TransitionalRule, in_use


class Reason(StrEnum):
    """Why no version was selected."""

    UNKNOWN_DATE = "unknown_date"
    DISPUTED_DATE = "disputed_date"
    MISSING_VERSION = "missing_version"
    UNREVIEWED_VERSION = "unreviewed_version"
    OVERLAPPING_VERSIONS = "overlapping_versions"
    MISSING_SOURCE = "missing_source"
    MISSING_HISTORICAL_SOURCE = "missing_historical_source"
    UNREVIEWED_RULE = "unreviewed_rule"
    CONFLICTING_RULES = "conflicting_rules"
    UNKNOWN_FINANCING = "unknown_financing"
    FINANCED_PURCHASE = "financed_purchase"
    UNKNOWN_STATUS = "unknown_status"
    PARTLY_APPLICABLE_VERSION = "partly_applicable_version"


_QUESTIONS = frozenset({Reason.UNKNOWN_DATE, Reason.DISPUTED_DATE})

# Art. 229 § 71 EGBGB keeps the earlier law for linked purchases from before this day. Its
# order with § 72 is open, so no version is selected for them.
_CREDIT_REFORM = date(2026, 11, 20)
_CREDIT_LAWS = frozenset({"bgb", "bgbeg"})

# Art. 229 § 72 sentence 2 EGBGB: between businesses, repairability in § 434 (3) sentence 2 BGB
# counts only after the last of these days. The addresses are those that contain the sentence.
_REPAIRABILITY_FIRST = date(2026, 7, 31)
_REPAIRABILITY_LAST = date(2027, 12, 31)
_REPAIRABILITY = frozenset({"bgb/par-434", "bgb/par-434/abs-3", "bgb/par-434/abs-3/satz-2"})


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
        _match(ADDRESS, self.id, "id")
        _match(ADDRESS, self.provision, "provision")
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
        return in_use(self.known_from, self.known_to, time)


@dataclass(frozen=True, slots=True)
class Selection:
    """Exactly one version or exactly one reason.

    Attributes:
        date_key: Fact whose day decided the selection.
        date_state: State of this fact. The selection is conditional on a reported day.
        version_id: Selected version, or `None`.
        reason_code: Reason for the abstention, or `None`.
        evidence_ids: Evidence for the intervals that led to the result.
        rule_id: Transitional rule that led to the result, or `None`.
        open_fact: Unknown or disputed fact other than a date that led to the abstention.
    """

    date_key: FactKey
    date_state: FactState
    version_id: str | None = None
    reason_code: Reason | None = None
    evidence_ids: frozenset[EvidenceId] = frozenset()
    rule_id: str | None = None
    open_fact: FactKey | None = None

    def __post_init__(self) -> None:
        if (self.version_id is None) == (self.reason_code is None):
            raise ValueError("a selection has either a version or a reason")

    @property
    def question(self) -> FactKey | None:
        """The fact to ask for, or `None` if an answer would not change the result."""
        return self.date_key if self.reason_code in _QUESTIONS else self.open_fact


def select_version(  # noqa: PLR0913
    case: Case,
    date_key: FactKey,
    provision: str,
    *,
    versions: Iterable[Version],
    rules: Iterable[TransitionalRule],
    ledgers: Iterable[Ledger],
    known_at: Timestamp,
) -> Selection:
    """Select the version of a provision that applies to a case.

    Transitional rules are examined first, in the order of their priority. The day of the
    fact is compared with the periods of validity only if no rule applies. A version of the BGB
    or the EGBGB is withheld at the end if the purchase was or may have been financed and the
    contract is not known to be from 20 November 2026 or later. A version that contains § 434 (3)
    sentence 2 BGB is withheld if the contract is or may be one between businesses from 31 July
    2026 up to and including 31 December 2027.

    Args:
        case: Case file.
        date_key: Fact whose day decides without a rule. The caller has to name it, because
            the contract and the delivery can lead to different versions. A rule names its
            own fact.
        provision: Exact address of the provision.
        versions: All recorded versions. Those of other provisions are ignored.
        rules: All recorded transitional rules. An unreviewed one leads to abstention
            wherever it would decide.
        ledgers: Ledgers of the sources. Only a snapshot that was active at `known_at`
            can supply a text.
        known_at: State of knowledge. Later records and activations are ignored.

    Raises:
        ValueError: If `date_key` does not name a date or the address is malformed.
    """
    if date_key not in DATES:
        raise ValueError(f"{date_key} is not a date")
    _match(ADDRESS, provision, "provision")
    known = [item for item in versions if item.provision == provision and item.known_at(known_at)]
    snapshots = [ledger.active_at(known_at) for ledger in ledgers]
    active = {snapshot.id for snapshot in snapshots if snapshot is not None}
    concerned = [rule for rule in rules if rule.concerns(case, provision, known_at)]
    concerned.sort(key=lambda rule: rule.priority, reverse=True)
    for _, group in groupby(concerned, key=lambda rule: rule.priority):
        deciding = []
        for rule in group:
            day = _day_of(case, rule.date_key)
            if isinstance(day, Reason):
                return _abstain(case, rule.date_key, day, rule=rule)
            if day < rule.before:
                deciding.append((rule, day))
        if deciding:
            return _by_rule(case, deciding, known, active)
    day = _day_of(case, date_key)
    if isinstance(day, Reason):
        return _abstain(case, date_key, day)
    return _by_validity(case, date_key, day, known, active)


def _day_of(case: Case, key: FactKey) -> date | Reason:
    value = case.fact(key).value
    if not isinstance(value, date):
        return Reason.UNKNOWN_DATE
    return Reason.DISPUTED_DATE if key in case.disputed else value


def _by_rule(
    case: Case,
    deciding: list[tuple[TransitionalRule, date]],
    known: list[Version],
    active: set[Digest],
) -> Selection:
    """Apply the only rule of the highest priority that covers the case."""
    rule = deciding[0][0]
    if any(
        item.review is not ReviewState.REVIEWED or day < item.checked_from for item, day in deciding
    ):
        return _abstain(case, rule.date_key, Reason.UNREVIEWED_RULE, rule=rule)
    if len(deciding) > 1:
        return _abstain(case, rule.date_key, Reason.CONFLICTING_RULES, rule=rule)
    if rule.snapshot not in active:
        return _abstain(case, rule.date_key, Reason.MISSING_SOURCE, rule=rule)
    return _by_validity(case, rule.date_key, rule.as_of, known, active, rule)


def _by_validity(  # noqa: PLR0913, PLR0917
    case: Case,
    key: FactKey,
    day: date,
    known: list[Version],
    active: set[Digest],
    rule: TransitionalRule | None = None,
) -> Selection:
    """Select the only reviewed version that applied on this day."""
    found = [item for item in known if item.applies_on(CalendarDay(day, case.jurisdiction))]
    reviewed = [item for item in found if item.review is ReviewState.REVIEWED]
    if not found:
        reason = Reason.MISSING_VERSION if rule is None else Reason.MISSING_HISTORICAL_SOURCE
        return _abstain(case, key, reason, rule=rule)
    if not reviewed:
        return _abstain(case, key, Reason.UNREVIEWED_VERSION, found, rule)
    if len(reviewed) > 1:
        return _abstain(case, key, Reason.OVERLAPPING_VERSIONS, reviewed, rule)
    if reviewed[0].snapshot not in active:
        reason = Reason.MISSING_SOURCE if rule is None else Reason.MISSING_HISTORICAL_SOURCE
        return _abstain(case, key, reason, reviewed, rule)
    for check in (_financing, _repairability):
        withheld = check(case, key, reviewed[0].provision)
        if withheld is not None:
            decisive, reason, open_fact = withheld
            return _abstain(case, decisive, reason, reviewed, rule, open_fact)
    return Selection(
        date_key=key,
        date_state=case.fact(key).state,
        version_id=reviewed[0].id,
        evidence_ids=reviewed[0].evidence_ids,
        rule_id=None if rule is None else rule.id,
    )


# Decisive date, reason and the open fact, if it is not this date.
type _Withheld = tuple[FactKey, Reason, FactKey | None]


def _financing(case: Case, key: FactKey, provision: str) -> _Withheld | None:
    """Return why a version must not be used while the order of §§ 71 and 72 is open."""
    financed = case.fact(FactKey.FINANCED).value
    disputed = FactKey.FINANCED in case.disputed
    law = provision.split("/", maxsplit=1)[0]
    if law not in _CREDIT_LAWS or (financed is False and not disputed):
        return None
    day = _day_of(case, FactKey.CONTRACT_DATE)
    if isinstance(day, Reason):
        return FactKey.CONTRACT_DATE, day, None
    if day >= _CREDIT_REFORM:
        return None
    if financed is None or disputed:
        return key, Reason.UNKNOWN_FINANCING, FactKey.FINANCED
    return key, Reason.FINANCED_PURCHASE, None


def _repairability(case: Case, key: FactKey, provision: str) -> _Withheld | None:
    """Return why a version must not be used while one of its sentences may not fully apply."""
    if provision not in _REPAIRABILITY:
        return None
    parties = (FactKey.BUYER_STATUS, FactKey.SELLER_STATUS)
    certain = {name: case.fact(name).value for name in parties if name not in case.disputed}
    if "consumer" in certain.values():
        return None
    day = _day_of(case, FactKey.CONTRACT_DATE)
    if isinstance(day, Reason):
        return FactKey.CONTRACT_DATE, day, None
    if not _REPAIRABILITY_FIRST <= day <= _REPAIRABILITY_LAST:
        return None
    for name in parties:
        if certain.get(name) is None:
            return key, Reason.UNKNOWN_STATUS, name
    return key, Reason.PARTLY_APPLICABLE_VERSION, None


def _abstain(  # noqa: PLR0913, PLR0917
    case: Case,
    key: FactKey,
    reason: Reason,
    found: Iterable[Version] = (),
    rule: TransitionalRule | None = None,
    open_fact: FactKey | None = None,
) -> Selection:
    return Selection(
        date_key=key,
        date_state=case.fact(key).state,
        reason_code=reason,
        evidence_ids=frozenset(id_ for version in found for id_ in version.evidence_ids),
        rule_id=None if rule is None else rule.id,
        open_fact=open_fact,
    )
