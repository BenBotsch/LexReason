# ruff: noqa: E501
# The report template keeps each paragraph on one line, like all Markdown files here.
"""Run the keyword baseline offline and write its report.

Run `python -m studies.lex_ret_001.report` and add `--check` to compare the committed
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

from studies.lex_ret_001.lab import (
    DATASET,
    LAB,
    NDCG,
    PROTOCOL,
    RECALL,
    RECALL_RANKS,
    ROOT,
    labels,
    ndcg_at_10,
    recall_at_5,
)

HERE = Path(__file__).resolve().parent
RESULT = Path("reports/retrieval-v1.json")
REPORT = Path("reports/retrieval-v1.md")
METRICS = {str(RECALL): recall_at_5, str(NDCG): ndcg_at_10}
KINDS = {
    "same_words": "Uses words of the provision",
    "other_words": "Avoids the words of the provision",
    "several_units": "Needs several units",
}


def measure(runs: Path) -> dict[str, Any]:
    """Execute the study in the folder and return its results."""
    # The bench separates strategies and scores by process, so they run in another one.
    subprocess.run(
        [
            *(sys.executable, "-m", "bb_bench.cli", "run", str(HERE / "study.json")),
            *("--lab", "studies.lex_ret_001.lab:LAB", "--runs", str(runs), "--offline"),
        ],
        cwd=ROOT,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    folder = runs / "lex-ret-001.bm25.s17.a1"
    result = summarize(read_predictions(folder, RunRecord.read(folder)), labels())
    estimates = {str(score.metric_ref): score.estimate for score in read_scores(folder)}
    for name, metric in result["metrics"].items():
        estimate = estimates[name]
        if estimate is None or abs(estimate - metric["cases_weighted"]) > 1e-9:
            raise ValueError(f"the bench reports another value for {name}")
    catalogue = LAB.catalogue
    return {
        "schema": "retrieval-report@1",
        "command": "python -m studies.lex_ret_001.report",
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
    values: dict[str, dict[str, list[float]]] = {name: defaultdict(list) for name in METRICS}
    kinds: dict[str, set[str]] = defaultdict(set)
    counts = dict.fromkeys(("cases", "answered", "abstained", "failed"), 0)
    limit = {"relevant_in_first_ranks": 0, "relevant_removed": 0, "excluded": 0}
    for label in expected:
        item, group = predictions[label.case], label.group.value
        data: Any = label.value
        kinds[data["kind"]].add(group)
        counts["cases"] += 1
        answer: Any = None
        if item.status is PredictionStatus.OK:
            counts["answered"] += 1
            answer = item.value
            relevant = set(data["relevant"])
            limit["relevant_in_first_ranks"] += len(
                relevant.intersection(answer["ranking"][:RECALL_RANKS])
            )
            limit["relevant_removed"] += len(relevant.intersection(answer["excluded"]))
            limit["excluded"] += len(answer["excluded"])
        else:
            abstained = item.status is PredictionStatus.ABSTAIN
            counts["abstained" if abstained else "failed"] += 1
        for name, metric in METRICS.items():
            values[name][group].append(0.0 if answer is None else metric(answer, data))
    metrics = {}
    for name, groups in values.items():
        means = [fmean(items) for items in groups.values()]
        interval, _ = bootstrap_interval(
            len(means), _mean_of(means), seed=rules["seed"], draws=rules["draws"]
        )
        if interval is None:
            raise ValueError(f"{name} has no interval")
        metrics[name] = {
            "groups_weighted": fmean(means),
            "lower": interval[0],
            "upper": interval[1],
            "cases_weighted": fmean(value for items in groups.values() for value in items),
            "by_kind": {
                kind: fmean(fmean(groups[group]) for group in sorted(kinds[kind])) for kind in KINDS
            },
        }
    return {
        "counts": {"groups": len(set().union(*kinds.values())), **counts},
        "groups_by_kind": {kind: len(kinds[kind]) for kind in KINDS},
        "interval": rules,
        "metrics": metrics,
        "token_limit": limit,
    }


def _mean_of(means: Sequence[float]) -> Any:
    return lambda drawn: fmean(means[position] for position in drawn)


def render(result: Mapping[str, Any]) -> str:
    """Return the report as Markdown. All numbers come from the result."""
    counts, limit, rules = result["counts"], result["token_limit"], result["interval"]
    recall, ndcg = (result["metrics"][name] for name in METRICS)
    budget = {name: item["value"] for name, item in result["budget"].items()}
    rows = "\n".join(
        f"| {text} | {result['groups_by_kind'][kind]} | {recall['by_kind'][kind]:.3f} | {ndcg['by_kind'][kind]:.3f} |"
        for kind, text in KINDS.items()
    )
    return f"""# Keyword baseline, version 1

