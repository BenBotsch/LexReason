"""Transitional provisions as explicit rules with a priority.

A rule states that contracts from before a key date fall under the law of a fixed earlier
day. That day comes from the provision and is not the day of the contract.
"""

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any, Self

from bb_contracts import CalendarDay, Digest, Timestamp

from lexreason.case import (
    ADDRESS,
    DATES,
    Case,
    FactKey,
    ReviewState,
    _day,
    _fields,
    _list,
    _match,
    read_json,
)

SCHEMA = "transitional-rules@1"


def in_use(known_from: Timestamp, known_to: Timestamp | None, time: Timestamp) -> bool:
    """Return whether a record was in use at this time. The end is not included."""
    return known_from.moment <= time.moment and (known_to is None or time.moment < known_to.moment)


@dataclass(frozen=True, slots=True)
class TransitionalRule:
    """Reference of a transitional provision to the law of an earlier day.

    Attributes:
        id: Name of the rule.
        provision: Address of the transitional provision.
        laws: First parts of the addresses that the rule refers to, for example `bgb`.
        jurisdiction: Legal system, for example `DE`.
        date_key: Fact whose day decides whether the rule applies.
        before: First day on which the rule no longer applies.
        as_of: Day whose law applies under the rule.
        checked_from: Earliest day for which provisions that take precedence were excluded.
            The rule gives no result for an earlier day.
        priority: The rule with the highest number decides.
        known_from: Time at which this record was added.
        known_to: Time at which it was replaced by a corrected record, or `None`.
        snapshot: Identity of the snapshot that contains the provision.
        review: Only a reviewed rule is binding.
    """

    id: str
    provision: str
    laws: tuple[str, ...]
    jurisdiction: str
    date_key: FactKey
    before: date
    as_of: date
    checked_from: date
    priority: int
    known_from: Timestamp
    known_to: Timestamp | None
    snapshot: Digest
    review: ReviewState

    def __post_init__(self) -> None:
        for name in ("id", "provision"):
            _match(ADDRESS, getattr(self, name), name)
        for law in self.laws:
            if "/" in _match(ADDRESS, law, "law"):
                raise ValueError(f"{self.id}: {law} is not a whole law")
        if not self.laws or len(set(self.laws)) != len(self.laws):
            raise ValueError(f"{self.id}: laws is empty or contains a duplicate")
        for day in (self.before, self.as_of, self.checked_from):
            CalendarDay(day, self.jurisdiction)
        if self.date_key not in DATES:
            raise ValueError(f"{self.date_key} is not a date")
        if self.as_of >= self.before or self.checked_from >= self.before:
            raise ValueError(f"{self.id}: as_of and checked_from have to lie before the key date")
        if type(self.priority) is not int:
            raise ValueError(f"{self.id}: the priority is not an integer")
        if self.known_to is not None and self.known_to.moment <= self.known_from.moment:
            raise ValueError(f"{self.id}: known_to is not after known_from")

    def concerns(self, case: Case, provision: str, time: Timestamp) -> bool:
        """Return whether the rule has to be examined, whatever the day of the fact is."""
        return (
            self.jurisdiction == case.jurisdiction
            and provision.split("/", maxsplit=1)[0] in self.laws
            and in_use(self.known_from, self.known_to, time)
        )

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        values: dict[str, Any] = dict(
            zip(cls.__slots__, _fields(data, *cls.__slots__), strict=True)
        )
        known_to = values["known_to"]
        values["laws"] = tuple(_list(values["laws"], "laws"))
        values["date_key"] = FactKey(values["date_key"])
        for name in ("before", "as_of", "checked_from"):
            values[name] = _day(values[name])
        values["known_from"] = Timestamp.from_json(values["known_from"])
        values["known_to"] = None if known_to is None else Timestamp.from_json(known_to)
        values["snapshot"] = Digest(values["snapshot"])
        values["review"] = ReviewState(values["review"])
        return cls(**values)


def load_rules(path: Path) -> tuple[TransitionalRule, ...]:
    """Read all recorded rules, including those without a review.

    Raises:
        ValueError: If the file is malformed or two records of a rule overlap.
    """
    schema, rules = _fields(read_json(path.read_text(encoding="utf-8")), "schema", "rules")
    if schema != SCHEMA:
        raise ValueError(f"unsupported schema: {schema!r}")
    loaded = tuple(TransitionalRule.from_json(item) for item in _list(rules, "rules"))
    for rule in loaded:
        same = [item for item in loaded if item.id == rule.id]
        if sum(in_use(item.known_from, item.known_to, rule.known_from) for item in same) > 1:
            raise ValueError(f"{rule.id}: two records are in use at the same time")
    return loaded
