# ruff: noqa: E501
# The report template keeps each paragraph on one line, like all Markdown files here.
"""Compare the keyword baseline, the dense search and the rank fusion offline.

Run `python -m studies.lex_ret_003.report` and add `--check` to compare the committed
report with a new run without writing anything. The run covers `lex-ret-003` and
`lex-ret-004` and reads the stored vectors, so it needs no model.
"""

import argparse
import json
import subprocess
import sys
import tempfile
from collections.abc import Mapping
from pathlib import Path
from types import ModuleType
from typing import Any

from bb_bench import Lab, RunRecord, compare
from bb_bench.scorer import read_predictions, read_scores
from bb_contracts import Reference

from studies.lex_ret_001 import lab as first
from studies.lex_ret_001 import report as first_report
from studies.lex_ret_002 import lab as second
from studies.lex_ret_002 import report as second_report
from studies.lex_ret_003.lab import LAB as SECTIONS
from studies.lex_ret_003.lab import MANIFEST, ROOT
from studies.lex_ret_004.lab import LAB as SPANS

RESULT = Path("reports/dense-and-rrf-v1.json")
REPORT = Path("reports/dense-and-rrf-v1.md")
COST = ROOT / "reports" / "encoder-bge-m3.json"
VARIANTS = {"bm25": "L0, keywords", "dense": "L1, dense", "fused": "L2, fusion"}
# Candidate after baseline. The first pair is the primary comparison.
PAIRS = (("bm25", "dense"), ("bm25", "fused"), ("dense", "fused"))
STUDIES: dict[str, tuple[Lab, ModuleType, ModuleType]] = {
    "lex-ret-003": (SECTIONS, first, first_report),
    "lex-ret-004": (SPANS, second, second_report),
}


def measure(runs: Path) -> dict[str, Any]:
    """Execute both studies in the folder and return their results."""
    # The bench separates strategies and scores by process, so they run in other ones.
    processes = [
        subprocess.Popen(
            [
                *(sys.executable, "-m", "bb_bench.cli", "run"),
                str(ROOT / "studies" / _package(name) / "study.json"),
                *("--lab", f"studies.{_package(name)}.lab:LAB"),
                *("--runs", str(runs / name), "--offline"),
            ],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
        )
        for name in STUDIES
    ]
    if any([process.wait() for process in processes]):
        raise RuntimeError("a study failed")
    return {
        "schema": "dense-and-rrf-report@1",
        "command": "python -m studies.lex_ret_003.report",
        "model": json.loads(MANIFEST.read_text(encoding="utf-8")),
        "studies": {name: _study(runs / name, name) for name in STUDIES},
    }


def _package(name: str) -> str:
    return name.replace("-", "_")


def _study(runs: Path, name: str) -> dict[str, Any]:
    lab, source, report = STUDIES[name]
    rules = json.loads((source.PROTOCOL / "metrics.yaml").read_text(encoding="utf-8"))
    folders = {variant: runs / f"{name}.{variant}.s17.a1" for variant in VARIANTS}
    variants = {}
    for variant, folder in folders.items():
        result = report.summarize(read_predictions(folder, RunRecord.read(folder)), source.labels())
        estimates = {
            score.metric_ref: score.estimate
            for score in read_scores(folder)
            if score.stratum is None
        }
        for reference in lab.graders:
            estimate, own = estimates[reference], result["metrics"][str(reference)]
            if estimate is None or abs(estimate - own["cases_weighted"]) > 1e-9:
                raise ValueError(f"the bench reports another value for {reference}")
        variants[variant] = result
    return {
        "protocol": rules["protocol"],
        "datasets": {
            str(reference): str(item.sha256) for reference, item in lab.catalogue.datasets.items()
        },
        "components": {
            str(reference): str(item.digest) for reference, item in lab.catalogue.components.items()
        },
        "variants": variants,
        "comparisons": [
            _difference(lab, rules, folders, pair, reference)
            for reference in lab.graders
            for pair in PAIRS
        ],
    }


