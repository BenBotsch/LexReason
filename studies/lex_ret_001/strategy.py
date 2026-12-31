"""Keyword baseline as a strategy of the bench."""

import json
from pathlib import Path
from typing import Any

from bb_bench import Abstention, Answer

from lexreason.retrieval import Budget, KeywordSearch, Unit, build_context

NO_MATCH = "no_match"


def load_units(path: Path) -> tuple[Unit, ...]:
    """Read the fictional law. A section with a single paragraph is one unit, as in the parser."""
    found = []
    for item in json.loads(path.read_text(encoding="utf-8"))["sections"]:
        section, texts = f"qgb/par-{item['number']}", item["paragraphs"]
        for number, text in enumerate(texts, start=1):
            address = section if len(texts) == 1 else f"{section}/abs-{number}"
            found.append(Unit(address, section, item["heading"], text))
    return tuple(found)


class KeywordBaseline:
    """BM25 with the fixed budget of the protocol."""

    def __init__(self, path: Path, budget: Budget) -> None:
        """Index the law."""
        self._units = load_units(path)
        self._search = KeywordSearch(self._units)
        self._budget = budget

    def predict(self, data: Any, *, seed: int) -> Answer | Abstention:
        """Return the ranking and the context, or abstain if no word matches."""
        hits = self._search.search(data["question"], self._budget.ranking)
        if not hits:
            return Abstention(NO_MATCH)
        ranking = [hit.address for hit in hits]
        context = build_context(ranking, self._units, self._budget)
        return Answer(
            {
                "ranking": ranking,
                "context": list(context.hits),
                "neighbours": list(context.neighbours),
                "excluded": list(context.excluded),
                "tokens": context.tokens,
            }
        )
