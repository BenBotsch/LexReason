"""Write the catalogue of the study after a change of the data or of a variant.

Run `python -m studies.lex_time_001.catalogue`. A run with an outdated catalogue is refused,
because the bench compares the digests of all files.
"""

import json
from pathlib import Path

from bb_bench import digest_files
from bb_contracts import (
    DatasetId,
    DatasetManifest,
    GroupId,
    Partition,
    Reference,
    Sensitivity,
    SplitId,
    SplitManifest,
)

# The module `lab` needs the finished catalogue, so it cannot be imported here.
HERE = Path(__file__).resolve().parent
DATA = HERE.parent.parent / "data" / "synthetic_examples" / "temporal_suite"
VARIANTS = {"keyword-newest": "KeywordNewest", "keyword-temporal": "KeywordTemporal"}


def build() -> str:
    """Return the content of `catalogue.json`."""
    dataset = DatasetManifest(
        id=DatasetId("lexreason-fixtures"),
        revision="1",
        sha256=digest_files(DATA),
        source_uri="https://github.com/BenBotsch/LexReason",
        license_ref="MIT",
        allowed_uses=frozenset({"evaluation"}),
        sensitivity=Sensitivity.PUBLIC,
        group_key="family",
        schema_rev=Reference("temporal-question", 1),
    )
    groups: dict[str, set[GroupId]] = {"solvable": set(), "unsolvable": set()}
    cases = json.loads((DATA / "cases.json").read_text(encoding="utf-8"))["cases"]
    labels = json.loads((DATA / "labels.json").read_text(encoding="utf-8"))["labels"]
    families = {item["case_id"]: GroupId(item["family"]) for item in cases}
    for label in labels:
        kind = "unsolvable" if label["version_id"] is None else "solvable"
        groups[kind].add(families[label["case_id"]])
    split = SplitManifest(
        id=SplitId("lex-fixtures-v1"),
        dataset_digest=dataset.sha256,
        method=Reference("by-solvability", 1),
        seed=0,
        partitions=tuple(Partition(name, frozenset(items)) for name, items in groups.items()),
    )
    components = [
        {
            "id": name,
            "version": 1,
            "kind": "retriever",
            "entrypoint": f"studies.lex_time_001.strategy:{attribute}",
            "digest": str(digest_files(HERE / "strategy.py")),
            "params": {},
            "capabilities": ["offline"],
            "license_ref": "MIT",
        }
        for name, attribute in VARIANTS.items()
    ]
    empty = ("protocols", "studies", "runs", "predictions", "evidence", "scores")
    bundle = {
        "schema_version": "1.0",
        "components": components,
        "datasets": {"lexreason-fixtures@1": dataset.to_json()},
        "splits": {"lex-fixtures-v1@1": split.to_json()},
        **{name: [] for name in (*empty, "artifacts", "reviews")},
    }
    return json.dumps(bundle, indent=2) + "\n"


if __name__ == "__main__":
    (HERE / "catalogue.json").write_text(build(), encoding="utf-8", newline="\n")
