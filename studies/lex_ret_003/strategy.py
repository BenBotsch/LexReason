"""Dense search and rank fusion as strategies of the bench.

Both variants differ from the keyword baseline only in the search. The units, the budget
and the form of the answer are the same.
"""

from collections.abc import Sequence
from pathlib import Path
from typing import Any, NamedTuple

from bb_bench import Abstention, Answer

from lexreason.dense import DenseSearch, FusedSearch, ModelManifest, Search, Vectors
from lexreason.retrieval import Budget, KeywordSearch, Unit, build_context
from studies.lex_ret_001.strategy import NO_MATCH, load_units
from studies.lex_ret_002.strategy import load_law


class Ranked:
    """Any search with the fixed budget of the protocol."""

    def __init__(
        self, entries: Sequence[Unit], search: Search, budget: Budget, version: str | None = None
    ) -> None:
        """Keep the parts.

        Args:
            entries: Units of the law.
            search: Search over the same units.
            budget: Limits of the protocol.
            version: Version of the law. With it, the answer names intervals of characters
                instead of addresses.
        """
        self._units, self._search, self._budget = entries, search, budget
        self._version = version
        self._lengths = {unit.address: len(unit.text) for unit in entries}

    def predict(self, data: Any, *, seed: int) -> Answer | Abstention:
        """Return the ranking and the context, or abstain without a hit."""
        hits = self._search.search(data["question"], self._budget.ranking)
        if not hits:
            return Abstention(NO_MATCH)
        ranking = [hit.address for hit in hits]
        context = build_context(ranking, self._units, self._budget)
        return Answer(
            {
                "ranking": ranking,
                "context": self._places(context.hits),
                "neighbours": self._places(context.neighbours),
                "excluded": list(context.excluded),
                "tokens": context.tokens,
            }
        )

    def _places(self, addresses: Sequence[str]) -> list[Any]:
        if self._version is None:
            return list(addresses)
        return [
            {
                "version": self._version,
                "address": address,
                "start": 0,
                "end": self._lengths[address],
            }
            for address in addresses
        ]


class Task(NamedTuple):
    """What a study asks of every variant.

    Attributes:
        law: File of the fictional law.
        budget: Limits of the protocol.
        spans: Whether the answer names intervals of characters.
    """

    law: Path
    budget: Budget
    spans: bool


def build(task: Task, vectors: Path, manifest: Path, *, fused: bool) -> Ranked:
    """Return the dense search, or its fusion with the keyword search.

    Args:
        task: Law, budget and form of the answer.
        vectors: Folder of the stored vectors.
        manifest: Manifest of the model that wrote them.
        fused: Whether the ranking of the keyword search is fused with the dense one.
    """
    version, units = load_law(task.law) if task.spans else (None, load_units(task.law))
    dense = DenseSearch(units, Vectors.load(vectors, ModelManifest.load(manifest)))
    search: Search = FusedSearch(KeywordSearch(units), dense) if fused else dense
    return Ranked(units, search, task.budget, version)
