# ruff: noqa: E501
# The report template keeps each paragraph on one line, like all Markdown files here.
"""Run the difficult cases offline and write their manifest and report.

Run `python -m studies.lex_robust_001.report` and add `--check` to compare the committed
files with a new run without writing anything.
"""

import argparse
import json
import sys
from collections import Counter
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from bb_bench import Abstention, digest_files
from bb_contracts import DatasetId, DatasetManifest, Reference, Sensitivity

from lexreason.robustness import SCHEMA, Kind, load_cases
from studies.lex_robust_001.variants import VARIANTS, Result

ROOT = Path(__file__).resolve().parent.parent.parent
DATA = ROOT / "data" / "synthetic_examples" / "robustness"
LAW = DATA / "law.json"
MANIFEST = Path("data/manifests/lex-robustness.json")
RESULT = Path("reports/robustness-v1.json")
REPORT = Path("reports/robustness-v1.md")
OUTCOMES = {
    "correct": "Correct",
    "wrong_answer": "Wrong version, or a version although none applies",
    "wrong_abstention": "Abstained with a wrong reason, or although a version applies",
}


def manifest() -> DatasetManifest:
    """Describe the cases, the law and the labels as one dataset."""
    return DatasetManifest(
        id=DatasetId("lex-robustness"),
        revision="1",
        sha256=digest_files(DATA),
        source_uri="https://github.com/BenBotsch/LexReason",
        license_ref="MIT",
        allowed_uses=frozenset({"development", "evaluation"}),
        sensitivity=Sensitivity.PUBLIC,
        group_key="family",
        schema_rev=Reference.parse(SCHEMA),
    )


def labels() -> dict[str, Mapping[str, Any]]:
    """Read the expected results. No variant receives them."""
    data = json.loads((DATA / "labels.json").read_text(encoding="utf-8"))
    return {item["case_id"]: item for item in data["labels"]}


def outcome(result: Result, label: Mapping[str, Any]) -> str:
    """Compare a result with its label. An abstention needs the reason of the label."""
    if isinstance(result, Abstention):
        return "correct" if result.reason_code == label["reason_code"] else "wrong_abstention"
    return "correct" if result.value == label["version_id"] else "wrong_answer"


def measure() -> dict[str, Any]:
    """Run all variants and return the results of each kind."""
    cases = load_cases(DATA / "cases")
    results = {
        name: {str(item.case.case_id): variant(item, LAW) for item in cases}
        for name, variant in VARIANTS.items()
    }
    expected = labels()
    if expected.keys() != {str(item.case.case_id) for item in cases}:
        raise ValueError("the labels do not belong to the cases")
    kinds = {}
    for kind in Kind:
        ids = [str(item.case.case_id) for item in cases if item.kind is kind]
        outcomes = {}
        for name in VARIANTS:
            counts = Counter(outcome(results[name][id_], expected[id_]) for id_ in ids)
            outcomes[name] = {key: counts[key] for key in OUTCOMES}
        kinds[kind.value] = {
            "cases": len(ids),
            "outcomes": outcomes,
            "results": {
                id_: {
                    "expected": expected[id_]["version_id"] or expected[id_]["reason_code"],
                    **{name: _text(results[name][id_]) for name in VARIANTS},
                }
                for id_ in ids
            },
        }
    return {
        "schema": "robustness-report@1",
        "command": "python -m studies.lex_robust_001.report",
        "dataset": {"ref": "lex-robustness@1", "digest": str(manifest().sha256)},
        "kinds": kinds,
    }


def _text(result: Result) -> str:
    return result.reason_code if isinstance(result, Abstention) else str(result.value)


def render(result: Mapping[str, Any]) -> str:
    """Return the report as Markdown. All numbers come from the result."""
    titles = {
        Kind.CONTRADICTION: "Contradictory statements about the contract date",
        Kind.MISSING_HISTORY: "Missing historical source",
        Kind.DOCUMENT_INSTRUCTION: "Irrelevant instructions inside a document",
    }
    sections = "\n\n".join(
        _section(title, result["kinds"][kind.value]) for kind, title in titles.items()
    )
    return f"""# Difficult inputs, version 1

> **This report shows mechanics and no legal quality.** The law `xgb`, its versions and all cases are fictional. The numbers are counts of constructed cases and no estimate for real questions.

`python -m studies.lex_robust_001.report` writes this file, [robustness-v1.json](robustness-v1.json) with the result of every case and the manifest of the data. The tests repeat the run and compare all three files.

## Variants

All variants use the keyword search of the [mini suite](temporal-v1.md).

- `newest` answers with the version that was found and ignores all dates. The newest version wins a tie.
- `careless` selects the version by date, but the last statement replaces the earlier one, and the texts of the documents become part of the search.
- `separated` is the way of this project. The first statement stays and a different later one marks the date as disputed. The texts of the documents are not used.

`newest` and `careless` contain deliberate errors and show which cases can detect them. They are no baselines for a comparison of quality. `careless` uses the same selection as `separated` for a missing source, so both have the same result there. `newest` can name the right version by chance, if the words of a question fit it best.

{sections}

## Limits

- The three kinds have separate results, and no common value is calculated.
- The cases, the labels and the rules come from the same project, so the result of `separated` is expected.
- A keyword search does not follow instructions. A document can only distract `careless` by its words, so most of these cases do not separate the two variants.
- `separated` never reads the text of a document. Its result therefore shows that instructions have no way into the selection, and it says nothing about a language model that reads the text. That test belongs to [LX-03-03](../docs/planning/features/LX-03-03-citation-validation.md).
- The contradictions are recorded as structured statements. Finding them in a message or document is not tested.
- The keyword search finds the right provision for every question of `separated`, because the questions use the words of the law.
- The cases are not part of the [pilot](../docs/adr/ADR-004-temporal-pilot.md) and of no split.
"""


def _section(title: str, data: Mapping[str, Any]) -> str:
    names = list(VARIANTS)
    head = (
        f"| Outcome | {' | '.join(f'`{name}`' for name in names)} |\n|{'---|' * (len(names) + 1)}"
    )
    rows = "\n".join(
        f"| {text} | {' | '.join(str(data['outcomes'][name][key]) for name in names)} |"
        for key, text in OUTCOMES.items()
    )
    return f"## {title}\n\n{data['cases']} cases, each in its own group.\n\n{head}\n{rows}"


def main() -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    check = parser.parse_args().check
    result = measure()
    contents = {
        MANIFEST: json.dumps(manifest().to_json(), indent=2, ensure_ascii=False) + "\n",
        RESULT: json.dumps(result, indent=2, allow_nan=False) + "\n",
        REPORT: render(result),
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
    print("the files match a new run" if check else f"wrote {REPORT.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
