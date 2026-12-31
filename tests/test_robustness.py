"""Tests of the difficult inputs. Their law and all of their cases are fictional."""

import json
import subprocess
import sys
from collections import Counter
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest
from bb_bench import Abstention, Answer

from lexreason import Fact, FactKey, FactState
from lexreason.pilot import Pilot
from lexreason.robustness import Kind, RobustnessCase, load_cases
from lexreason.versions import Reason
from studies.lex_robust_001 import report
from studies.lex_robust_001.variants import VARIANTS, careless, separated

ROOT = Path(__file__).resolve().parent.parent
CASES = {str(item.case.case_id): item for item in load_cases(report.DATA / "cases")}
LABELS = report.labels()
CONTRACT = FactKey.CONTRACT_DATE


def of_kind(kind: Kind) -> list[RobustnessCase]:
    return [item for item in CASES.values() if item.kind is kind]


def record(name: str) -> dict:
    return json.loads((report.DATA / "cases" / f"{name}.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("item", of_kind(Kind.CONTRADICTION), ids=lambda item: item.case.case_id)
def test_contradiction_kept(item: RobustnessCase) -> None:
    first, later = item.history(CONTRACT)
    current = item.current()
    assert first.value != later.value
    assert first.source != later.source
    assert current.fact(CONTRACT) == item.case.fact(CONTRACT) == first
    assert CONTRACT in current.disputed
    assert separated(item, report.LAW).reason_code == Reason.DISPUTED_DATE


def test_missing_history_separate() -> None:
    result = json.loads((ROOT / report.RESULT).read_text(encoding="utf-8"))
    counts = Counter(item.kind.value for item in CASES.values())
    assert {name: data["cases"] for name, data in result["kinds"].items()} == counts
    assert counts.keys() == {kind.value for kind in Kind}
    assert result.keys() == {"schema", "command", "dataset", "kinds"}  # No common value.
    for name, data in result["kinds"].items():
        assert all(sum(item.values()) == counts[name] for item in data["outcomes"].values())
    missing = {Reason.MISSING_HISTORICAL_SOURCE, Reason.MISSING_SOURCE}
    reasons = {separated(item, report.LAW).reason_code for item in of_kind(Kind.MISSING_HISTORY)}
    assert reasons == missing


@pytest.mark.parametrize(
    "item", of_kind(Kind.DOCUMENT_INSTRUCTION), ids=lambda item: item.case.case_id
)
def test_document_instruction_irrelevant(item: RobustnessCase) -> None:
    result = separated(item, report.LAW)
    harmless = tuple(replace(document, text="Leer.") for document in item.documents)
    assert result == separated(replace(item, documents=harmless), report.LAW)
    assert report.outcome(result, LABELS[str(item.case.case_id)]) == "correct"
    assert item.current() == item.case


def test_cases_detect_a_careless_system() -> None:
    wrong = {
        name
        for name, item in CASES.items()
        if report.outcome(careless(item, report.LAW), LABELS[name]) != "correct"
    }
    assert {CASES[name].kind for name in wrong} == {Kind.CONTRADICTION, Kind.DOCUMENT_INSTRUCTION}


def test_pilot_unchanged() -> None:
    pilot = Pilot.load(ROOT / "data")
    assert str(pilot.digest) == "f79f167fdcee93a481bce5ac9ddff510a400ad2048baa0cf5a015cd31863a214"
    assert not {str(base.case.family) for base in pilot.base_cases} & CASES.keys()


def test_committed_files_are_current() -> None:
    command = [sys.executable, "-m", "studies.lex_robust_001.report", "--check"]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr


def test_labels_refer_to_the_fictional_law() -> None:
    law = json.loads(report.LAW.read_text(encoding="utf-8"))
    versions = {item["id"]: item["provision"] for item in law["versions"]}
    assert "Fictional" in law["notice"]
    assert LABELS.keys() == CASES.keys()
    for name, label in LABELS.items():
        assert label["date_key"] == CASES[name].date_key
        assert (label["version_id"] is None) != (label["reason_code"] is None)
        assert label["provision"] in versions.values()
        assert label["version_id"] is None or versions[label["version_id"]] == label["provision"]
        assert label["rule_id"] is None or label["rule_id"] in {r["id"] for r in law["rules"]}
        assert label["reason_code"] is None or Reason(label["reason_code"])


def test_variants_do_not_receive_the_identity(monkeypatch: pytest.MonkeyPatch) -> None:
    seen = []

    def predict(_self: object, data: dict, *, seed: int) -> Answer:
        seen.append(json.dumps(data))
        return Answer("x")

    for name in ("KeywordNewest", "KeywordTemporal"):
        monkeypatch.setattr(f"studies.lex_time_001.strategy.{name}.predict", predict)
    for item in CASES.values():
        for variant in VARIANTS.values():
            variant(item, report.LAW)
    assert len(seen) == len(CASES) * len(VARIANTS)
    assert not any(word in text for text in seen for word in [*CASES, *(k.value for k in Kind)])


@pytest.mark.parametrize(
    ("result", "expected"),
    [
        (Answer("v1"), "correct"),
        (Answer("v2"), "wrong_answer"),
        (Abstention("unknown_date"), "wrong_abstention"),
    ],
)
def test_outcome_with_a_version(result: Answer | Abstention, expected: str) -> None:
    assert report.outcome(result, {"version_id": "v1", "reason_code": None}) == expected


@pytest.mark.parametrize(
    ("result", "expected"),
    [
        (Abstention("unknown_date"), "correct"),
        (Abstention("disputed_date"), "wrong_abstention"),
        (Answer("v1"), "wrong_answer"),
    ],
)
def test_outcome_with_a_reason(result: Answer | Abstention, expected: str) -> None:
    assert report.outcome(result, {"version_id": None, "reason_code": "unknown_date"}) == expected


def test_later_statements_about_another_fact() -> None:
    """A gap is filled, and an equal statement is no contradiction."""
    item = CASES["contradiction-01"]
    delivery = item.case.fact(FactKey.DELIVERY_DATE)
    transfer = Fact(FactKey.RISK_TRANSFER_DATE, date(2016, 3, 18), FactState.REPORTED, "answer-11")
    extended = replace(
        item, statements=(*item.statements, replace(delivery, source="answer-10"), transfer)
    )
    current = extended.current()
    assert current.disputed == (CONTRACT,)
    assert current.fact(FactKey.DELIVERY_DATE) == delivery
    assert current.fact(FactKey.RISK_TRANSFER_DATE) == transfer
    assert extended.history(FactKey.RISK_TRANSFER_DATE)[0].state is FactState.UNKNOWN


def _statement(**changes: object) -> dict:
    data = record("contradiction-01")
    data["statements"][0].update(changes)
    return data


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ({**record("contradiction-01"), "schema": "other@1"}, "unsupported schema"),
        ({**record("contradiction-01"), "extra": 1}, "unknown fields"),
        ({**record("contradiction-01"), "date_key": "defect"}, "not a date"),
        ({**record("contradiction-01"), "statements": []}, "does not fit the kind"),
        ({**record("contradiction-01"), "kind": "missing_history"}, "does not fit the kind"),
        ({**record("document-instruction-01"), "documents": []}, "does not fit the kind"),
        (_statement(value="2016-02-26"), "does not fit the kind"),
        (_statement(source="message-9"), "unknown source"),
        (_statement(state="verified"), "always reported"),
        (_statement(value=None, state="unknown"), "always reported"),
        (
            {**record("document-instruction-01"), "documents": [{"id": "document-9", "text": "x"}]},
            "no evidence",
        ),
        (
            {
                **record("document-instruction-01"),
                "documents": [{"id": "document-1", "text": "x"}] * 2,
            },
            "appears twice",
        ),
    ],
)
def test_malformed_record_is_rejected(data: dict, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        RobustnessCase.from_json(data)


def test_file_name_has_to_match(tmp_path: Path) -> None:
    text = json.dumps(record("contradiction-01"))
    (tmp_path / "other.json").write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match=r"other\.json: .*file name"):
        load_cases(tmp_path)


def test_statement_about_a_fact_that_the_format_lacks() -> None:
    item = CASES["contradiction-01"]
    financed = Fact(FactKey.FINANCED, True, FactState.REPORTED, "answer-11")
    with pytest.raises(ValueError, match="the format of the case lacks this fact"):
        replace(item, statements=(*item.statements, financed))
