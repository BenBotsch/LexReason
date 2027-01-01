"""Tests of the version selection and the exceptions on a ranking. All texts are fictional."""

from collections.abc import Mapping
from datetime import UTC, date, datetime

import pytest
from bb_contracts import EvidenceId, Timestamp

from lexreason import FactKey, ReviewState
from lexreason.case import FactState
from lexreason.ladder import Entry, History, Reading
from lexreason.links import Link, LinkKind, Location
from lexreason.snapshots import sha256
from lexreason.versions import Reason, Selection, Version

NOW = Timestamp(datetime(2030, 1, 1, tzinfo=UTC))
SNAPSHOT, OTHER = sha256(b"fictional snapshot"), sha256(b"another snapshot")


def entry(section: int, start: int = 2000, *, paragraph: int | None = None) -> Entry:
    """Return a unit of the version of a section that begins in the year `start`."""
    provision = f"mgb/par-{section}"
    version = Version(
        id=f"mgb-{section}-{start}",
        provision=provision,
        jurisdiction="DE",
        valid_from=date(start, 1, 1),
        valid_to=None,
        known_from=NOW,
        known_to=None,
        snapshot=SNAPSHOT,
        evidence_ids=frozenset({EvidenceId("fictional")}),
        review=ReviewState.REVIEWED,
    )
    address = provision if paragraph is None else f"{provision}/abs-{paragraph}"
    return Entry(version, address, "Mond", f"Text {section} {start} {paragraph}")


def edge(
    rule: str,
    exception: int,
    *,
    kind: LinkKind = LinkKind.EXCEPTION,
    review: ReviewState = ReviewState.REVIEWED,
    snapshot=SNAPSHOT,
) -> Link:
    """Return the link from a rule to the section that states its exception."""
    target = f"mgb/par-{exception}/satz-1"
    return Link(kind, f"mgb/par-{rule}", target, Location(snapshot, target, 0, 4), review)


def chooser(chosen: Mapping[int, int | Reason]):
    """Return a selection that names the year of a version, or a reason, for each section."""

    date_of_case = (FactKey("contract_date"), FactState.REPORTED)

    def choose(provision: str) -> Selection:
        value = chosen.get(int(provision.rpartition("-")[2]), 2000)
        if isinstance(value, Reason):
            return Selection(*date_of_case, reason_code=value)
        return Selection(*date_of_case, f"{provision.replace('/par-', '-')}-{value}")

    return choose


def keys(history: History, *names: str) -> list[str]:
    """Return the keys of entries written as `section-year` or `section.paragraph-year`."""
    return [{name(history, key): key for key in history.entries}[item] for item in names]


def name(history: History, key: str) -> str:
    """Return the short name of an entry."""
    item = history.entries[key]
    short = item.address.removeprefix("mgb/par-").replace("/abs-", ".")
    return f"{short}-{item.version.valid_from.year}"


def names(history: History, reading: Reading) -> list[str]:
    """Return the short names of a ranking."""
    return [name(history, key) for key in reading.ranking]


def follow(links: list[Link], *ranking: str, limit: int = 10, **chosen: int | Reason) -> list[str]:
    """Return the ranking with its exceptions in a law with the sections 1 to 5."""
    history = History([entry(number) for number in range(1, 6)], links)
    choose = chooser({int(key.removeprefix("s")): value for key, value in chosen.items()})
    reading = Reading(tuple(keys(history, *ranking)))
    return names(history, history.with_exceptions(reading, choose, limit))


def test_newer_version_has_the_first_key() -> None:
    history = History([entry(1, 2000), entry(1, 2010), entry(2, 2000)])
    assert [name(history, unit.address) for unit in history.units] == ["1-2010", "1-2000", "2-2000"]
    assert [unit.section for unit in history.units] == ["mgb-1-2010", "mgb-1-2000", "mgb-2-2000"]


