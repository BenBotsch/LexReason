"""Tests of the review points. The points and their law are fictional."""

import json
from dataclasses import fields, replace
from pathlib import Path

import pytest

from lexreason import Case, FactKey, ReviewState
from lexreason.case import read_json
from lexreason.checklist import Finding, PointState, ReviewPoint, check, load
from lexreason.retrieval import KeywordSearch
from studies.lex_ret_001.lab import DATA
from studies.lex_ret_001.strategy import load_units

ROOT = Path(__file__).resolve().parent.parent
PATH = DATA / "checklist.json"
POINTS = load(PATH)
CASE = Case.from_json(
    read_json((ROOT / "data/synthetic_examples/sale-017.json").read_text(encoding="utf-8"))
)


def _point(*facts: FactKey) -> ReviewPoint:
    return ReviewPoint("point", "Text?", facts, "qgb/par-1", ReviewState.REVIEWED)


def test_states_of_the_facts() -> None:
    case = replace(CASE, disputed=(FactKey.DEFECT,))
    known = next(f.key for f in case.facts if f.value is not None and f.key is not FactKey.DEFECT)
    unknown = next(fact.key for fact in case.facts if fact.value is None)
    points = [_point(known), _point(known, unknown), _point(unknown, FactKey.DEFECT)]
    found = check(case, points)
    assert [item.state for item in found] == [
        PointState.KNOWN,
        PointState.UNKNOWN,
        PointState.DISPUTED,
    ]
    assert found[1].unknown == (unknown,)
    assert found[2].disputed == (FactKey.DEFECT,)


def test_checklist_draws_no_legal_conclusion() -> None:
    assert {field.name for field in fields(Finding)} == {"point", "state", "unknown", "disputed"}
    assert set(PointState) == {"known", "unknown", "disputed"}


def test_checklist_keeps_ranking() -> None:
    search = KeywordSearch(load_units(DATA / "law.json"))
    before = search.search("Ist die Kuriosität fehlerhaft?", 10)
    assert [item.point for item in check(CASE, POINTS)] == list(POINTS)
    assert search.search("Ist die Kuriosität fehlerhaft?", 10) == before


def test_points_refer_to_the_fictional_law() -> None:
    addresses = {unit.address for unit in load_units(DATA / "law.json")}
    assert {point.address for point in POINTS} <= addresses
    assert "Fictional" in json.loads(PATH.read_text(encoding="utf-8"))["notice"]


def test_unreviewed_point_is_refused() -> None:
    with pytest.raises(ValueError, match="not been reviewed"):
        check(CASE, [replace(POINTS[0], review=ReviewState.DRAFT)])


def test_invalid_point_is_refused() -> None:
    with pytest.raises(ValueError, match="needs facts"):
        _point()
    with pytest.raises(ValueError, match="each of them once"):
        _point(FactKey.DEFECT, FactKey.DEFECT)


@pytest.mark.parametrize("change", ["schema", "twice"])
def test_invalid_file_is_refused(tmp_path: Path, change: str) -> None:
    data = json.loads(PATH.read_text(encoding="utf-8"))
    if change == "schema":
        data["schema"] = "checklist@9"
    else:
        data["points"] *= 2
    path = tmp_path / "checklist.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match=change):
        load(path)
