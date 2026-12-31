"""Write or check the manifests of the temporal pilot.

Run `python scripts/build_pilot.py` after a change of the cases and add `--check` to
compare the committed files with the cases without writing anything.
"""

import argparse
import json
import sys
from pathlib import Path

from bb_contracts import Partition, Reference, SplitId, SplitManifest

from lexreason.pilot import Pilot

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = Path("data/manifests/lex-temporal-pilot.json")
SPLITS = Path("protocols/temporal/v1/splits.json")

# Fixed before any system was measured. ADR-004 gives the reasons.
PARTITIONS = {
    "development": {"building-contract-2018", "sale-of-goods-2022"},
    "test": {"consumer-rights-2014", "law-of-obligations-2002"},
}


def build(pilot: Pilot) -> dict[Path, str]:
    """Return the content of both files."""
    split = SplitManifest(
        id=SplitId("lex-temporal-v1"),
        dataset_digest=pilot.digest,
        method=Reference.parse("norm-change-holdout@1"),
        seed=0,
        partitions=tuple(
            Partition(
                name,
                frozenset(b.case.family for b in pilot.base_cases if b.norm_change.id in changes),
            )
            for name, changes in PARTITIONS.items()
        ),
    )
    pilot.check_split(split)
    return {
        path: json.dumps(item.to_json(), indent=2, ensure_ascii=False) + "\n"
        for path, item in ((MANIFEST, pilot.manifest()), (SPLITS, split))
    }


def main() -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    check = parser.parse_args().check
    pilot = Pilot.load(ROOT / "data")
    outdated = []
    for path, text in build(pilot).items():
        target = ROOT / path
        if check:
            if not target.is_file() or target.read_text(encoding="utf-8") != text:
                outdated.append(path.as_posix())
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")
    if outdated:
        print(f"outdated: {', '.join(outdated)}", file=sys.stderr)
        return 1
    print(f"{len(pilot.cases())} examples in {len(pilot.base_cases)} groups")
    for name, changes in PARTITIONS.items():
        count = sum(base.norm_change.id in changes for base in pilot.base_cases)
        print(f"{name}: {count} groups from {', '.join(sorted(changes))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
