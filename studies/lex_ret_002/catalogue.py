"""Write the catalogue of the study after a change of the data or of the strategy.

Run `python -m studies.lex_ret_002.catalogue`. A run with an outdated catalogue is refused,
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
DATA = HERE.parent.parent / "data" / "synthetic_examples" / "evidence_spans"


def build() -> str:
    """Return the content of `catalogue.json`."""
    dataset = DatasetManifest(
        id=DatasetId("lexreason-evidence-spans"),
        revision="1",
        sha256=digest_files(DATA),
        source_uri="https://github.com/BenBotsch/LexReason",
        license_ref="MIT",
        allowed_uses=frozenset({"evaluation"}),
        sensitivity=Sensitivity.PUBLIC,
        group_key="family",
        schema_rev=Reference("retrieval-question", 1),
    )
    cases = json.loads((DATA / "cases.json").read_text(encoding="utf-8"))["cases"]
    groups = frozenset(GroupId(item["family"]) for item in cases)
    split = SplitManifest(
        id=SplitId("lex-evidence-spans-v1"),
        dataset_digest=dataset.sha256,
        method=Reference("all-cases", 1),
        seed=0,
        partitions=(Partition("mechanics", groups),),
    )
    component = {
        "id": "keyword-bm25-spans",
        "version": 1,
        "kind": "retriever",
        "entrypoint": "studies.lex_ret_002.strategy:KeywordBaseline",
        "digest": str(digest_files(HERE / "strategy.py")),
        "params": {},
        "capabilities": ["offline"],
        "license_ref": "MIT",
    }
    empty = ("protocols", "studies", "runs", "predictions", "evidence", "scores")
    bundle = {
        "schema_version": "1.0",
        "components": [component],
        "datasets": {"lexreason-evidence-spans@1": dataset.to_json()},
        "splits": {"lex-evidence-spans-v1@1": split.to_json()},
        **{name: [] for name in (*empty, "artifacts", "reviews")},
    }
    return json.dumps(bundle, indent=2) + "\n"


if __name__ == "__main__":
    (HERE / "catalogue.json").write_text(build(), encoding="utf-8", newline="\n")
