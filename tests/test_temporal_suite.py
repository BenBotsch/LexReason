"""Tests of the temporal mini suite. Its law and all of its cases are fictional."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from bb_bench import Abstention, Answer, Lab, Label
from bb_contracts import CaseId, GroupId, Prediction, PredictionStatus, RunId
from bb_testkit import LabContract, StrategyContract

from lexreason.versions import Reason
from studies.lex_time_001 import catalogue, report
from studies.lex_time_001 import lab as suite
from studies.lex_time_001.strategy import NO_MATCH, KeywordNewest, KeywordTemporal

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "studies/lex_time_001"
LAW = suite.DATA / "law.json"
INPUTS = [case.input for case in suite.cases()]
QUESTION = INPUTS[0]


class TestKeywordNewest(StrategyContract):
    inputs = INPUTS

    def factory(self):
        return suite.strategy({"retriever": COMPONENTS["keyword-newest@1"]}, {})


class TestKeywordTemporal(StrategyContract):
    inputs = INPUTS

    def factory(self):
        return suite.strategy({"retriever": COMPONENTS["keyword-temporal@1"]}, {})


COMPONENTS = {str(ref): spec for ref, spec in suite.LAB.catalogue.components.items()}


class _Suite(LabContract):
    measured: frozenset = frozenset()

    def test_every_metric_has_a_grader(self) -> None:
        # The protocol has two metrics with separate populations, and a partition holds one.
        assert self.lab.graders.keys() == self.measured


class TestSolvable(_Suite):
    lab: Lab = suite.LAB
    study = STUDY / "study.json"
    measured = frozenset({suite.ACCURACY})


class TestUnsolvable(_Suite):
    lab: Lab = suite.ABSTENTION_LAB
    study = STUDY / "abstention.json"


def test_mini_suite_offline() -> None:
    """A new offline run leads to exactly the committed report."""
    command = [sys.executable, "-m", "studies.lex_time_001.report", "--check"]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr


def test_abstention_reported() -> None:
    result = json.loads((ROOT / report.RESULT).read_text(encoding="utf-8"))
    text = (ROOT / report.REPORT).read_text(encoding="utf-8")
    unsolvable = [label for label in suite.labels() if label.value["reason_code"]]
    assert result["comparison"]["cases"] + len(unsolvable) == len(suite.cases())
    for counts in result["abstention"]["outcomes"].values():
        assert sum(counts.values()) == len(unsolvable)
    assert "## Abstention on unsolvable cases" in text
    assert "do not prove" in text


def _prediction(status: PredictionStatus, reason: str | None) -> Prediction:
    value = '"mgb-1-v1"' if status is PredictionStatus.OK else None
    return Prediction(RunId("run"), CaseId("case"), status, value, reason_code=reason)


@pytest.mark.parametrize(
    ("status", "reason", "outcome"),
    [
        (PredictionStatus.ABSTAIN, "unknown_date", "correct_reason"),
        (PredictionStatus.ABSTAIN, "missing_version", "other_reason"),
        (PredictionStatus.OK, None, "answered"),
        (PredictionStatus.FAILED, "strategy_error", "failed"),
    ],
)
def test_only_the_expected_reason_is_a_correct_abstention(
    status: PredictionStatus, reason: str | None, outcome: str
) -> None:
    label = Label(CaseId("case"), GroupId("group"), {"reason_code": "unknown_date"})
    counts = report.abstentions({label.case: _prediction(status, reason)}, [label])
    assert {name for name, count in counts.items() if count} == {outcome}


def test_input_does_not_reveal_the_case() -> None:
    for case in suite.cases():
        assert set(case.input) == set(suite.INPUTS)
        assert case.id.value not in case.input_json
        assert case.group.value not in case.input_json


def test_accuracy_refuses_a_case_without_a_version() -> None:
    with pytest.raises(ValueError, match="no applicable version"):
        suite.names_version("mgb-1-v1", {"version_id": None})


def test_labels_refer_to_the_fictional_law() -> None:
    law = json.loads(LAW.read_text(encoding="utf-8"))
    versions = {item["id"]: item["provision"] for item in law["versions"]}
    rules = {item["id"] for item in law["rules"]}
    assert "Fictional" in law["notice"]
    for value in (label.value for label in suite.labels()):
        assert (value["version_id"] is None) != (value["reason_code"] is None)
        assert value["provision"] in versions.values()
        assert value["version_id"] is None or versions[value["version_id"]] == value["provision"]
        assert value["rule_id"] is None or value["rule_id"] in rules
        assert value["reason_code"] is None or Reason(value["reason_code"])


def test_catalogue_is_current() -> None:
    assert suite.CATALOGUE.read_text(encoding="utf-8") == catalogue.build()


@pytest.mark.parametrize("method", [KeywordNewest, KeywordTemporal])
def test_question_without_a_hit_leads_to_abstention(method: type) -> None:
    data = {**QUESTION, "question": "xyz"}
    assert method(LAW).predict(data, seed=0) == Abstention(NO_MATCH)


def test_only_the_temporal_variant_uses_the_date() -> None:
    dates = ("2010-03-31", "2010-04-01")
    questions = [{**QUESTION, "facts": {"contract_date": day}} for day in dates]
    newest = [KeywordNewest(LAW).predict(item, seed=0) for item in questions]
    temporal = [KeywordTemporal(LAW).predict(item, seed=0) for item in questions]
    assert newest == [Answer("mgb-1-v2")] * 2
    assert [item.value for item in temporal] == ["mgb-1-v1", "mgb-1-v2"]


def test_input_with_an_unknown_date_field_fails() -> None:
    with pytest.raises(ValueError, match="not a date"):
        KeywordTemporal(LAW).predict({**QUESTION, "facts": {"defect": None}}, seed=0)
