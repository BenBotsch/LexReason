"""Tests of the study of the keyword baseline. Its law and its questions are fictional."""

import json
import subprocess
import sys
from math import log2
from pathlib import Path

import pytest
from bb_bench import Abstention, Lab, Label
from bb_contracts import CaseId, Prediction, PredictionStatus, RunId
from bb_testkit import LabContract, StrategyContract

from lexreason.retrieval import Budget
from studies.lex_ret_001 import catalogue, report
from studies.lex_ret_001 import lab as study
from studies.lex_ret_001.strategy import NO_MATCH, load_units

ROOT = Path(__file__).resolve().parent.parent


def canonical_text(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


FACTORY = study.strategy({"retriever": study.LAB.catalogue.components[study.RETRIEVER]}, {})


class TestKeywordBaseline(StrategyContract):
    inputs = [case.input for case in study.cases()]  # noqa: RUF012

    def factory(self):
        return FACTORY


class TestLab(LabContract):
    lab: Lab = study.LAB
    study = ROOT / "studies/lex_ret_001/study.json"


def test_retrieval_report_is_current() -> None:
    command = [sys.executable, "-m", "studies.lex_ret_001.report", "--check"]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
    assert "mechanics and no legal quality" in (ROOT / report.REPORT).read_text(encoding="utf-8")


def test_catalogue_is_current() -> None:
    assert study.CATALOGUE.read_text(encoding="utf-8") == catalogue.build()


def test_same_budget() -> None:
    """The limits come from the protocol, and every answer keeps them."""
    assert study.budget() == Budget(ranking=10, units=5, tokens=1000)
    strategy = FACTORY()
    for case in study.cases():
        answer = strategy.predict(case.input, seed=0).value
        assert len(answer["ranking"]) <= 10
        assert len(answer["context"]) <= 5
        assert answer["tokens"] <= 1000
        assert answer["context"] + answer["excluded"] == answer["ranking"][:5]
        assert not set(answer["neighbours"]) & set(answer["context"])


def test_recall_and_ndcg_by_hand() -> None:
    answer = {"ranking": ["x", "a", "y", "z", "w", "b"]}
    label = {"relevant": ["a", "b", "c"]}
    assert study.recall_at_5(answer, label) == pytest.approx(1 / 3)
    gain = 1 / log2(3) + 1 / log2(7)
    assert study.ndcg_at_10(answer, label) == pytest.approx(gain / (1 + 1 / log2(3) + 1 / 2))
    assert study.ndcg_at_10({"ranking": ["a", "b", "c"]}, label) == pytest.approx(1)
    late = {"ranking": [*map(str, range(10)), "a"]}
    assert study.ndcg_at_10(late, label) == 0


def test_question_without_a_relevant_unit_is_refused() -> None:
    with pytest.raises(ValueError, match="no relevant unit"):
        study.recall_at_5({"ranking": ["a"]}, {"relevant": []})


@pytest.mark.parametrize("status", [PredictionStatus.ABSTAIN, PredictionStatus.FAILED])
def test_missing_answer_counts_as_zero(status: PredictionStatus) -> None:
    labels = study.labels()
    predictions = {}
    for number, label in enumerate(labels):
        answer = {"ranking": label.value["relevant"], "excluded": []}
        ok = number >= len(labels) / 2
        predictions[label.case] = Prediction(
            RunId("run"),
            label.case,
            PredictionStatus.OK if ok else status,
            canonical_text(answer) if ok else None,
            reason_code=None if ok else "reason",
        )
    result = report.summarize(predictions, labels)
    for metric in result["metrics"].values():
        assert metric["groups_weighted"] == pytest.approx(0.5)
    missing = "abstained" if status is PredictionStatus.ABSTAIN else "failed"
    assert result["counts"][missing] == len(labels) / 2


def test_removed_relevant_unit_is_counted() -> None:
    labels = study.labels()
    predictions = {
        label.case: Prediction(
            RunId("run"),
            label.case,
            PredictionStatus.OK,
            canonical_text(
                {"ranking": label.value["relevant"], "excluded": label.value["relevant"][:1]}
            ),
        )
        for label in labels
    }
    result = report.summarize(predictions, labels)
    assert result["token_limit"]["relevant_removed"] == len(labels)
    assert result["metrics"][str(study.RECALL)]["groups_weighted"] == 1


def test_question_without_a_hit_leads_to_abstention() -> None:
    assert FACTORY().predict({"question": "xyz"}, seed=0) == Abstention(NO_MATCH)


def test_input_does_not_reveal_the_case() -> None:
    for case in study.cases():
        assert set(case.input) == {"question"}


def test_data_follow_the_decision() -> None:
    law = json.loads((study.DATA / "law.json").read_text(encoding="utf-8"))
    assert "Fictional" in law["notice"]
    assert len(law["sections"]) >= 30
    addresses = {unit.address for unit in load_units(study.DATA / "law.json")}
    labels: list[Label] = study.labels()
    assert len({label.group for label in labels}) == 20
    assert {label.case for label in labels} == {case.id for case in study.cases()}
    assert CaseId("retrieval-01-1") in {label.case for label in labels}
    for value in (label.value for label in labels):
        assert value["relevant"]
        assert set(value["relevant"]) <= addresses
        assert (len(value["relevant"]) > 1) == (value["kind"] == "several_units")
