"""The steps L0 to L4 over all versions of a fictional law.

All variants share the entries, the vectors, the budget and the form of the answer. L0 to
L2 ignore the facts of the case. L3 and L4 start from the ranking of L2.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime
from functools import cache, partial
from pathlib import Path
from typing import Any, NamedTuple

from bb_bench import Abstention, Answer
from bb_contracts import Digest, EvidenceId, Reference, Timestamp, digest_of

from lexreason import FactKey, ReviewState
from lexreason.dense import DenseSearch, FusedSearch, ModelManifest, Search, Vectors
from lexreason.gii import Document, Passage, Provision, split_sentences
from lexreason.ladder import Choose, Entry, History, Reading, section_of
from lexreason.links import Link, extract, load_links
from lexreason.retrieval import Budget, KeywordSearch, build_context
from lexreason.snapshots import Ledger, Snapshot, Source
from lexreason.transitions import TransitionalRule
from lexreason.versions import Version, select_version
from studies.lex_time_001.strategy import _case

NO_MATCH = "no_match"
VARIANTS = ("bm25", "dense", "fused", "temporal", "exceptions")

_NOW = Timestamp(datetime(2030, 1, 1, tzinfo=UTC))
_NOT_STORED = Digest("c" * 64)


@dataclass(frozen=True, slots=True)
class Law:
    """Fictional versions with their states, rules and entries.

    A state is the whole law on a day on which at least one version began. Each state is a
    source of its own with one snapshot, so a version has the snapshot of its first day.

    Attributes:
        versions: All versions in the order of the law.
        rules: Transitional rules.
        ledgers: One ledger for each state.
        entries: Units of all versions whose text is stored.
        documents: Parsed text of each state by the identity of its snapshot.
    """

    versions: tuple[Version, ...]
    rules: tuple[TransitionalRule, ...]
    ledgers: tuple[Ledger, ...]
    entries: tuple[Entry, ...]
    documents: Mapping[Digest, Document]

    @classmethod
    def load(cls, path: Path) -> "Law":
        """Read the versions and rules and build the states from them."""
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data["versions"]
        days = sorted({item["valid_from"] for item in items})
        states = {day: [item for item in items if _applies(item, day)] for day in days}
        ledgers = {day: _ledger(day, state) for day, state in states.items()}
        snapshots = {day: ledger.snapshots[0].id for day, ledger in ledgers.items()}
        versions = tuple(_version(item, snapshots) for item in items)
        return cls(
            versions=versions,
            rules=tuple(
                TransitionalRule.from_json(
                    {
                        **item,
                        "known_from": _NOW.to_json(),
                        "known_to": None,
                        "snapshot": str(snapshots[item["before"]]),
                    }
                )
                for item in data["rules"]
            ),
            ledgers=tuple(ledgers.values()),
            entries=tuple(
                Entry(version, address, item["heading"], text)
                for version, item in zip(versions, items, strict=True)
                for address, text in _paragraphs(item)
            ),
            documents={snapshots[day]: _document(state) for day, state in states.items()},
        )

    def drafts(self) -> tuple[Link, ...]:
        """Extract the links of each text from the state that supplies it."""
        supplied = {(version.provision, version.snapshot) for version in self.versions}
        return tuple(
            link
            for snapshot, document in self.documents.items()
            for link in extract(document, snapshot).links
            if (section_of(link.location.address), snapshot) in supplied
        )

    def choose(self, data: Any) -> Choose:
        """Return the selection of versions for a question."""
        select = partial(
            select_version,
            _case(data),
            FactKey(data["date_key"]),
            versions=self.versions,
            rules=self.rules,
            ledgers=self.ledgers,
            known_at=_NOW,
        )
        return cache(select)


class Step:
    """Search with the temporal selection and the exceptions as optional parts."""

    def __init__(self, variant: str, law: Law, parts: tuple[History, Search], budget: Budget):
        """Keep the parts.

        Args:
            variant: One of `VARIANTS`.
            law: Versions and rules.
            parts: Entries with their links, and the search over the same entries.
            budget: Limits of the protocol.
        """
        self._temporal = variant in {"temporal", "exceptions"}
        self._exceptions = variant == "exceptions"
        self._law, self._budget = law, budget
        self._history, self._search = parts

    def predict(self, data: Any, *, seed: int) -> Answer | Abstention:
        """Return the ranking and the context, or the reason for an abstention."""
        limit = self._budget.ranking
        depth = len(self._history.units) if self._temporal else limit
        hits = [hit.address for hit in self._search.search(data["question"], depth)]
        reading = Reading(tuple(hits))
        if self._temporal:
            choose = self._law.choose(data)
            reading = self._history.applicable(hits, choose, limit)
            if self._exceptions:
                reading = self._history.with_exceptions(reading, choose, limit)
        if reading.reason is not None:
            return Abstention(reading.reason.value)
        if not reading.ranking:
            return Abstention(NO_MATCH)
        context = build_context(reading.ranking, self._history.units, self._budget)
        return Answer(
            {
                "ranking": self._places(reading.ranking),
                "context": self._places(context.hits),
                "neighbours": self._places(context.neighbours),
                "excluded": self._places(context.excluded),
                "withheld": {name: reason.value for name, reason in reading.withheld.items()},
                "tokens": context.tokens,
            }
        )

    def _places(self, keys: tuple[str, ...]) -> list[dict[str, str]]:
        entries = [self._history.entries[key] for key in keys]
        return [{"version": entry.version.id, "address": entry.address} for entry in entries]


class Files(NamedTuple):
    """Places of the law with its links, of the vectors and of the manifest of the model."""

    data: Path
    vectors: Path
    manifest: Path


def build(variant: str, files: Files, budget: Budget) -> Step:
    """Return one step of the ladder.

    Raises:
        ValueError: If the variant is unknown.
    """
    if variant not in VARIANTS:
        raise ValueError(f"unknown variant {variant}")
    law = Law.load(files.data / "law.json")
    history = History(law.entries, load_links(files.data / "links.json"))
    if variant == "bm25":
        return Step(variant, law, (history, KeywordSearch(history.units)), budget)
    vectors = Vectors.load(files.vectors, ModelManifest.load(files.manifest))
    search: Search = DenseSearch(history.units, vectors)
    if variant != "dense":
        search = FusedSearch(KeywordSearch(history.units), search)
    return Step(variant, law, (history, search), budget)


def _applies(item: Mapping[str, Any], day: str) -> bool:
    start, end = item["valid_from"], item["valid_to"]
    return bool(start <= day and (end is None or day < end))


def _ledger(day: str, state: list[dict[str, Any]]) -> Ledger:
    """Return a confirmed snapshot. Its identity depends on all texts of the state."""
    source = Source(
        id=f"fictional-tgb-{day}",
        publisher="Fictional publisher",
        document_uri=f"https://example.org/tgb-{day}.zip",
        schema_uri="https://example.org/tgb.dtd",
        terms_uri="https://example.org/terms",
        license_ref="MIT",
        allowed_uses=("testing",),
        coverage="fictional",
    )
    texts = {item["id"]: [item["heading"], *item["paragraphs"]] for item in state}
    snapshot = Snapshot(
        document=digest_of({"day": day, "texts": texts}),
        schema=Digest("b" * 64),
        parser=Reference("fictional", 1),
        document_uri=source.document_uri,
        schema_uri=source.schema_uri,
        retrieved_at=_NOW,
        revision="fictional",
        problem=None,
    )
    return Ledger(source).add(snapshot).confirm(snapshot.id, _NOW)


def _version(item: Mapping[str, Any], snapshots: Mapping[str, Digest]) -> Version:
    end = item["valid_to"]
    return Version(
        id=item["id"],
        provision=item["provision"],
        jurisdiction="DE",
        valid_from=date.fromisoformat(item["valid_from"]),
        valid_to=None if end is None else date.fromisoformat(end),
        known_from=_NOW,
        known_to=None,
        snapshot=snapshots[item["valid_from"]] if item["stored"] else _NOT_STORED,
        evidence_ids=frozenset({EvidenceId(f"fictional-{item['id']}")}),
        review=ReviewState(item["review"]),
    )


def _paragraphs(item: Mapping[str, Any]) -> list[tuple[str, str]]:
    """Return addresses and texts. A single paragraph has the address of its section."""
    section, texts = item["provision"], item["paragraphs"]
    if len(texts) == 1:
        return [(section, texts[0])]
    return [(f"{section}/abs-{number}", text) for number, text in enumerate(texts, start=1)]


def _document(state: list[dict[str, Any]]) -> Document:
    """Return the state in the form of the parser, so that the links can be extracted."""
    provisions = []
    for item in state:
        passages = []
        for address, text in _paragraphs(item):
            if address != item["provision"]:
                passages.append(Passage(address, text))
            passages += [
                Passage(f"{address}/satz-{number}", sentence)
                for number, sentence in enumerate(split_sentences(text, []), start=1)
            ]
        provisions.append(
            Provision(
                address=item["provision"],
                doknr=item["id"],
                title=item["heading"],
                text=" ".join(item["paragraphs"]),
                passages=tuple(passages),
            )
        )
    return Document("fictional", (), tuple(provisions))