def _difference(
    lab: Lab,
    rules: Mapping[str, Any],
    folders: Mapping[str, Path],
    pair: tuple[str, str],
    metric: Reference,
) -> dict[str, Any]:
    comparison = compare(
        *(folders[variant] for variant in pair),
        protocol=lab.catalogue.protocols[Reference.parse(rules["protocol"])],
        metric=metric,
        weighting=rules["interval"]["weighting"],
        seed=rules["interval"]["seed"],
        draws=rules["interval"]["draws"],
    )
    if comparison.interval is None:
        raise ValueError(f"the comparison has no interval: {comparison.reason_code}")
    return {
        "metric": str(metric),
        "baseline": pair[0],
        "candidate": pair[1],
        "difference": comparison.difference,
        "lower": comparison.interval[0],
        "upper": comparison.interval[1],
    }


def render(result: Mapping[str, Any], cost: Mapping[str, Any]) -> str:
    """Return the report as Markdown. All numbers come from the results."""
    sections, spans = (result["studies"][name] for name in STUDIES)
    model, seconds = result["model"], cost["seconds"]
    counts = [study["variants"]["bm25"]["counts"] for study in (sections, spans)]
    rules = sections["variants"]["bm25"]["interval"]
    primary = sections["comparisons"][0]
    abstained = sum(
        variant["counts"]["abstained"] + variant["counts"]["failed"]
        for study in (sections, spans)
        for variant in study["variants"].values()
    )
    return f"""# Dense search and rank fusion, version 1

> **This report shows mechanics and no legal quality.** The laws `qgb` and `vgb` and all questions are fictional. The values say nothing about the search in real law and give no reason to prefer a model.

`python -m studies.lex_ret_003.report` writes this file and [dense-and-rrf-v1.json](dense-and-rrf-v1.json), which contains all values. The tests repeat the run and compare both files. The run reads stored vectors, so neither the tests nor CI repeat the step from the text to the vector.

## Question

What does a search by meaning add to the keyword search, and what does the fusion of both add? L0 is the baseline of [ADR-016](../docs/adr/ADR-016-keyword-baseline.md). L1 ranks by the cosine similarity of [{model["repository"]}]({model["terms_uri"]}) in the revision `{model["revision"]}`. L2 fuses both rankings with k = 60. [ADR-018](../docs/adr/ADR-018-dense-search-and-rank-fusion.md) fixed the model, all parameters and the comparisons before the first run. All variants share the units, the budget and the questions.

## Primary comparison

On `lex-ret-003`, L1 changes Recall@5 against L0 by {primary["difference"]:+.3f}. The 95 percent bootstrap interval reaches from {primary["lower"]:+.3f} to {primary["upper"]:+.3f}. {_reading(primary)}

## Results on the law `qgb`

The study `lex-ret-003` has {counts[0]["cases"]} questions in {counts[0]["groups"]} groups. Every group has the same weight. The intervals come from {rules["draws"]} draws over groups with seed {rules["seed"]}.

{_levels(sections, first_report.METRICS)}

{_differences(sections)}

{_kinds(sections, first_report.KINDS, str(first.RECALL))}

## Results on the law `vgb`

The study `lex-ret-004` has {counts[1]["cases"]} questions in {counts[1]["groups"]} groups and adds the evidence spans of [ADR-017](../docs/adr/ADR-017-evidence-spans.md). The bench does not grade the precision, so it has no difference in the second table. The number of undefined precisions is {_undefined(spans)}.

{_levels(spans, second_report.NAMES)}

{_differences(spans)}

{_kinds(spans, second_report.KINDS, str(second.SPAN_RECALL))}

## Cost of the encoder

`scripts/embed.py` computed the vectors of {cost["units"]} units and {cost["questions"]} questions once. The record is in [encoder-bge-m3.json](encoder-bge-m3.json). It describes a single run without repetition and without control over other programs on the computer.

| Value | Result |
|---|---|
| Size of the files | {sum(file["size"] for file in model["files"]) / 1e9:.2f} GB |
| Check of the files and loading | {seconds["load_and_verify"]:.1f} s |
| Time per unit | {1000 * seconds["per_unit"]:.0f} ms |
| Time per question | {1000 * seconds["per_question"]:.0f} ms |
| Largest physical memory | {cost["peak_memory_bytes"] / 1e9:.2f} GB |
| Processor | {cost["processor"]} |

The keyword search needs no model. Its time was not measured.

## Limits

- The laws, the questions and the labels were written by the same language model on behalf of the maintainer, and no person reviewed them. L0 had been measured on them before L1 and L2 were planned. The data and the labels were not changed since then.
- A question that avoids the words of its provision was written for this purpose. The share of such questions does not describe real users, so the size of a difference cannot be transferred.
- The dense search ranks every unit for every question. L1 and L2 therefore never abstain, even if no unit fits. The three variants had {abstained} abstentions and failures in total.
- Both laws are so small that the limit of 100 ranks in the fusion has no effect.
- All secondary comparisons are reported without a correction for their number.
- Whether the model has seen similar texts in its training is unknown.
- The intervals describe the constructed groups only. With so few groups they are unreliable.
- Questions about real law need a review by a person and follow in [LX-02-09](../docs/planning/features/LX-02-09-questions-on-the-current-bgb.md).
"""


