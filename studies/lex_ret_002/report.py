# ruff: noqa: E501
# The report template keeps each paragraph on one line, like all Markdown files here.
"""Measure the evidence spans of the keyword baseline offline and write the report.

Run `python -m studies.lex_ret_002.report` and add `--check` to compare the committed
report with a new run without writing anything.
"""

import argparse
import json
import subprocess
import sys
import tempfile
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from statistics import fmean
from typing import Any

from bb_bench import Label, RunRecord
from bb_bench.scorer import read_predictions, read_scores
from bb_bench.statistics import bootstrap_interval
from bb_contracts import CaseId, Prediction, PredictionStatus

from studies.lex_ret_001.lab import NDCG, RECALL, ndcg_at_10, recall_at_5
from studies.lex_ret_002.lab import (
    DATA,
    DATASET,
    LAB,
    PROTOCOL,
    ROOT,
    SPAN_F1,
    SPAN_PRECISION,
    SPAN_RECALL,
    labels,
    span_score,
)
from studies.lex_ret_002.strategy import load_law

HERE = Path(__file__).resolve().parent
RESULT = Path("reports/retrieval-v2.json")
REPORT = Path("reports/retrieval-v2.md")
SPAN_METRICS = {
    str(SPAN_PRECISION): "precision",
    str(SPAN_RECALL): "recall",
    str(SPAN_F1): "f1",
}
NAMES = {
    str(RECALL): "Recall@5, primary",
    str(NDCG): "nDCG@10",
    str(SPAN_PRECISION): "Span precision",
    str(SPAN_RECALL): "Span recall",
    str(SPAN_F1): "Span F1",
}
KINDS = {
    "one_sentence": "One sentence",
    "several_sentences": "Several sentences of one unit",
    "several_units": "Sentences of several units",
}


