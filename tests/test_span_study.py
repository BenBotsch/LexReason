"""Tests of the study of the evidence spans. Its law and its questions are fictional."""

import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest
from bb_bench import Abstention, Lab
from bb_contracts import Prediction, PredictionStatus, RunId
from bb_testkit import LabContract, StrategyContract

from studies.lex_ret_001 import lab as first
from studies.lex_ret_002 import catalogue, report
from studies.lex_ret_002 import lab as study
from studies.lex_ret_002.strategy import NO_MATCH, load_law

ROOT = Path(__file__).resolve().parent.parent
FACTORY = study.strategy({"retriever": study.LAB.catalogue.components[study.RETRIEVER]}, {})


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


class TestSpanBaseline(StrategyContract):
    inputs = [case.input for case in study.cases()]  # noqa: RUF012

    def factory(self):
        return FACTORY


class TestLab(LabContract):
    lab: Lab = study.LAB
    study = ROOT / "studies/lex_ret_002/study.json"

    def test_every_metric_has_a_grader(self) -> None:
        # The precision is undefined without returned text, so only the report computes it.
        metrics = {study.RECALL, study.NDCG, study.SPAN_RECALL, study.SPAN_F1}
        assert self.lab.graders.keys() == metrics


def test_span_report_is_current() -> None:
    command = [sys.executable, "-m", "studies.lex_ret_002.report", "--check"]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
    assert "mechanics and no legal quality" in (ROOT / report.REPORT).read_text(encoding="utf-8")


def test_catalogue_is_current() -> None:
    assert study.CATALOGUE.read_text(encoding="utf-8") == catalogue.build()


def test_protocol_keeps_the_first_metrics() -> None:
    old, new = (read(item.PROTOCOL / "protocol.yaml") for item in (first, study))
    added = {"span_precision", "span_recall", "span_f1"}
    assert [item for item in new["metric_specs"] if item["name"] not in added] == old[
        "metric_specs"
    ]
    assert {item["name"] for item in new["metric_specs"]} >= added
    changed = {"version", "label_schema", "metric_specs"}
    assert {key for key in old | new if old.get(key) != new.get(key)} == changed
    old, new = (read(item.PROTOCOL / "metrics.yaml") for item in (first, study))
    assert new["primary"] == old["primary"]
    assert new["interval"] == old["interval"]
    assert old["metrics"].items() <= new["metrics"].items()


def test_neighbours_are_reported_separately() -> None:
    def item(address: str, end: int) -> dict[str, object]:
        return {"version": "v", "address": address, "start": 0, "end": end}

    answer = {"context": [item("a", 10)], "neighbours": [item("b", 10)]}
    label = {"spans": [item("a", 5), item("b", 5)]}
    alone = study.span_score(answer, label)
    both = study.span_score(answer, label, neighbours=True)
    assert (alone.precision, alone.recall) == (0.5, 0.5)
    assert (both.precision, both.recall) == (0.5, 1)
    assert "neighbouring paragraphs" in (ROOT / report.REPORT).read_text(encoding="utf-8")


@pytest.mark.parametrize("status", [PredictionStatus.ABSTAIN, PredictionStatus.FAILED])
def test_missing_answers_in_the_report(status: PredictionStatus) -> None:
    """Half of the questions return exactly the reference and the others nothing."""
    labels = study.labels()
    predictions = {}
    for number, label in enumerate(labels):
        answer = {
            "ranking": label.value["relevant"],
            "context": label.value["spans"],
            "neighbours": [],
        }
        ok = number >= len(labels) / 2
        predictions[label.case] = Prediction(
            RunId("run"),
            label.case,
            PredictionStatus.OK if ok else status,
            json.dumps(answer, sort_keys=True, separators=(",", ":")) if ok else None,
            reason_code=None if ok else "reason",
        )
    result = report.summarize(predictions, labels)
    metrics = result["metrics"]
    for name in (study.RECALL, study.NDCG, study.SPAN_RECALL, study.SPAN_F1):
        assert metrics[str(name)]["groups_weighted"] == pytest.approx(0.5)
        assert metrics[str(name)]["undefined"] == 0
    precision = metrics[str(study.SPAN_PRECISION)]
    assert precision["groups_weighted"] == 1
    assert precision["undefined"] == len(labels) / 2
    assert precision["by_kind"]["one_sentence"] is None
    assert "undefined" in report.render({**result, "budget": report_budget()})


def report_budget() -> dict[str, object]:
    return read(study.PROTOCOL / "protocol.yaml")["budget"]


def test_question_without_a_hit_leads_to_abstention() -> None:
    assert FACTORY().predict({"question": "xyz"}, seed=0) == Abstention(NO_MATCH)


def test_same_budget() -> None:
    assert study.budget() == first.budget()
    for case in study.cases():
        answer = FACTORY().predict(case.input, seed=0).value
        assert len(answer["context"]) <= 5
        assert answer["tokens"] <= 1000


def test_label_of_another_version_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    version, units = load_law(study.DATA / "law.json")
    monkeypatch.setattr(study, "load_law", lambda _: (version + "-new", units))
    with pytest.raises(ValueError, match="unknown version"):
        study.labels()


def test_data_follow_the_decision() -> None:
    law = read(study.DATA / "law.json")
    assert "Fictional" in law["notice"]
    assert len(law["sections"]) >= 20
    for section in law["sections"]:
        for text in section["paragraphs"]:
            assert 2 <= len(re.findall(r"\.(?: |$)", text)) <= 4
    assert all(set(case.input) == {"question"} for case in study.cases())
    labels = study.labels()
    assert {label.case for label in labels} == {case.id for case in study.cases()}
    assert set(Counter(label.group for label in labels).values()) == {2}
    assert len(labels) == 24
    assert {label.value["kind"] for label in labels} == set(report.KINDS)
    for label in labels:
        several = len(label.value["relevant"]) > 1
        assert several == (label.value["kind"] == "several_units")