def test_only_selected_versions_returned() -> None:
    history = History([entry(1, 2000), entry(1, 2010), entry(2, 2000), entry(2, 2010)])
    ranking = keys(history, "1-2010", "2-2000", "1-2000", "2-2010")
    reading = history.applicable(ranking, chooser({1: 2000, 2: 2000}), 10)
    assert names(history, reading) == ["2-2000", "1-2000"]
    assert reading.reason is None
    assert not reading.withheld
    short = history.applicable(ranking, chooser({1: 2000, 2: 2000}), 1)
    assert names(history, short) == ["2-2000"]


def test_first_rank_decides_abstention() -> None:
    history = History([entry(1), entry(2)])
    choose = chooser({1: Reason.MISSING_VERSION})
    reading = history.applicable(keys(history, "1-2000", "2-2000"), choose, 10)
    assert reading == Reading(reason=Reason.MISSING_VERSION)


def test_withheld_section_is_listed() -> None:
    history = History([entry(1), entry(2), entry(3)])
    choose = chooser({2: Reason.UNREVIEWED_VERSION})
    reading = history.applicable(keys(history, "1-2000", "2-2000", "3-2000"), choose, 10)
    assert names(history, reading) == ["1-2000", "3-2000"]
    assert reading.withheld == {"mgb/par-2": Reason.UNREVIEWED_VERSION}


def test_exception_stands_behind_its_rule() -> None:
    links = [edge("1", 4), edge("1", 3)]
    assert follow(links, "1-2000", "2-2000") == ["1-2000", "3-2000", "4-2000", "2-2000"]
    moved = ["1-2000", "3-2000", "4-2000", "2-2000"]
    assert follow(links, "1-2000", "2-2000", "4-2000") == moved
    assert follow(links, "1-2000", "2-2000", limit=2) == ["1-2000", "3-2000"]
    assert follow(links, "4-2000", "1-2000") == ["4-2000", "1-2000", "3-2000"]


def test_unreviewed_edge_ignored() -> None:
    assert follow([edge("1", 3, review=ReviewState.DRAFT)], "1-2000") == ["1-2000"]


def test_definition_is_not_followed() -> None:
    assert follow([edge("1", 3, kind=LinkKind.DEFINITION)], "1-2000") == ["1-2000"]


def test_edge_of_another_snapshot_ignored() -> None:
    assert follow([edge("1", 3, snapshot=OTHER)], "1-2000") == ["1-2000"]


def test_max_two_edges() -> None:
    links = [edge("1", 2), edge("2", 3), edge("3", 4)]
    assert follow(links, "1-2000") == ["1-2000", "2-2000", "3-2000"]


def test_hit_moved_up_keeps_its_own_exceptions() -> None:
    links = [edge("1", 2), edge("2", 3), edge("3", 4)]
    found = follow(links, "1-2000", "5-2000", "2-2000")
    assert found == ["1-2000", "2-2000", "3-2000", "5-2000", "4-2000"]


def test_cycle_ends() -> None:
    links = [edge("1", 2), edge("2", 1), edge("3", 3)]
    assert follow(links, "1-2000", "3-2000") == ["1-2000", "2-2000", "3-2000"]


def test_exception_without_a_version_is_listed() -> None:
    history = History([entry(1), entry(3)], [edge("1", 3)])
    choose = chooser({3: Reason.MISSING_SOURCE})
    reading = history.with_exceptions(Reading(tuple(keys(history, "1-2000"))), choose, 10)
    assert names(history, reading) == ["1-2000"]
    assert reading.withheld == {"mgb/par-3": Reason.MISSING_SOURCE}


@pytest.mark.parametrize(
    ("rule", "expected"),
    [("1", ["1.1-2000", "3-2000"]), ("1/abs-1/satz-2", ["1.1-2000", "3-2000"]),
     ("1/abs-2", ["1.1-2000"]), ("1/abs-10", ["1.1-2000"])],
)  # fmt: skip
def test_source_covers_its_parts(rule: str, expected: list[str]) -> None:
    history = History([entry(1, paragraph=1), entry(1, paragraph=2), entry(3)], [edge(rule, 3)])
    reading = Reading(tuple(keys(history, "1.1-2000")))
    assert names(history, history.with_exceptions(reading, chooser({}), 10)) == expected
