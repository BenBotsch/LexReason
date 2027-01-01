# ruff: noqa: E501
# The report template keeps each paragraph on one line, like all Markdown files here.
"""Compare the steps L0 to L4 of the retrieval ladder offline.

Run `python -m studies.lex_ret_005.report` and add `--check` to compare the committed report
with a new run without writing anything. The run covers `lex-ret-005`, `lex-ret-006` and
`lex-ret-007` and reads the stored vectors, so it needs no model.
"""

import argparse
import json
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from collections.abc import Callable, Mapping
from itertools import pairwise
from pathlib import Path
from statistics import fmean
from typing import Any

from bb_bench import Lab, RunRecord, compare
from bb_bench.scorer import read_predictions, read_scores
from bb_bench.statistics import bootstrap_interval
from bb_contracts import CaseId, Prediction, PredictionStatus, Reference

from lexreason import ReviewState
from lexreason.ladder import section_of
from lexreason.links import LinkKind, load_links
from studies.lex_ret_005.lab import (
    ABSTENTION,
    ACCURACY,
    DATA,
    EXCEPTION_RECALL,
    LAB,
    NDCG,
    PROTOCOL,
    RECALL,
    ROOT,
    cases,
    labels,
)
from studies.lex_ret_005.strategy import Law
from studies.lex_ret_006.lab import LAB as EXCEPTIONS
from studies.lex_ret_007.lab import LAB as UNSOLVABLE

RESULT = Path("reports/retrieval-ladder-v1.json")
REPORT = Path("reports/retrieval-ladder-v1.md")
COST = ROOT / "reports" / "retrieval-ladder-cost.json"
ENCODER = ROOT / "reports" / "encoder-bge-m3-ladder.json"
VARIANTS = {
    "bm25": "L0, keywords",
    "dense": "L1, dense",
    "fused": "L2, fusion",
    "temporal": "L3, versions",
    "exceptions": "L4, exceptions",
}
SHORT = {name: text.split(",")[0] for name, text in VARIANTS.items()}
PAIRS = tuple(pairwise(VARIANTS))
STUDIES: dict[str, Lab] = {
    "lex-ret-005": LAB,
    "lex-ret-006": EXCEPTIONS,
    "lex-ret-007": UNSOLVABLE,
}
PRIMARY = {
    "lex-ret-005": (ACCURACY, ("fused", "temporal")),
    "lex-ret-006": (EXCEPTION_RECALL, ("temporal", "exceptions")),
}
NAMES = {
    str(ACCURACY): "Applicable version",
    str(EXCEPTION_RECALL): "Exception recall",
    str(RECALL): "Recall@5",
    str(NDCG): "nDCG@10",
}
KINDS = {
    "validity": "Version by its period",
    "transitional_rule": "Transitional rule",
    "delivery_after_change": "Delivery after the change",
    "one_edge": "One edge",
    "two_edges": "Two edges",
    "draft_edge": "Link is a draft",
    "no_reference": "No reference in the text",
}

type Predictions = Mapping[CaseId, Prediction]


def measure(runs: Path) -> dict[str, Any]:
    """Execute the three studies in the folder and return their results."""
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
    catalogue, law = LAB.catalogue, Law.load(DATA / "law.json")
    rules = json.loads((PROTOCOL / "metrics.yaml").read_text(encoding="utf-8"))
    return {
        "schema": "retrieval-ladder-report@1",
        "command": "python -m studies.lex_ret_005.report",
        "protocol": rules["protocol"],
        "datasets": {
            str(reference): str(item.sha256) for reference, item in catalogue.datasets.items()
        },
        "components": {
            str(reference): str(item.digest) for reference, item in catalogue.components.items()
        },
        "entries": len(law.entries),
        "links": _links(),
        "studies": {name: _study(runs / name, name, rules["interval"], law) for name in STUDIES},
    }


def _package(name: str) -> str:
    return name.replace("-", "_")


def _links() -> dict[str, int]:
    """Count the links of the law by their use."""
    links = load_links(DATA / "links.json")
    exceptions = [link for link in links if link.kind is LinkKind.EXCEPTION]
    drafts = sum(link.review is not ReviewState.REVIEWED for link in exceptions)
    return {
        "reviewed_exceptions": len(exceptions) - drafts,
        "draft_exceptions": drafts,
        "not_followed": len(links) - len(exceptions),
    }


