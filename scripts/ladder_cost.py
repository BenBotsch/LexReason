"""Measure the time of the five steps of the retrieval ladder on this computer.

The script writes `reports/retrieval-ladder-cost.json`. The values depend on the computer and
on other programs, so no check compares them. Run it with
`uv run python scripts/ladder_cost.py --processor NAME`.
"""

import argparse
import json
import platform
import sys
import time
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # For the studies, which are no part of the package.

from studies.lex_ret_005.lab import FILES, budget, cases  # noqa: E402
from studies.lex_ret_005.strategy import VARIANTS, build  # noqa: E402

COST = ROOT / "reports" / "retrieval-ladder-cost.json"
REPEATS = 5


def measure(variant: str) -> dict[str, float]:
    """Return the median times of one variant in milliseconds."""
    builds, questions = [], []
    for _ in range(REPEATS):
        start = time.perf_counter()
        step = build(variant, FILES, budget())
        builds.append(time.perf_counter() - start)
        for case in cases():
            start = time.perf_counter()
            step.predict(case.input, seed=0)
            questions.append(time.perf_counter() - start)
    return {
        "build_ms": round(1000 * median(builds), 2),
        "question_ms": round(1000 * median(questions), 2),
    }


def main() -> None:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--processor", help="name of the processor for the record")
    args = parser.parse_args()
    record = {
        "schema": "ladder-cost@1",
        "command": "python scripts/ladder_cost.py",
        "repeats": REPEATS,
        "questions": len(cases()),
        "variants": {variant: measure(variant) for variant in VARIANTS},
        "processor": args.processor or platform.processor(),
        "system": platform.platform(),
        "python": platform.python_version(),
    }
    COST.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {COST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
