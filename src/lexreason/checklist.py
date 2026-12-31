"""Fixed list of review points that shows which facts of a case are open.

A point names facts and the address of a provision. The result says only whether the facts
are known, unknown or disputed. It draws no legal conclusion and changes no ranking.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Self

from lexreason.case import (
    ADDRESS,
    Case,
    FactKey,
    FactState,
    ReviewState,
    _fields,
    _list,
    _match,
    read_json,
)

SCHEMA = "checklist@1"

_ID = re.compile(r"(?=.{1,64}$)[a-z0-9]+(?:-[a-z0-9]+)*")
_TEXT = re.compile(r"(?=.{1,500}$)\S(?:.*\S)?")


class PointState(StrEnum):
    """State of the facts behind a review point. It says nothing about the legal result."""

    KNOWN = "known"
    UNKNOWN = "unknown"
    DISPUTED = "disputed"


@dataclass(frozen=True, slots=True)
class ReviewPoint:
    """Point that a person has to examine.

    Attributes:
        id: Name of the point.
        text: Question to examine.
        facts: Facts that the point depends on.
        address: Provision that the point comes from.
        review: Only a reviewed point is used.
    """

    id: str
    text: str
    facts: tuple[FactKey, ...]
    address: str
    review: ReviewState = ReviewState.DRAFT

    def __post_init__(self) -> None:
        _match(_ID, self.id, "id")
        _match(_TEXT, self.text, "text")
        _match(ADDRESS, self.address, "address")
        if not self.facts or len(set(self.facts)) != len(self.facts):
            raise ValueError(f"{self.id}: a point needs facts, and each of them once")

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        id_, text, facts, address, review = _fields(data, *cls.__slots__)
        keys = tuple(FactKey(key) for key in _list(facts, "facts"))
        return cls(id_, text, keys, address, ReviewState(review))


@dataclass(frozen=True, slots=True)
class Finding:
    """State of one review point with the facts that are open."""

    point: ReviewPoint
    state: PointState
    unknown: tuple[FactKey, ...]
    disputed: tuple[FactKey, ...]


def load(path: Path) -> tuple[ReviewPoint, ...]:
    """Read a checklist.

    Raises:
        ValueError: If the file is malformed or names a point twice.
    """
    schema, _, points = _fields(
        read_json(path.read_text(encoding="utf-8")), "schema", "notice", "points"
    )
    if schema != SCHEMA:
        raise ValueError(f"unknown schema {schema!r}")
    found = tuple(ReviewPoint.from_json(item) for item in _list(points, "points"))
    if len({point.id for point in found}) != len(found):
        raise ValueError("a point appears twice")
    return found


def check(case: Case, points: Iterable[ReviewPoint]) -> tuple[Finding, ...]:
    """Report the state of every point in the given order.

    A dispute comes before a gap, because an answer of one party cannot settle it.

    Raises:
        ValueError: If a point has not been reviewed.
    """
    findings = []
    for point in points:
        if point.review is not ReviewState.REVIEWED:
            raise ValueError(f"{point.id}: the point has not been reviewed")
        unknown = tuple(k for k in point.facts if case.fact(k).state is FactState.UNKNOWN)
        disputed = tuple(key for key in point.facts if key in case.disputed)
        state = PointState.UNKNOWN if unknown else PointState.KNOWN
        findings.append(
            Finding(point, PointState.DISPUTED if disputed else state, unknown, disputed)
        )
    return tuple(findings)
