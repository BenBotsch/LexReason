"""Tests of the keyword search and its budget. All texts are fictional."""

from itertools import pairwise
from math import log

import pytest
from gii_example import DTD, LIST, archive, example, norm, xml

from lexreason.gii import Document
from lexreason.retrieval import Budget, Context, KeywordSearch, Unit, build_context, units

BUDGET = Budget(ranking=10, units=5, tokens=1000)


def _parse(content: str) -> Document:
    return example().parse(archive(content), DTD)


def _unit(address: str, text: str, heading: str = "") -> Unit:
    return Unit(address, address.split("/abs-", maxsplit=1)[0], heading, text)


def _section(*sizes: int, section: str = "x/par-1") -> list[Unit]:
    return [_unit(f"{section}/abs-{n}", "wort " * size) for n, size in enumerate(sizes, 1)]


def test_chunk_addresses_stable() -> None:
    document = _parse(xml(norm(1, "§ 1", LIST), norm(2, "§ 2", "<P>Ohne Absatz. Zwei.</P>")))
    found = units(document)
    assert [unit.address for unit in found] == ["mgb/par-1/abs-1", "mgb/par-1/abs-2", "mgb/par-2"]
    assert found == units(document)
    texts = {
        passage.address: passage.text for item in document.provisions for passage in item.passages
    }
    assert found[0].text == texts["mgb/par-1/abs-1"]
    assert found[2].text == "Ohne Absatz. Zwei."
    assert {unit.heading for unit in found} == {"Mondgäste"}


def test_units_do_not_overlap() -> None:
    document = _parse(xml(norm(1, "§ 1", LIST), norm(2, "§ 2", "<P>Ohne Absatz.</P>")))
    addresses = sorted(unit.address for unit in units(document))
    assert not any(second.startswith(f"{first}/") for first, second in pairwise(addresses))


def test_unit_without_text_is_left_out() -> None:
    document = _parse(xml(norm(1, "§ 1", "<P/>"), norm(2, "§ 2", "<P>Text.</P>")))
    assert [unit.address for unit in units(document)] == ["mgb/par-2"]


def test_bm25_matches_hand_calculation() -> None:
    # Lengths 2, 1 and 3, so the average is 2. "mond" is in one of three units, twice.
    search = KeywordSearch(
        [_unit("a", "Sonne Stern"), _unit("b", "Stern"), _unit("c", "Mond mond Tag")]
    )
    (hit,) = search.search("Der MOND, der Mond", 10)
    rarity = log(1 + (3 - 1 + 0.5) / (1 + 0.5))
    assert hit.address == "c"
    assert hit.score == pytest.approx(rarity * 2 * 2.2 / (2 + 1.2 * (0.25 + 0.75 * 3 / 2)))


def test_heading_is_searched_and_not_returned() -> None:
    unit = _unit("a", "Text", heading="Mond")
    assert [hit.address for hit in KeywordSearch([unit]).search("mond", 1)] == ["a"]
    assert unit.text == "Text"


def test_tie_broken_by_address() -> None:
    entries = [_unit(address, "Mond") for address in ("c", "a", "b")]
    for order in (entries, entries[::-1]):
        assert [hit.address for hit in KeywordSearch(order).search("Mond", 2)] == ["a", "b"]


def test_no_shared_word_gives_no_hit() -> None:
    assert KeywordSearch([_unit("a", "Mond")]).search("Sonne", 5) == ()


def test_context_never_exceeds_the_budget() -> None:
    entries = [item for n in range(1, 9) for item in _section(150, 40, section=f"x/par-{n}")]
    context = build_context([unit.address for unit in entries[:10]], entries, BUDGET)
    assert len(context.hits) <= BUDGET.units
    assert context.tokens <= BUDGET.tokens
    tight = build_context([unit.address for unit in entries[:10]], entries, Budget(10, 5, 200))
    assert tight.tokens <= 200


def test_oversized_unit_reported() -> None:
    entries = [*_section(1001), *_section(3, section="x/par-2"), *_section(4, section="x/par-3")]
    ranking = [unit.address for unit in entries]
    assert build_context(ranking, entries, Budget(3, 2, 1000)) == Context(
        hits=("x/par-2/abs-1",), neighbours=(), excluded=("x/par-1/abs-1",), tokens=3
    )


def test_unit_with_exactly_the_remaining_tokens_fits() -> None:
    entries = _section(1000)
    assert build_context(["x/par-1/abs-1"], entries, BUDGET).tokens == 1000


def test_context_after_ranking() -> None:
    entries = [*_section(10, 20, 30, 40), *_section(5, section="x/par-2")]
    ranking = ["x/par-1/abs-3", "x/par-2/abs-1"]
    context = build_context(ranking, entries, BUDGET)
    assert context.hits == tuple(ranking)
    # The next section is no neighbour, although it follows directly.
    assert context.neighbours == ("x/par-1/abs-2", "x/par-1/abs-4")
    assert context.tokens == 95


def test_neighbour_uses_only_the_remaining_tokens() -> None:
    entries = _section(30, 50, 20)
    context = build_context(["x/par-1/abs-2"], entries, Budget(10, 5, 75))
    assert context.neighbours == ("x/par-1/abs-3",)


def test_excluded_unit_is_no_neighbour() -> None:
    entries = _section(60, 50)
    context = build_context(["x/par-1/abs-1", "x/par-1/abs-2"], entries, Budget(10, 5, 100))
    assert context == Context(("x/par-1/abs-1",), (), ("x/par-1/abs-2",), 60)


@pytest.mark.parametrize("ranking", [["a", "a"], ["a", "b", "c"]])
def test_invalid_ranking_is_refused(ranking: list[str]) -> None:
    entries = [_unit(address, "Mond") for address in "abc"]
    with pytest.raises(ValueError, match="too long or repeats"):
        build_context(ranking, entries, Budget(2, 1, 10))


def test_unknown_address_is_refused() -> None:
    with pytest.raises(KeyError):
        build_context(["z"], [_unit("a", "Mond")], BUDGET)


@pytest.mark.parametrize("limits", [(4, 5, 10), (5, 0, 10), (5, 5, 0)])
def test_invalid_budget_is_refused(limits: tuple[int, int, int]) -> None:
    with pytest.raises(ValueError, match="budget"):
        Budget(*limits)


def test_invalid_search_is_refused() -> None:
    with pytest.raises(ValueError, match="nothing"):
        KeywordSearch([])
    with pytest.raises(ValueError, match="twice"):
        KeywordSearch([_unit("a", "x"), _unit("a", "y")])
    with pytest.raises(ValueError, match="limit"):
        KeywordSearch([_unit("a", "x")]).search("x", 0)
