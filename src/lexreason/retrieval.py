"""Keyword search over a parsed law and the budget that all later steps share.

The search ranks units that never overlap. Neighbouring paragraphs enter only after the
ranking and only within the tokens that are left. ADR-016 explains the unit, the parameters
and the budget.
"""

import re
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from math import log

from lexreason.gii import Document

K1 = 1.2
B = 0.75

_WORD = re.compile(r"\w+")
_TOKEN = re.compile(r"\w+|[^\w\s]")
_PARAGRAPH = re.compile(r"abs-[0-9]+[a-z]*")


@dataclass(frozen=True, slots=True)
class Unit:
    """Paragraph, or a section or annex in which the parser found no paragraphs.

    Attributes:
        address: Address given by the parser.
        section: Address of the section or annex that contains the unit.
        heading: Heading of the section. It is searched and is no part of the text.
        text: Text that is returned.
    """

    address: str
    section: str
    heading: str
    text: str


@dataclass(frozen=True, slots=True)
class Hit:
    """Unit in a ranking with its score."""

    address: str
    score: float


@dataclass(frozen=True, slots=True)
class Budget:
    """Limits that hold for every variant.

    Attributes:
        ranking: Largest number of units in a ranking.
        units: Number of first ranks that may enter the context.
        tokens: Largest number of tokens in the context, neighbours included.
    """

    ranking: int
    units: int
    tokens: int

    def __post_init__(self) -> None:
        if not 0 < self.units <= self.ranking or self.tokens < 1:
            raise ValueError("the budget is empty or allows more units than ranks")


@dataclass(frozen=True, slots=True)
class Context:
    """Text that a later step may use, as addresses.

    Attributes:
        hits: Units from the first ranks, in the order of the ranking.
        neighbours: Paragraphs next to a hit. They are no hits.
        excluded: Units from the first ranks that did not fit.
        tokens: Tokens of the hits and their neighbours.
    """

    hits: tuple[str, ...]
    neighbours: tuple[str, ...]
    excluded: tuple[str, ...]
    tokens: int


def count_tokens(text: str) -> int:
    """Count words and single punctuation marks. The count belongs to no language model."""
    return len(_TOKEN.findall(text))


def units(document: Document) -> tuple[Unit, ...]:
    """Return the units of a document in their order. Units without text are left out."""
    found = []
    for provision in document.provisions:
        start = len(provision.address) + 1
        parts = [
            (passage.address, passage.text)
            for passage in provision.passages
            if _PARAGRAPH.fullmatch(passage.address, start)
        ]
        found += [
            Unit(address, provision.address, provision.title, text)
            for address, text in parts or [(provision.address, provision.text)]
            if text.strip()
        ]
    return tuple(found)


class KeywordSearch:
    """BM25 over the headings and texts of units, without stemming and stop words."""

    def __init__(self, entries: Iterable[Unit]) -> None:
        """Build the index.

        Raises:
            ValueError: If there are no units or an address appears twice.
        """
        counts = {}
        for unit in entries:
            if unit.address in counts:
                raise ValueError(f"{unit.address} appears twice")
            counts[unit.address] = Counter(_words(f"{unit.heading} {unit.text}"))
        if not counts:
            raise ValueError("there is nothing to search")
        lengths = {address: words.total() for address, words in counts.items()}
        average = sum(lengths.values()) / len(lengths)
        self._weights: dict[str, dict[str, float]] = defaultdict(dict)
        frequency = Counter(word for words in counts.values() for word in words)
        for address, words in counts.items():
            for word, count in words.items():
                rarity = log(1 + (len(counts) - frequency[word] + 0.5) / (frequency[word] + 0.5))
                saturation = K1 * (1 - B + B * lengths[address] / average)
                self._weights[word][address] = rarity * count * (K1 + 1) / (count + saturation)

    def search(self, question: str, limit: int) -> tuple[Hit, ...]:
        """Return the best units that share a word with the question.

        A repeated word of the question counts once. The address decides a tie.
        """
        if limit < 1:
            raise ValueError("the limit is not positive")
        scores: dict[str, float] = defaultdict(float)
        for word in sorted(set(_words(question))):  # A fixed order gives the same rounding.
            for address, weight in self._weights.get(word, {}).items():
                scores[address] += weight
        ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
        return tuple(Hit(address, score) for address, score in ranked[:limit])


def build_context(ranking: Sequence[str], entries: Sequence[Unit], budget: Budget) -> Context:
    """Fill the context from a finished ranking.

    A unit that does not fit is left out as a whole, and no lower rank takes its place.

    Args:
        ranking: Addresses from the best to the worst.
        entries: All units in the order of the document.
        budget: Limits of the protocol.

    Raises:
        ValueError: If the ranking is longer than the budget allows or repeats an address.
        KeyError: If the ranking names an unknown address.
    """
    if len(ranking) > budget.ranking or len(set(ranking)) != len(ranking):
        raise ValueError("the ranking is too long or repeats an address")
    places = {unit.address: place for place, unit in enumerate(entries)}
    left = budget.tokens
    hits: list[str] = []
    neighbours: list[str] = []
    excluded: list[str] = []
    for address in ranking[: budget.units]:
        size = count_tokens(entries[places[address]].text)
        if size > left:
            excluded.append(address)
            continue
        hits.append(address)
        left -= size
    for address in hits:
        place = places[address]
        for other in (place - 1, place + 1):
            if not 0 <= other < len(entries):
                continue
            unit = entries[other]
            if unit.section != entries[place].section:
                continue
            # A hit that was too large does not return as a neighbour.
            if unit.address in {*hits, *excluded, *neighbours}:
                continue
            size = count_tokens(unit.text)
            if size <= left:
                neighbours.append(unit.address)
                left -= size
    return Context(tuple(hits), tuple(neighbours), tuple(excluded), budget.tokens - left)


def _words(text: str) -> list[str]:
    return _WORD.findall(text.casefold())
