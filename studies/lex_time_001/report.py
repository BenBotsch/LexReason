# ruff: noqa: E501
# The report template keeps each paragraph on one line, like all Markdown files here.
"""Run the mini suite offline and write its report.

Run `python -m studies.lex_time_001.report` and add `--check` to compare the committed
report with a new run without writing anything.
"""

import argparse
import json
import subprocess
import sys
import tempfile
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from bb_bench import Comparison, Label, RunRecord, compare
from bb_bench.scorer import read_predictions
from bb_contracts import CaseId, Prediction, PredictionStatus, Reference

from studies.lex_time_001.lab import ABSTENTION_LAB, DATASET, LAB, PROTOCOL, ROOT, labels

HERE = Path(__file__).resolve().parent
RESULT = Path("reports/temporal-v1.json")
REPORT = Path("reports/temporal-v1.md")
VARIANTS = ("keyword", "temporal")
OUTCOMES = ("correct_reason", "other_reason", "answered", "failed")


def abstentions(
    predictions: Mapping[CaseId, Prediction], expected: Iterable[Label]
) -> dict[str, int]:
    """Count the outcomes of the cases whose label names a reason.

    Only an abstention with the reason of the label is correct. A failure is never one.
    """
    counts = dict.fromkeys(OUTCOMES, 0)
    for label in expected:
        reason = label.value["reason_code"]  # type: ignore[index]
        if reason is None:
            continue
        item = predictions[label.case]
        if item.status is PredictionStatus.OK:
            counts["answered"] += 1
        elif item.status is PredictionStatus.FAILED:
            counts["failed"] += 1
        else:
            counts["correct_reason" if item.reason_code == reason else "other_reason"] += 1
    return counts


def measure(runs: Path) -> dict[str, Any]:
    """Execute both studies in the folder and return their results."""
    for study, lab in (("study", "LAB"), ("abstention", "ABSTENTION_LAB")):
        # The bench separates strategies and scores by process, so they run in another one.
        subprocess.run(
            [
                *(sys.executable, "-m", "bb_bench.cli", "run", str(HERE / f"{study}.json")),
                *("--lab", f"studies.lex_time_001.lab:{lab}", "--runs", str(runs), "--offline"),
            ],
            cwd=ROOT,
            check=True,
            stdout=subprocess.DEVNULL,
        )
    rules = json.loads((PROTOCOL / "metrics.yaml").read_text(encoding="utf-8"))
    catalogue = LAB.catalogue
    comparison = compare(
        *(runs / f"lex-time-001.{variant}.s17.a1" for variant in VARIANTS),
        protocol=catalogue.protocols[Reference.parse(rules["protocol"])],
        metric=Reference.parse(rules["primary"]),
        weighting=rules["interval"]["weighting"],
        seed=rules["interval"]["seed"],
        draws=rules["interval"]["draws"],
    )
    counts = {}
    for variant in VARIANTS:
        folder = runs / f"lex-time-001-abstention.{variant}.s17.a1"
        counts[variant] = abstentions(read_predictions(folder, RunRecord.read(folder)), labels())
    return {
        "schema": "temporal-report@1",
        "command": "python -m studies.lex_time_001.report",
        "dataset": {"ref": str(DATASET), "digest": str(catalogue.datasets[DATASET].sha256)},
        "components": {
            str(reference): str(item.digest) for reference, item in catalogue.components.items()
        },
        "comparison": _checked(comparison).to_json(),
        "abstention": {"partition": ABSTENTION_LAB.partition, "outcomes": counts},
    }


def _checked(comparison: Comparison) -> Comparison:
    if comparison.interval is None:
        raise ValueError(f"the comparison has no interval: {comparison.reason_code}")
    return comparison


def render(result: Mapping[str, Any]) -> str:
    """Return the report as Markdown. All numbers come from the result."""
    comparison, outcomes = result["comparison"], result["abstention"]["outcomes"]
    sides = comparison["baseline"], comparison["candidate"]
    planned = sum(outcomes["keyword"].values())
    names = {
        "correct_reason": "Abstained with the correct reason",
        "other_reason": "Abstained with another reason",
        "answered": "Answered although no version applies",
        "failed": "Failed",
    }
    rows = "\n".join(
        f"| {text} | {outcomes['keyword'][name]} | {outcomes['temporal'][name]} |"
        for name, text in names.items()
    )
    rates = [outcomes[variant]["correct_reason"] / planned for variant in VARIANTS]
    return f"""# Temporal mini suite, version 1

> **This report shows mechanics and no legal quality.** The law, its versions and all questions are fictional. Constructed cases do not prove that LexReason finds the right version of a real provision, and the values say nothing about hybrid search.

`python -m studies.lex_time_001.report` writes this file and [temporal-v1.json](temporal-v1.json), which contains all values. The tests repeat the run and compare both files.

## Question

Both variants use the same keyword search over the texts of the fictional law `mgb`. `keyword` answers with the version that was found, and the newest version wins a tie. `temporal` takes only the provision from this hit and selects its version with `lexreason.versions.select_version`. Both receive the same input, and `keyword` ignores the dates in it.

## Applicable version

The study `lex-time-001` measures `applicable_version_accuracy@1` on {comparison["cases"]} cases in {comparison["groups"]} groups with exactly one applicable version. A group contains all questions about one provision, and every group has the same weight.

| Value | `keyword` | `temporal` |
|---|---|---|
| Accuracy, groups weighted equally | {sides[0]["estimate"]:.3f} | {sides[1]["estimate"]:.3f} |
| Accuracy over all cases | {sides[0]["score"]:.3f} | {sides[1]["score"]:.3f} |
| Coverage | {sides[0]["coverage"]:.3f} | {sides[1]["coverage"]:.3f} |

The difference is {comparison["difference"]:.3f}, and the 95 percent bootstrap interval over groups reaches from {comparison["lower"]:.3f} to {comparison["upper"]:.3f} with {comparison["draws"]} draws and seed {comparison["seed"]}.

## Abstention on unsolvable cases

The second study `lex-time-001-abstention` contains {planned} cases in {planned} groups without an applicable version, one for each tested reason. The bench does not measure `correct_abstention_rate@1`, so the report counts it from the stored predictions. An abstention is correct only with the reason of the label, and a failure is never one.

| Outcome | `keyword` | `temporal` |
|---|---|---|
{rows}
| `correct_abstention_rate@1` | {rates[0]:.3f} | {rates[1]:.3f} |

`keyword` abstains only if no word matches, so its result follows from its design.

## Limits

- The data, the labels and the selection come from the same project, and the cases were built to exercise the rules. A high value of `temporal` is therefore expected and is no evidence for the hypothesis of the project.
- The questions of `suite-08` avoid the words of their provision on purpose. Both variants find another provision there, so a correct selection does not repair a wrong search.
- The interval describes the {comparison["groups"]} constructed groups only. With so few groups it is unreliable, and it does not extend to other data.
- Both variants are deterministic, so there is one run with seed 17, and the seed has no influence.
- The suite does not use the pilot of 20 disputes, and the test partition of the pilot stays unused.
- Time, memory and hardware were not measured.
- The comparison of hybrid search on real, reviewed versions follows in [LX-02-03](../docs/planning/features/LX-02-03-temporal-and-graph.md).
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
