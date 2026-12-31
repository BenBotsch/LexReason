"""Keyword baseline that names the returned text as intervals of characters."""

import json
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from bb_bench import Abstention, Answer

from lexreason.retrieval import Budget, KeywordSearch, Unit, build_context

NO_MATCH = "no_match"


def load_law(path: Path) -> tuple[str, tuple[Unit, ...]]:
    """Return the version of the fictional law and its units."""
    law = json.loads(path.read_text(encoding="utf-8"))
    found = []
    for item in law["sections"]:
        section, texts = f"{law['code']}/par-{item['number']}", item["paragraphs"]
        for number, text in enumerate(texts, start=1):
            address = section if len(texts) == 1 else f"{section}/abs-{number}"
            found.append(Unit(address, section, item["heading"], text))
    return law["version"], tuple(found)


class KeywordBaseline:
    """BM25 with the fixed budget of the protocol. It always returns whole units."""

    def __init__(self, path: Path, budget: Budget) -> None:
        """Index the law."""
        self._version, self._units = load_law(path)
        self._lengths = {unit.address: len(unit.text) for unit in self._units}
        self._search = KeywordSearch(self._units)
        self._budget = budget

    def predict(self, data: Any, *, seed: int) -> Answer | Abstention:
        """Return the ranking and the intervals of the context, or abstain without a match."""
        hits = self._search.search(data["question"], self._budget.ranking)
        if not hits:
            return Abstention(NO_MATCH)
        ranking = [hit.address for hit in hits]
        context = build_context(ranking, self._units, self._budget)
        return Answer(
            {
                "ranking": ranking,
                "context": self._spans(context.hits),
                "neighbours": self._spans(context.neighbours),
                "excluded": list(context.excluded),
                "tokens": context.tokens,
            }
        )

    def _spans(self, addresses: Iterable[str]) -> list[dict[str, object]]:
        return [
            {
                "version": self._version,
                "address": address,
                "start": 0,
                "end": self._lengths[address],
            }
            for address in addresses
        ]