def _study(runs: Path, name: str, rules: Mapping[str, Any], law: Law) -> dict[str, Any]:
    lab = STUDIES[name]
    folders = {variant: runs / f"{name}.{variant}.s17.a1" for variant in VARIANTS}
    predictions = {
        variant: read_predictions(folder, RunRecord.read(folder))
        for variant, folder in folders.items()
    }
    variants = {}
    for variant, folder in folders.items():
        metrics = {
            str(reference): _metric(lab, reference, predictions[variant], rules)
            for reference in lab.graders
        }
        estimates = {
            score.metric_ref: score.estimate
            for score in read_scores(folder)
            if score.stratum is None
        }
        for reference in lab.graders:
            estimate, own = estimates[reference], metrics[str(reference)]["cases_weighted"]
            if estimate is None or abs(estimate - own) > 1e-9:
                raise ValueError(f"the bench reports another value for {reference}")
        variants[variant] = {
            "metrics": metrics,
            "outcomes": _outcomes(lab, predictions[variant]),
            **_contents(predictions[variant], law),
        }
    return {
        "partition": lab.partition,
        "variants": variants,
        "comparisons": [
            _difference(lab, rules, folders, pair, reference)
            for reference in lab.graders
            for pair in PAIRS
        ],
        "recall_changes": [
            _changes(lab, predictions[old], predictions[new]) | {"baseline": old, "candidate": new}
            for old, new in PAIRS
            if lab.graders
        ],
    }


def _expected(lab: Lab) -> list[tuple[CaseId, str, Any]]:
    """Return the identifier, the group and the label of each case of the partition."""
    groups = next(
        partition.groups
        for split in lab.catalogue.splits.values()
        for partition in split.partitions
        if partition.name == lab.partition
    )
    return [
        (label.case, label.group.value, label.value) for label in labels() if label.group in groups
    ]


def _values(lab: Lab, metric: Reference, predictions: Predictions) -> dict[CaseId, float]:
    grade: Callable[[Any, Any], Any] = lab.graders[metric].grade
    return {
        case: float(grade(item.value, label)) if item.status is PredictionStatus.OK else 0.0
        for case, _, label in _expected(lab)
        for item in [predictions[case]]
    }


def _metric(
    lab: Lab, metric: Reference, predictions: Predictions, rules: Mapping[str, Any]
) -> dict[str, Any]:
    values = _values(lab, metric, predictions)
    groups: dict[str, list[float]] = defaultdict(list)
    kinds: dict[str, str] = {}
    for case, group, label in _expected(lab):
        groups[group].append(values[case])
        kinds[group] = label["kind"]
    means = {group: fmean(items) for group, items in groups.items()}
    numbers = list(means.values())
    interval, _ = bootstrap_interval(
        len(numbers),
        lambda indices: fmean(numbers[index] for index in indices),
        seed=rules["seed"],
        draws=rules["draws"],
    )
    if interval is None:
        raise ValueError(f"{metric} has no interval")
    by_kind: dict[str, list[float]] = defaultdict(list)
    for group, value in means.items():
        by_kind[kinds[group]].append(value)
    return {
        "groups_weighted": fmean(numbers),
        "lower": interval[0],
        "upper": interval[1],
        "cases_weighted": fmean(values.values()),
        "by_kind": {
            kind: {"groups": len(items), "value": fmean(items)} for kind, items in by_kind.items()
        },
    }


def _outcomes(lab: Lab, predictions: Predictions) -> dict[str, Any]:
    """Count answers, abstentions and failures, and the abstentions with the right reason."""
    counts = dict.fromkeys(
        ("cases", "answered", "correct_abstention", "other_abstention", "failed"), 0
    )
    cases_of: dict[str, list[str]] = defaultdict(list)
    for case, _, label in _expected(lab):
        item = predictions[case]
        if item.status is PredictionStatus.OK:
            outcome = "answered"
        elif item.status is not PredictionStatus.ABSTAIN:
            outcome = "failed"
        elif label["reason_code"] is not None and item.reason_code == label["reason_code"]:
            outcome = "correct_abstention"
        else:
            outcome = "other_abstention"
        counts["cases"] += 1
        counts[outcome] += 1
        if outcome != "answered":
            cases_of[str(item.reason_code)].append(str(case))
    return {**counts, "reasons": {name: cases_of[name] for name in sorted(cases_of)}}


