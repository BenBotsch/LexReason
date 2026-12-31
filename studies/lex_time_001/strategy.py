"""Two variants that share one keyword search and differ in the choice of the version.

The search is deliberately simple. It is the smallest one that shows the effect of the
temporal selection and no baseline for the quality of a search, which follows in LX-02-01.
"""

import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from bb_bench import Abstention, Answer
from bb_contracts import CaseId, Digest, EvidenceId, GroupId, Reference, Timestamp

from lexreason import Case, Fact, FactKey, FactState, Goal, Party, ReviewState, Role
from lexreason.case import DATES
from lexreason.snapshots import Ledger, Snapshot, Source
from lexreason.transitions import TransitionalRule
from lexreason.versions import Version, select_version

NO_MATCH = "no_match"

_WORD = re.compile(r"\w+")
_NOW = Timestamp(datetime(2030, 1, 1, tzinfo=UTC))
_SOURCE = Source(
    id="fictional-mgb",
    publisher="Fictional publisher",
    document_uri="https://example.org/mgb.zip",
    schema_uri="https://example.org/mgb.dtd",
    terms_uri="https://example.org/terms",
    license_ref="MIT",
    allowed_uses=("testing",),
    coverage="fictional",
)
_SNAPSHOT = Snapshot(
    document=Digest("a" * 64),
    schema=Digest("b" * 64),
    parser=Reference("fictional", 1),
    document_uri=_SOURCE.document_uri,
    schema_uri=_SOURCE.schema_uri,
    retrieved_at=_NOW,
    revision="fictional",
    problem=None,
)
_LEDGER = Ledger(_SOURCE).add(_SNAPSHOT).confirm(_SNAPSHOT.id, _NOW)
_NOT_STORED = Digest("c" * 64)


@dataclass(frozen=True, slots=True)
class Law:
    """Fictional versions with their texts and transitional rules."""

    versions: tuple[Version, ...]
    texts: Mapping[str, str]
    rules: tuple[TransitionalRule, ...]

    @classmethod
    def load(cls, path: Path) -> "Law":
        """Read the versions and rules. All of them share one fictional snapshot."""
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            versions=tuple(_version(item) for item in data["versions"]),
            texts={item["id"]: item["text"] for item in data["versions"]},
            rules=tuple(
                TransitionalRule.from_json(
                    {
                        **item,
                        "known_from": _NOW.to_json(),
                        "known_to": None,
                        "snapshot": str(_SNAPSHOT.id),
                    }
                )
                for item in data["rules"]
            ),
        )


class KeywordSearch:
    """Search for the version whose text shares the most different words with a question."""

    def __init__(self, law: Law) -> None:
        self._entries = [(item, _words(law.texts[item.id])) for item in law.versions]

    def best(self, question: str) -> Version | None:
        """Return the best hit, or `None` if no word matches.

        The newest version wins a tie, as in a search of the current law.
        """
        words = _words(question)
        score, _, _, best = max(
            (len(words & text), item.valid_from, item.id, item) for item, text in self._entries
        )
        return best if score else None


class KeywordNewest:
    """Baseline that answers with the best hit and ignores all dates."""

    def __init__(self, path: Path) -> None:
        self._search = KeywordSearch(Law.load(path))

    def predict(self, data: Any, *, seed: int) -> Answer | Abstention:
        """Name the version of the best hit."""
        hit = self._search.best(data["question"])
        return Abstention(NO_MATCH) if hit is None else Answer(hit.id)


class KeywordTemporal:
    """Candidate that takes only the provision from the same hit and selects its version."""

    def __init__(self, path: Path) -> None:
        self._law = Law.load(path)
        self._search = KeywordSearch(self._law)

    def predict(self, data: Any, *, seed: int) -> Answer | Abstention:
        """Name the version that applied on the relevant day, or the reason for none."""
        hit = self._search.best(data["question"])
        if hit is None:
            return Abstention(NO_MATCH)
        selection = select_version(
            _case(data),
            FactKey(data["date_key"]),
            hit.provision,
            versions=self._law.versions,
            rules=self._law.rules,
            ledgers=(_LEDGER,),
            known_at=_NOW,
        )
        if selection.reason_code is not None:
            return Abstention(selection.reason_code.value, selection.evidence_ids)
        return Answer(selection.version_id, evidence_ids=selection.evidence_ids)


def _words(text: str) -> frozenset[str]:
    return frozenset(_WORD.findall(text.casefold()))


def _version(data: Mapping[str, Any]) -> Version:
    end = data["valid_to"]
    return Version(
        id=data["id"],
        provision=data["provision"],
        jurisdiction="DE",
        valid_from=date.fromisoformat(data["valid_from"]),
        valid_to=None if end is None else date.fromisoformat(end),
        known_from=_NOW,
        known_to=None,
        snapshot=_SNAPSHOT.id if data["stored"] else _NOT_STORED,
        evidence_ids=frozenset({EvidenceId(f"fictional-{data['id']}")}),
        review=ReviewState(data["review"]),
    )


def _case(data: Mapping[str, Any]) -> Case:
    """Build a case file from a question. Everything that the question leaves out is unknown."""
    return Case(
        case_id=CaseId("question"),
        family=GroupId("question"),
        jurisdiction=data["jurisdiction"],
        goals=(Goal.REPAIR,),
        parties=(Party("buyer-1", Role.BUYER, "-"), Party("seller-1", Role.SELLER, "-")),
        facts=tuple(_facts(data["facts"])),
        communication=(),
        evidence=(),
        missing_documents=(),
        disputed=tuple(FactKey(key) for key in data["disputed"]),
        review=ReviewState.DRAFT,
    )


def _facts(days: Mapping[str, str | None]) -> Iterable[Fact]:
    if unknown := days.keys() - DATES:
        raise ValueError(f"not a date: {sorted(unknown)}")
    for number, key in enumerate(FactKey, start=1):
        day = days.get(key.value)
        yield Fact(
            key,
            None if day is None else date.fromisoformat(day),
            FactState.UNKNOWN if day is None else FactState.REPORTED,
            f"answer-{number}",
        )