def _reading(item: Mapping[str, Any]) -> str:
    if item["lower"] > 0:
        return "The interval lies above zero."
    if item["upper"] < 0:
        return "The interval lies below zero."
    return "The interval contains zero, so the study shows no clear difference."


def _undefined(study: Mapping[str, Any]) -> str:
    name = str(second.SPAN_PRECISION)
    return ", ".join(
        f"{study['variants'][variant]['metrics'][name]['undefined']} for {text.split(',')[0]}"
        for variant, text in VARIANTS.items()
    )


def _table(head: list[str], rows: list[list[str]]) -> str:
    lines = [head, ["---"] * len(head), *rows]
    return "\n".join(f"| {' | '.join(line)} |" for line in lines)


def _levels(study: Mapping[str, Any], names: Mapping[str, Any]) -> str:
    return _table(
        ["Metric", *VARIANTS.values()],
        [
            [
                _title(name),
                *(
                    f"{item['groups_weighted']:.3f} ({item['lower']:.3f} to {item['upper']:.3f})"
                    for variant in VARIANTS
                    for item in [study["variants"][variant]["metrics"][name]]
                ),
            ]
            for name in names
        ],
    )


def _differences(study: Mapping[str, Any]) -> str:
    items = {
        (item["metric"], item["baseline"], item["candidate"]): item for item in study["comparisons"]
    }
    metrics = dict.fromkeys(item["metric"] for item in study["comparisons"])
    short = {name: text.split(",")[0] for name, text in VARIANTS.items()}
    return _table(
        ["Difference", *(f"{short[new]} against {short[old]}" for old, new in PAIRS)],
        [
            [
                _title(name),
                *(
                    f"{item['difference']:+.3f} ({item['lower']:+.3f} to {item['upper']:+.3f})"
                    for pair in PAIRS
                    for item in [items[(name, *pair)]]
                ),
            ]
            for name in metrics
        ],
    )


def _kinds(study: Mapping[str, Any], kinds: Mapping[str, str], metric: str) -> str:
    groups = study["variants"]["bm25"]["groups_by_kind"]
    return _table(
        [f"{_title(metric)} by kind", "Groups", *VARIANTS.values()],
        [
            [
                text,
                str(groups[kind]),
                *(
                    f"{study['variants'][variant]['metrics'][metric]['by_kind'][kind]:.3f}"
                    for variant in VARIANTS
                ),
            ]
            for kind, text in kinds.items()
        ],
    )


def _title(name: str) -> str:
    return second_report.NAMES[name].removesuffix(", primary")


def main() -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    check = parser.parse_args().check
    with tempfile.TemporaryDirectory() as folder:
        result = measure(Path(folder))
    contents = {
        RESULT: json.dumps(result, indent=2, allow_nan=False) + "\n",
        REPORT: render(result, json.loads(COST.read_text(encoding="utf-8"))),
    }
    outdated = []
    for path, text in contents.items():
        target = ROOT / path
        if not check:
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
