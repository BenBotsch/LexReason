"""Tests of the studies of the retrieval ladder."""

import json
import subprocess
import sys
from collections import Counter
from dataclasses import replace
from math import log2
from pathlib import Path

import pytest
from bb_bench import Abstention, Lab
from bb_testkit import LabContract, StrategyContract

from lexreason import ReviewState
from lexreason.ladder import section_of
from lexreason.links import load_links
from studies.lex_ret_005 import catalogue, report
from studies.lex_ret_005 import lab as study
from studies.lex_ret_005.strategy import VARIANTS, Law, build
from studies.lex_ret_006.lab import LAB as EXCEPTIONS
from studies.lex_ret_007.lab import LAB as UNSOLVABLE

ROOT = Path(__file__).resolve().parent.parent
LAW = Law.load(study.DATA / "law.json")
LABS = {"lex_ret_005": study.LAB, "lex_ret_006": EXCEPTIONS, "lex_ret_007": UNSOLVABLE}


def places(*items: str) -> list[dict[str, str]]:
    """Return places written as `section-version` or `section.paragraph-version`."""
    found = []
    for item in items:
        part, version = item.split("-")
        section, _, paragraph = part.partition(".")
        address = f"tgb/par-{section}" + (f"/abs-{paragraph}" if paragraph else "")
        found.append({"version": f"tgb-{section}-v{version}", "address": address})
    return found


def answers(variant: str) -> dict:
    step = build(variant, study.FILES, study.budget())
    return {case.id.value: step.predict(case.input, seed=0) for case in study.cases()}


class TestLadder(StrategyContract):
    inputs = [case.input for case in study.cases()]  # noqa: RUF012

    def factory(self):
        components = study.LAB.catalogue.components
        last = next(ref for ref, name in study.RETRIEVERS.items() if name == "exceptions")
        return study.strategy({"retriever": components[last], "index": components[study.INDEX]}, {})


class LadderLab(LabContract):
    def test_every_metric_has_a_grader(self) -> None:
        # Each partition has metrics of its own, and the report counts the abstentions.
        metrics = {
            metric.ref
            for protocol in self.lab.catalogue.protocols.values()
            for metric in protocol.metric_specs
        }
        covered = {reference for lab in LABS.values() for reference in lab.graders}
        assert self.lab.graders.keys() <= metrics
        assert metrics - covered == {study.ABSTENTION}


class TestVersionLab(LadderLab):
    lab: Lab = study.LAB
    study = ROOT / "studies/lex_ret_005/study.json"


class TestExceptionLab(LadderLab):
    lab: Lab = EXCEPTIONS
    study = ROOT / "studies/lex_ret_006/study.json"


class TestUnsolvableLab(LadderLab):
    lab: Lab = UNSOLVABLE
    study = ROOT / "studies/lex_ret_007/study.json"


def test_ladder_report_is_current() -> None:
    command = [sys.executable, "-m", "studies.lex_ret_005.report", "--check"]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
    text = (ROOT / report.REPORT).read_text(encoding="utf-8")
    assert "mechanics and no legal quality" in text
    assert "do not test the hypothesis of the project on real law" in text


def test_catalogue_is_current() -> None:
    assert study.CATALOGUE.read_text(encoding="utf-8") == catalogue.build()


def test_links_equal_the_extraction() -> None:
    recorded = load_links(study.DATA / "links.json")
    assert {replace(link, review=ReviewState.DRAFT) for link in recorded} == set(LAW.drafts())
    assert len(recorded) == len(LAW.drafts())


def test_labels_name_the_selected_versions() -> None:
    inputs = {case.id: case.input for case in study.cases()}
    entries = {(entry.version.id, entry.address) for entry in LAW.entries}
    for label in study.labels():
        item, choose = label.value, LAW.choose(inputs[label.case])
        for place in (*item["direct"], *item["exceptions"]):
            assert choose(section_of(place["address"])).version_id == place["version"]
            assert (place["version"], place["address"]) in entries
        if item["reason_code"] is not None:
            assert choose(item["provision"]).reason_code == item["reason_code"]


def test_data_has_the_planned_size() -> None:
    groups = {label.group.value: label.value["kind"] for label in study.labels()}
    assert Counter(name.partition("-")[0] for name in groups) == {
        "version": 12,
        "exception": 12,
        "unsolvable": 6,
    }
    kinds = Counter(groups.values())
    assert kinds["draft_edge"] + kinds["no_reference"] >= 4
    assert len(LAW.entries) <= 100


def test_hidden_exceptions_have_no_binding_edge() -> None:
    bound = {
        section_of(link.target)
        for link in load_links(study.DATA / "links.json")
        if link.review is ReviewState.REVIEWED
    }
    for label in study.labels():
        targets = {place["address"] for place in label.value["exceptions"]}
        if label.value["kind"] in {"draft_edge", "no_reference"}:
            assert not targets & bound
        else:
            assert targets <= bound