def _contents(predictions: Predictions, law: Law) -> dict[str, Any]:
    """Count the questions whose context has text of a version that does not apply."""
    questions = {case.id: case.input for case in cases()}
    wrong, withheld = 0, Counter[str]()
    for case, item in predictions.items():
        if item.status is not PredictionStatus.OK:
            continue
        answer: Any = item.value
        choose = law.choose(questions[case])
        wrong += any(
            choose(section_of(place["address"])).version_id != place["version"]
            for place in (*answer["context"], *answer["neighbours"])
        )
        withheld.update(answer["withheld"].values())
    return {
        "questions_with_wrong_version": wrong,
        "withheld_sections": {name: withheld[name] for name in sorted(withheld)},
    }


def _changes(lab: Lab, old: Predictions, new: Predictions) -> dict[str, Any]:
    """Name the questions whose Recall@5 falls or rises from one step to the next."""
    before, after = _values(lab, RECALL, old), _values(lab, RECALL, new)
    return {
        "lost": [str(case) for case in before if after[case] < before[case]],
        "gained": [str(case) for case in before if after[case] > before[case]],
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
        protocol=next(iter(lab.catalogue.protocols.values())),
        metric=metric,
        weighting=rules["weighting"],
        seed=rules["seed"],
        draws=rules["draws"],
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


def render(result: Mapping[str, Any], cost: Mapping[str, Any], encoder: Mapping[str, Any]) -> str:
    """Return the report as Markdown. All numbers come from the results."""
    versions, exceptions, unsolvable = (result["studies"][name] for name in STUDIES)
    first, second = (_primary(result, name) for name in PRIMARY)
    links = result["links"]
    kinds = exceptions["variants"]["bm25"]["metrics"][str(EXCEPTION_RECALL)]["by_kind"]
    hidden = sum(kinds[kind]["groups"] for kind in ("draft_edge", "no_reference"))
    last = unsolvable["variants"]["temporal"]["outcomes"]
    undated = sum(len(last["reasons"].get(name, ())) for name in ("unknown_date", "disputed_date"))
    return f"""# Retrieval ladder from L0 to L4, version 1

> **This report shows mechanics and no legal quality.** The law `tgb` and all questions are fictional. The values do not test the hypothesis of the project on real law and give no reason to expect the same gain there.

`python -m studies.lex_ret_005.report` writes this file and [retrieval-ladder-v1.json](retrieval-ladder-v1.json), which contains all values. The tests repeat the run and compare both files. The run reads stored vectors, so neither the tests nor CI repeat the step from the text to the vector.

## Question

Does the selection of the version reduce the number of wrong versions, and do typed references find exceptions in other sections? L0 to L2 are the keyword search, the dense search and their fusion, which ignore all dates. L3 keeps only the version that applies to the case in the ranking of L2. L4 inserts the exceptions of each hit directly behind it. [ADR-019](../docs/adr/ADR-019-temporal-selection-and-exceptions.md) fixed the steps, the metrics and the comparisons before the first run.

All variants search the same {result["entries"]} entries with the same vectors and the same budget of 10 ranks, 5 units and 1000 tokens. An entry is a unit in one version of its section.

## Primary comparisons

{_sentence(first, "lex-ret-005")}

{_sentence(second, "lex-ret-006")}

## Applicable version

The study `lex-ret-005` has {_size(versions)} with an applicable version. A question is a hit if the applicable version of every directly relevant unit is among the first five ranks and no other version of the same section stands above it. Every group has the same weight. The brackets contain 95 percent bootstrap intervals over the groups.

{_levels(versions)}

{_differences(versions)}

{_kinds(versions, str(ACCURACY))}

## Exceptions in another section

The study `lex-ret-006` has {_size(exceptions)} that need a rule and its exception. The exception recall is the share of the required exceptions among the units of the context.

{_levels(exceptions)}

{_differences(exceptions)}

{_kinds(exceptions, str(EXCEPTION_RECALL))}

The links were extracted from the text of the law. L4 follows the {links["reviewed_exceptions"]} reviewed exception links. It ignores {links["draft_exceptions"]} drafts, and {links["not_followed"]} link from a definition is not followed. In {hidden} of the groups, no binding edge leads to the exception, so L4 can find it through the search only.

## Losses in Recall@5

L3 and L4 can push a relevant unit out of the first five ranks. The table names each question whose Recall@5 changes from one step to the next.

{_losses(result)}

## Text of a version that does not apply

The table counts the questions whose context contains at least one unit of another version than the selected one, neighbours included. L0 to L2 know no date, so a high number is expected. L3 and L4 reach zero by construction.

{_wrong(result)}

## Questions without a selectable version

The study `lex-ret-007` has {_size(unsolvable)}. A correct abstention names the reason of the label. This study is described only and has no comparison, because L0 to L2 have no way to abstain for such a reason.

{_abstentions(unsolvable)}

L3 answers {last["answered"]} of these questions, because the search puts another section first. The abstention is decided by the first rank only. For {undated} of the questions the date is unknown or disputed, and then every section has the same reason, so the abstention does not depend on the search.

## Latency and cost

`python scripts/ladder_cost.py` measured the times on one computer with the processor {cost["processor"]}. The medians come from {cost["repeats"]} repetitions with {cost["questions"]} questions each. Building includes reading the law and the vectors. The record is in [retrieval-ladder-cost.json](retrieval-ladder-cost.json), and no check compares it.

{_times(cost, encoder)}

The encoder was measured separately in a single run, which [encoder-bge-m3-ladder.json](encoder-bge-m3-ladder.json) records. It computed {encoder["units"]} different texts once with {1000 * encoder["seconds"]["per_unit"]:.0f} ms each. Its largest physical memory was {encoder["peak_memory_bytes"] / 1e9:.2f} GB. All steps run locally, so there are no fees.

## Limits

- The same language model wrote the law, the questions, the labels and the review state of the links. No person reviewed them.
- L3 uses the same rules that define its labels. A gain in the applicable version is therefore expected. The study shows that the steps work together, and not how often a real question needs them.
- The fictional law contains exceptions of exceptions on purpose. In the confirmed copy of the BGB, a second edge reaches a further unit for only 7 of 259 units with an exception.
- Exceptions without a reference in the text stay invisible for L4.
- The intervals describe the constructed groups only. With so few groups they are unreliable.
- All secondary comparisons are reported without a correction for their number.
- The law has {result["entries"]} entries. The times cannot be transferred to a law with thousands of units.
- The comparison on real versions follows in [LX-02-10](../docs/planning/features/LX-02-10-ladder-on-real-versions.md).
"""


def _primary(result: Mapping[str, Any], name: str) -> Mapping[str, Any]:
    metric, pair = PRIMARY[name]
    items: list[dict[str, Any]] = result["studies"][name]["comparisons"]
    return next(
        item
        for item in items
        if (item["metric"], item["baseline"], item["candidate"]) == (str(metric), *pair)
    )


def _sentence(item: Mapping[str, Any], study: str) -> str:
    return (
        f"On `{study}`, {SHORT[item['candidate']]} changes `{item['metric']}` against"
        f" {SHORT[item['baseline']]} by {item['difference']:+.3f}. The 95 percent bootstrap"
        f" interval reaches from {item['lower']:+.3f} to {item['upper']:+.3f}. {_reading(item)}"
    )


def _reading(item: Mapping[str, Any]) -> str:
    if item["lower"] > 0:
        return "The interval lies above zero."
    if item["upper"] < 0:
        return "The interval lies below zero."
    return "The interval contains zero, so the study shows no clear difference."


def _size(study: Mapping[str, Any]) -> str:
    questions = study["variants"]["bm25"]["outcomes"]["cases"]
    return f"{questions} questions in {questions // 2} groups"


def _table(head: list[str], rows: list[list[str]]) -> str:
    lines = [head, ["---"] * len(head), *rows]
    return "\n".join(f"| {' | '.join(line)} |" for line in lines)


def _levels(study: Mapping[str, Any]) -> str:
    return _table(
        ["Metric", *VARIANTS.values()],
        [
            [
                NAMES[name],
                *(
                    f"{item['groups_weighted']:.3f} ({item['lower']:.3f} to {item['upper']:.3f})"
                    for variant in VARIANTS
                    for item in [study["variants"][variant]["metrics"][name]]
                ),
            ]
            for name in study["variants"]["bm25"]["metrics"]
        ],
    )


def _differences(study: Mapping[str, Any]) -> str:
    rows: dict[str, list[str]] = {}
    for item in study["comparisons"]:
        rows.setdefault(NAMES[item["metric"]], []).append(
            f"{item['difference']:+.3f} ({item['lower']:+.3f} to {item['upper']:+.3f})"
        )
    return _table(
        ["Difference", *(f"{SHORT[new]} against {SHORT[old]}" for old, new in PAIRS)],
        [[name, *values] for name, values in rows.items()],
    )


def _kinds(study: Mapping[str, Any], metric: str) -> str:
    values = {name: item["metrics"][metric]["by_kind"] for name, item in study["variants"].items()}
    return _table(
        [f"{NAMES[metric]} by kind", "Groups", *VARIANTS.values()],
        [
            [
                KINDS[kind],
                str(item["groups"]),
                *(f"{values[variant][kind]['value']:.3f}" for variant in VARIANTS),
            ]
            for kind, item in values["bm25"].items()
        ],
    )


def _losses(result: Mapping[str, Any]) -> str:
    return _table(
        ["Study", "Step", "Lower Recall@5", "Higher Recall@5"],
        [
            [
                f"`{name}`",
                f"{SHORT[item['candidate']]} against {SHORT[item['baseline']]}",
                *(
                    f"{len(item[side])}: {', '.join(f'`{case}`' for case in item[side])}"
                    if item[side]
                    else "0"
                    for side in ("lost", "gained")
                ),
            ]
            for name, study in result["studies"].items()
            for item in study["recall_changes"]
        ],
    )


def _wrong(result: Mapping[str, Any]) -> str:
    return _table(
        ["Study", "Questions", *VARIANTS.values()],
        [
            [
                f"`{name}`",
                str(study["variants"]["bm25"]["outcomes"]["cases"]),
                *(
                    str(study["variants"][variant]["questions_with_wrong_version"])
                    for variant in VARIANTS
                ),
            ]
            for name, study in result["studies"].items()
        ],
    )


def _abstentions(study: Mapping[str, Any]) -> str:
    outcomes = {name: item["outcomes"] for name, item in study["variants"].items()}
    names = {
        "correct_abstention": "Abstention with the right reason",
        "other_abstention": "Abstention with another reason",
        "answered": "Answer",
        "failed": "Failure",
    }
    rate = [f"{item['correct_abstention'] / item['cases']:.3f}" for item in outcomes.values()]
    return _table(
        ["Outcome", *VARIANTS.values()],
        [
            [f"`{ABSTENTION}`", *rate],
            *(
                [text, *(str(item[name]) for item in outcomes.values())]
                for name, text in names.items()
            ),
        ],
    )


def _times(cost: Mapping[str, Any], encoder: Mapping[str, Any]) -> str:
    return _table(
        ["Step", "Building the index", "Search per question", "Encoder per question"],
        [
            [
                text,
                f"{cost['variants'][variant]['build_ms']:.0f} ms",
                f"{cost['variants'][variant]['question_ms']:.2f} ms",
                "none"
                if variant == "bm25"
                else f"{1000 * encoder['seconds']['per_question']:.0f} ms",
            ]
            for variant, text in VARIANTS.items()
        ],
    )


def main() -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    check = parser.parse_args().check
    with tempfile.TemporaryDirectory() as folder:
        result = measure(Path(folder))
    records = (json.loads(path.read_text(encoding="utf-8")) for path in (COST, ENCODER))
    contents = {
        RESULT: json.dumps(result, indent=2, allow_nan=False) + "\n",
        REPORT: render(result, *records),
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
