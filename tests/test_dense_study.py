"""Tests of the studies of the dense search and the rank fusion."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from bb_bench import Abstention, Lab
from bb_testkit import LabContract, StrategyContract

from lexreason.retrieval import KeywordSearch
from studies.lex_ret_001 import lab as first
from studies.lex_ret_001.strategy import load_units
from studies.lex_ret_002 import lab as second
from studies.lex_ret_002.strategy import load_law
from studies.lex_ret_003 import catalogue, report
from studies.lex_ret_003 import lab as study
from studies.lex_ret_003.strategy import NO_MATCH, Ranked
from studies.lex_ret_004 import lab as spans

ROOT = Path(__file__).resolve().parent.parent
STUDIES = {"lex_ret_003": (study.LAB, first), "lex_ret_004": (spans.LAB, second)}


def factory(lab: Lab, retriever):
    components = {
        "retriever": lab.catalogue.components[retriever],
        "index": lab.catalogue.components[study.INDEX],
    }
    return lab.strategy(components, {})


def variants(name: str) -> dict[str, dict[str, str]]:
    path = ROOT / "studies" / name / "study.json"
    return {item["id"]: item for item in json.loads(path.read_text(encoding="utf-8"))["variants"]}


class TestDense(StrategyContract):
    inputs = [case.input for case in first.cases()]  # noqa: RUF012

    def factory(self):
        return factory(study.LAB, study.DENSE)


class TestFused(StrategyContract):
    inputs = [case.input for case in second.cases()]  # noqa: RUF012

    def factory(self):
        return factory(spans.LAB, study.FUSED)


class TestSectionLab(LabContract):
    lab: Lab = study.LAB
    study = ROOT / "studies/lex_ret_003/study.json"


class TestSpanLab(LabContract):
    lab: Lab = spans.LAB
    study = ROOT / "studies/lex_ret_004/study.json"

    def test_every_metric_has_a_grader(self) -> None:
        # The precision is undefined without returned text, so only the report computes it.
        assert self.lab.graders.keys() == second.LAB.graders.keys()


def test_dense_report_is_current() -> None:
    command = [sys.executable, "-m", "studies.lex_ret_003.report", "--check"]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
    text = (ROOT / report.REPORT).read_text(encoding="utf-8")
    assert "mechanics and no legal quality" in text
    assert "neither the tests nor CI repeat" in text


def test_catalogue_is_current() -> None:
    assert study.CATALOGUE.read_text(encoding="utf-8") == catalogue.build()


@pytest.mark.parametrize("name", STUDIES)
def test_variants_differ_in_the_search_only(name: str) -> None:
    lab, base = STUDIES[name]
    items = variants(name)
    assert items.keys() == report.VARIANTS.keys()
    assert items["bm25"]["retriever"] == str(base.RETRIEVER)
    assert items["dense"]["index"] == items["fused"]["index"] == str(study.INDEX)
    assert lab.catalogue.datasets == base.LAB.catalogue.datasets
    assert lab.catalogue.protocols == base.LAB.catalogue.protocols
    assert lab.graders == base.LAB.graders
    assert lab.cases == base.LAB.cases
    assert lab.labels == base.LAB.labels


@pytest.mark.parametrize("name", STUDIES)
def test_variants_share_the_budget(name: str) -> None:
    lab, base = STUDIES[name]
    limits = base.budget()
    for retriever in (base.RETRIEVER, study.DENSE, study.FUSED):
        strategy = factory(lab, retriever)()
        for case in base.cases():
            answer = strategy.predict(case.input, seed=0)
            if isinstance(answer, Abstention):
                assert retriever == base.RETRIEVER
                continue
            assert len(answer.value["ranking"]) <= limits.ranking
            assert len(answer.value["context"]) <= 5
            assert answer.value["tokens"] <= 1000


def test_shared_class_repeats_the_baselines() -> None:
    """The class of L1 and L2 gives the answers of L0 when it gets the keyword search."""
    version, units = load_law(second.DATA / "law.json")
    entries = load_units(first.DATA / "law.json")
    pairs = (
        (study.LAB, first, Ranked(entries, KeywordSearch(entries), first.budget())),
        (spans.LAB, second, Ranked(units, KeywordSearch(units), second.budget(), version)),
    )
    for lab, base, ranked in pairs:
        baseline = factory(lab, base.RETRIEVER)()
        for case in base.cases():
            assert ranked.predict(case.input, seed=0) == baseline.predict(case.input, seed=0)
        assert ranked.predict({"question": "xyz"}, seed=0) == Abstention(NO_MATCH)


def test_unknown_index_is_refused() -> None:
    components = study.LAB.catalogue.components
    wrong = {"retriever": components[study.DENSE], "index": components[study.FUSED]}
    with pytest.raises(ValueError, match="unknown index"):
        study.LAB.strategy(wrong, {})


@pytest.mark.parametrize(
    ("lower", "upper", "text"),
    [(0.1, 0.2, "above zero"), (-0.2, -0.1, "below zero"), (0.0, 0.2, "contains zero")],
)
def test_report_reads_the_interval(lower: float, upper: float, text: str) -> None:
    assert text in report._reading({"lower": lower, "upper": upper})