@pytest.mark.parametrize("variant", VARIANTS)
def test_variants_share_the_budget(variant: str) -> None:
    limits = study.budget()
    for answer in answers(variant).values():
        if isinstance(answer, Abstention):
            assert variant in {"temporal", "exceptions"}
            continue
        ranking = [(place["version"], place["address"]) for place in answer.value["ranking"]]
        assert len(ranking) <= limits.ranking
        assert len(set(ranking)) == len(ranking)
        assert len(answer.value["context"]) <= limits.units
        assert answer.value["tokens"] <= limits.tokens


@pytest.mark.parametrize("variant", ["temporal", "exceptions"])
def test_answers_contain_selected_versions_only(variant: str) -> None:
    found = answers(variant)
    for case in study.cases():
        answer, choose = found[case.id.value], LAW.choose(case.input)
        if isinstance(answer, Abstention):
            continue
        for name in ("ranking", "context", "neighbours", "excluded"):
            for place in answer.value[name]:
                assert choose(section_of(place["address"])).version_id == place["version"]
        for section, reason in answer.value["withheld"].items():
            assert choose(section).reason_code == reason


def test_steps_differ_in_one_part() -> None:
    for name, lab in LABS.items():
        plan = json.loads((ROOT / "studies" / name / "study.json").read_text(encoding="utf-8"))
        assert [item["id"] for item in plan["variants"]] == list(VARIANTS)
        assert {item.get("index") for item in plan["variants"][1:]} == {str(study.INDEX)}
        assert lab.catalogue.datasets == study.LAB.catalogue.datasets
    fused, temporal = answers("fused"), answers("temporal")
    for case, answer in temporal.items():
        if isinstance(answer, Abstention):
            continue
        # L3 keeps the order of L2 for the entries that both contain.
        before = [item for item in fused[case].value["ranking"] if item in answer.value["ranking"]]
        assert before == [item for item in answer.value["ranking"] if item in before]


@pytest.mark.parametrize(
    ("ranking", "expected"),
    [
        (["4.1-1", "4.1-2"], 1),
        (["4.1-2", "4.1-1"], 0),
        (["4.2-2", "4.1-1"], 0),
        (["4.2-1", "14-2", "4.1-1"], 1),
        (["1.1-1", "1.2-1", "2-1", "5-1", "4.1-1"], 1),
        (["1.1-1", "1.2-1", "2-1", "5-1", "6-1", "4.1-1"], 0),
        (["5-1"], 0),
    ],
)
def test_version_accuracy_by_hand(ranking: list[str], expected: float) -> None:
    label = {"direct": places("4.1-1"), "exceptions": []}
    assert study.version_accuracy({"ranking": places(*ranking)}, label) == expected


def test_version_accuracy_needs_every_unit() -> None:
    label = {"direct": places("10.1-2", "10.2-2"), "exceptions": []}
    assert study.version_accuracy({"ranking": places("10.1-2", "10.2-2")}, label) == 1
    assert study.version_accuracy({"ranking": places("10.1-2", "10.1-1", "10.2-2")}, label) == 0
    assert study.version_accuracy({"ranking": places("10.1-2")}, label) == 0


def test_exception_recall_by_hand() -> None:
    label = {"direct": places("20-1"), "exceptions": places("32-1", "33-1")}
    assert study.exception_recall({"context": places("20-1", "32-1")}, label) == 0.5
    assert study.exception_recall({"context": places("33-1", "32-1")}, label) == 1
    assert study.exception_recall({"context": places("20-1", "32-2")}, label) == 0


def test_abstention_counts_as_a_miss() -> None:
    assert all(grader.missing == 0 for lab in LABS.values() for grader in lab.graders.values())


def test_wrong_version_is_not_relevant() -> None:
    label = {"direct": places("4.1-1"), "exceptions": places("31-1")}
    answer = {"ranking": places("4.1-2", "31-1")}
    assert study.recall_at_5(answer, label) == 0.5
    assert study.ndcg_at_10(answer, label) == pytest.approx((1 / log2(3)) / (1 + 1 / log2(3)))


def test_label_without_a_unit_is_refused() -> None:
    label = {"direct": [], "exceptions": []}
    for grade in (study.version_accuracy, study.exception_recall, study.recall_at_5):
        with pytest.raises(ValueError, match="no unit"):
            grade({"ranking": [], "context": []}, label)


def test_unknown_parts_are_refused() -> None:
    components = study.LAB.catalogue.components
    dense = next(ref for ref, name in study.RETRIEVERS.items() if name == "dense")
    with pytest.raises(ValueError, match="unknown retriever"):
        study.strategy({"retriever": components[study.INDEX]}, {})
    with pytest.raises(ValueError, match="unknown index"):
        study.strategy({"retriever": components[dense], "index": components[dense]}, {})
    with pytest.raises(ValueError, match="unknown variant"):
        build("other", study.FILES, study.budget())


def test_search_without_a_match_abstains() -> None:
    data = {**study.cases()[0].input, "question": "xyz"}
    assert build("bm25", study.FILES, study.budget()).predict(data, seed=0) == Abstention(
        "no_match"
    )