> **This report shows mechanics and no legal quality.** The law `qgb` and all questions are fictional. The values say nothing about the search in real law, and they are no reference value for later steps on other data.

`python -m studies.lex_ret_001.report` writes this file and [retrieval-v1.json](retrieval-v1.json), which contains all values. The tests repeat the run and compare both files.

## Question

Does the keyword search run from the question to the final context within the fixed budget, and do the metrics count what the protocol says? The variant `bm25` ranks paragraphs, or whole sections without paragraphs, with BM25. [ADR-016](../docs/adr/ADR-016-keyword-baseline.md) fixes the unit, the parameters and the budget.

## Budget

A ranking has at most {budget["ranking_units"]} units. The first {budget["context_units"]} may enter the context, which holds at most {budget["context_tokens"]} tokens. Neighbouring paragraphs are added only after the ranking and never count as a hit.

## Results

The study `lex-ret-001` has {counts["cases"]} questions in {counts["groups"]} groups. A group contains two wordings of the same question, and every group has the same weight. The intervals are 95 percent bootstrap intervals over groups with {rules["draws"]} draws and seed {rules["seed"]}.

| Metric | Groups weighted equally | Interval | Mean over all questions |
|---|---|---|---|
| Recall@5, primary | {recall["groups_weighted"]:.3f} | {recall["lower"]:.3f} to {recall["upper"]:.3f} | {recall["cases_weighted"]:.3f} |
| nDCG@10 | {ndcg["groups_weighted"]:.3f} | {ndcg["lower"]:.3f} to {ndcg["upper"]:.3f} | {ndcg["cases_weighted"]:.3f} |

The search answered {counts["answered"]} questions, abstained on {counts["abstained"]} and failed on {counts["failed"]}. An abstention or a failure counts as zero.

| Kind of question | Groups | Recall@5 | nDCG@10 |
|---|---|---|---|
{rows}

## Effect of the token limit

Both metrics use the ranking before the token limit. Of {limit["relevant_in_first_ranks"]} relevant units among the first {budget["context_units"]} ranks, the limit removed {limit["relevant_removed"]}, and it removed {limit["excluded"]} units in total. The provisions of the fictional law are short, so this study cannot show the effect of the limit. The tests cover it with larger units.

## Limits

- The law, the questions and the labels were written by the same language model on behalf of the maintainer, and no person reviewed them. The labels were fixed before the first run and were not changed afterwards.
- A review after the first run found one label that is arguably incomplete. The question `retrieval-13-2` also concerns `qgb/par-28/abs-2`, but its label names only paragraph 1. The label stays as it is, because labels are not changed after a result is known.
- The kinds of questions were chosen on purpose. Their shares, and with them the overall values, do not describe the questions of real users.
- The search has no stemming, no splitting of compounds and no stop words. Frequent words such as articles can therefore produce hits without a relation to the question, so the search almost never abstains.
- The interval describes the {counts["groups"]} constructed groups only and does not extend to other data.
- The search is deterministic, so there is one run with seed 17, and the seed has no influence.
- The checklist is no part of this study. It has separate tests and does not change the ranking.
- Time, memory and hardware were not measured.
- Questions about real law need a review by a person and follow in [LX-02-09](../docs/planning/features/LX-02-09-questions-on-the-current-bgb.md).
"""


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
