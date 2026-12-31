"""Precision, recall and F1 of evidence at the level of single characters.

A position is a character in the text of one unit of one version. The same place in another
version is therefore another position. ADR-017 explains the choices.
"""

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Span:
    """Half-open interval of characters in the text of a unit.

    Attributes:
        version: Version of the document.
        address: Address of the unit.
        start: Index of the first character, counted in Unicode code points.
        end: Index after the last character.
    """

    version: str
    address: str
    start: int
    end: int

    def __post_init__(self) -> None:
        if not 0 <= self.start < self.end:
            raise ValueError(f"{self.address}: the interval is empty or negative")


@dataclass(frozen=True, slots=True)
class SpanScore:
    """Values of one question. The precision is None if nothing was returned."""

    precision: float | None
    recall: float
    f1: float


def locate(version: str, address: str, text: str, quote: str) -> Span:
    """Return the interval of a literal quote in the text of a unit.

    Raises:
        ValueError: If the quote is empty or does not occur exactly once.
    """
    start = text.find(quote)
    if not quote or start < 0 or text.find(quote, start + 1) >= 0:
        raise ValueError(f"{address}: the quote does not occur exactly once")
    return Span(version, address, start, start + len(quote))


def score(returned: Iterable[Span], reference: Iterable[Span]) -> SpanScore:
    """Compare the returned positions with the reference. Overlaps count once.

    Raises:
        ValueError: If the reference is empty, because the metric covers only questions that
            need evidence.
    """
    found, expected = _positions(returned), _positions(reference)
    if not expected:
        raise ValueError("the question has no reference")
    shared = len(found & expected)
    return SpanScore(
        precision=shared / len(found) if found else None,
        recall=shared / len(expected),
        f1=2 * shared / (len(found) + len(expected)),
    )


def _positions(spans: Iterable[Span]) -> set[tuple[str, str, int]]:
    return {
        (span.version, span.address, index)
        for span in spans
        for index in range(span.start, span.end)
    }