def measure(runs: Path) -> dict[str, Any]:
    """Execute the study in the folder and return its results."""
    # The bench separates strategies and scores by process, so they run in another one.
    subprocess.run(
        [
            *(sys.executable, "-m", "bb_bench.cli", "run", str(HERE / "study.json")),
            *("--lab", "studies.lex_ret_002.lab:LAB", "--runs", str(runs), "--offline"),
        ],
        cwd=ROOT,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    folder = runs / "lex-ret-002.bm25.s17.a1"
    result = summarize(read_predictions(folder, RunRecord.read(folder)), labels())
    estimates = {
        score.metric_ref: score.estimate for score in read_scores(folder) if score.stratum is None
    }
    for reference in LAB.graders:
        estimate, own = estimates[reference], result["metrics"][str(reference)]["cases_weighted"]
        if estimate is None or abs(estimate - own) > 1e-9:
            raise ValueError(f"the bench reports another value for {reference}")
    catalogue = LAB.catalogue
    return {
        "schema": "evidence-span-report@1",
        "command": "python -m studies.lex_ret_002.report",
        "dataset": {"ref": str(DATASET), "digest": str(catalogue.datasets[DATASET].sha256)},
        "components": {
            str(reference): str(item.digest) for reference, item in catalogue.components.items()
        },
        "budget": json.loads((PROTOCOL / "protocol.yaml").read_text(encoding="utf-8"))["budget"],
        **result,
    }


def summarize(
    predictions: Mapping[CaseId, Prediction], expected: Iterable[Label]
) -> dict[str, Any]:
    """Compute all values of the report from the stored predictions."""
    rules = json.loads((PROTOCOL / "metrics.yaml").read_text(encoding="utf-8"))["interval"]
    version, units = load_law(DATA / "law.json")
    lengths = {unit.address: len(unit.text) for unit in units}
    views: dict[str, _Values] = {name: _Values() for name in ("hits", "with_neighbours", "best")}
    kinds: dict[str, set[str]] = defaultdict(set)
    counts = dict.fromkeys(("cases", "answered", "abstained", "failed"), 0)
    for label in expected:
        item, group = predictions[label.case], label.group.value
        data: Any = label.value
        kinds[data["kind"]].add(group)
        counts["cases"] += 1
        ok = item.status is PredictionStatus.OK
        abstained = item.status is PredictionStatus.ABSTAIN
        counts["answered" if ok else "abstained" if abstained else "failed"] += 1
        answer: Any = item.value if ok else None
        whole = [
            {"version": version, "address": address, "start": 0, "end": lengths[address]}
            for address in data["relevant"]
        ]
        for reference, metric in ((RECALL, recall_at_5), (NDCG, ndcg_at_10)):
            views["hits"].add(str(reference), group, metric(answer, data) if ok else 0.0)
        for view, score in (
            ("hits", span_score(answer, data)),
            ("with_neighbours", span_score(answer, data, neighbours=True)),
            ("best", span_score({"context": whole}, data)),
        ):
            for name, attribute in SPAN_METRICS.items():
                views[view].add(name, group, getattr(score, attribute))
    metrics = {}
    for name in NAMES:
        means = views["hits"].means(name)
        interval, _ = bootstrap_interval(
            len(means), _mean_of(list(means.values())), seed=rules["seed"], draws=rules["draws"]
        )
        if interval is None:
            raise ValueError(f"{name} has no interval")
        metrics[name] = {
            "groups_weighted": fmean(means.values()),
            "lower": interval[0],
            "upper": interval[1],
            "cases_weighted": views["hits"].mean(name),
            "undefined": views["hits"].undefined[name],
            "by_kind": {
                kind: fmean(chosen) if chosen else None
                for kind in KINDS
                for chosen in [[means[group] for group in sorted(kinds[kind]) if group in means]]
            },
        }
    return {
        "counts": {"groups": len(set().union(*kinds.values())), **counts},
        "groups_by_kind": {kind: len(kinds[kind]) for kind in KINDS},
        "interval": rules,
        "metrics": metrics,
        **{
            view: {
                name: {
                    "groups_weighted": fmean(views[view].means(name).values()),
                    "undefined": views[view].undefined[name],
                }
                for name in SPAN_METRICS
            }
            for view in ("with_neighbours", "best")
        },
    }


class _Values:
    """Defined values per metric and group, with the number of undefined ones."""

    def __init__(self) -> None:
        self._values: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
        self.undefined: dict[str, int] = defaultdict(int)

    def add(self, name: str, group: str, value: float | None) -> None:
        if value is None:
            self.undefined[name] += 1
        else:
            self._values[name][group].append(value)

    def means(self, name: str) -> dict[str, float]:
        return {group: fmean(values) for group, values in self._values[name].items()}

    def mean(self, name: str) -> float:
        return fmean(value for values in self._values[name].values() for value in values)


def _mean_of(means: Sequence[float]) -> Any:
    return lambda drawn: fmean(means[position] for position in drawn)


def render(result: Mapping[str, Any]) -> str:
    """Return the report as Markdown. All numbers come from the result."""
    counts, rules, metrics = result["counts"], result["interval"], result["metrics"]
    budget = {name: item["value"] for name, item in result["budget"].items()}
    rows = "\n".join(
        f"| {text} | {metrics[name]['groups_weighted']:.3f} | {metrics[name]['lower']:.3f} to {metrics[name]['upper']:.3f} | {metrics[name]['cases_weighted']:.3f} | {metrics[name]['undefined']} |"
        for name, text in NAMES.items()
    )
    views = "\n".join(
        f"| {text} | "
        + " | ".join(f"{values[name]['groups_weighted']:.3f}" for name in SPAN_METRICS)
        + f" | {values[str(SPAN_PRECISION)]['undefined']} |"
        for text, values in (
            ("Hits only, as in the protocol", metrics),
            ("Hits and neighbouring paragraphs", result["with_neighbours"]),
            ("Exactly the relevant units", result["best"]),
        )
    )
    kinds = "\n".join(
        f"| {text} | {result['groups_by_kind'][kind]} | "
        + " | ".join(_number(metrics[name]["by_kind"][kind]) for name in NAMES)
        + " |"
        for kind, text in KINDS.items()
    )
    return f"""# Evidence spans of the keyword baseline

> **This report shows mechanics and no legal quality.** The law `vgb` and all questions are fictional. The values say nothing about the search in real law, and they are not comparable with [version 1](retrieval-v1.md), whose law and questions differ.

`python -m studies.lex_ret_002.report` writes this file and [retrieval-v2.json](retrieval-v2.json), which contains all values. The tests repeat the run and compare both files.

## Question

How much of the returned text is evidence, and how much of the evidence is returned? The search is the keyword baseline of [ADR-016](../docs/adr/ADR-016-keyword-baseline.md) with the same budget of {budget["context_units"]} units and {budget["context_tokens"]} tokens. [ADR-017](../docs/adr/ADR-017-evidence-spans.md) defines the positions and the metrics.

## Results

The study `lex-ret-002` has {counts["cases"]} questions in {counts["groups"]} groups. A group contains two wordings of the same question, and every group has the same weight. The intervals are 95 percent bootstrap intervals over groups with {rules["draws"]} draws and seed {rules["seed"]}.

| Metric | Groups weighted equally | Interval | Mean over all questions | Undefined |
|---|---|---|---|---|
{rows}

The search answered {counts["answered"]} questions, abstained on {counts["abstained"]} and failed on {counts["failed"]}. Without returned text the recall and the F1 are zero and the precision is undefined. A mean precision covers only the questions with returned text and must not be compared without the number of undefined ones.

## Effect of the returned text

The last row describes no search. It shows the values of an output that consists of exactly the relevant units, so the rest up to 1 is the price of returning whole units.

| Returned text | Precision | Recall | F1 | Undefined precisions |
|---|---|---|---|---|
{views}

## Kinds of evidence

| Evidence | Groups | Recall@5 | nDCG@10 | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
{kinds}

## Limits

- The law, the questions and the labels were written by the same language model on behalf of the maintainer, and no person reviewed them. The labels were fixed before the first run and were not changed afterwards.
- The search fills up to {budget["context_units"]} ranks for every question and has no rule to return less. A low precision is therefore expected and is no defect of the metric.
- A person may mark a shorter or longer passage as evidence. How far two persons agree is unmeasured.
- The index contains one version of the law. Only the tests of the metric cover a hit in a wrong version.
- The interval describes the {counts["groups"]} constructed groups only and does not extend to other data. With so few groups it is unreliable.
- The search is deterministic, so there is one run with seed 17, and the seed has no influence.
- Time, memory and hardware were not measured.
- Questions about real law need a review by a person and follow in [LX-02-09](../docs/planning/features/LX-02-09-questions-on-the-current-bgb.md).
"""


def _number(value: float | None) -> str:
    return "undefined" if value is None else f"{value:.3f}"


def main() -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    check = parser.parse_args().check
    with tempfile.TemporaryDirectory() as folder:
        result = measure(Path(folder))
    contents = {
        RESULT: json.dumps(result, indent=2, allow_nan=False) + "\n",
        REPORT: render(result),
    }
    outdated = []
    for path, text in contents.items():
        target = ROOT / path
        if not check:
            target.parent.mkdir(exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")
        elif not target.is_file() or target.read_text(encoding="utf-8") != text:
            outdated.append(path.as_posix())
    if outdated:
        print(f"outdated: {', '.join(outdated)}", file=sys.stderr)
        return 1
    print("the report matches a new run" if check else f"wrote {REPORT.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
