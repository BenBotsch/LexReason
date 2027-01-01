"""Write the catalogue that `lex-ret-005`, `lex-ret-006` and `lex-ret-007` share.

Run `python -m studies.lex_ret_005.catalogue` after a change of the data, the strategy or the
vectors. A run with an outdated catalogue is refused, because the bench compares all digests.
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

from lexreason.dense import RRF_DEPTH, RRF_K, ModelManifest
from lexreason.ladder import MAX_EDGES

# The module `lab` needs the finished catalogue, so it cannot be imported here.
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "data" / "synthetic_examples" / "ladder"
VECTORS = ROOT / "data" / "synthetic_examples" / "embeddings_ladder"
MANIFEST = ROOT / "data" / "manifests" / "models" / "bge-m3.json"
# The prefix of a family names its partition.
PARTITIONS = {"versions": "version-", "exceptions": "exception-", "unsolvable": "unsolvable-"}


def build() -> str:
    """Return the content of `catalogue.json`."""
    dataset = DatasetManifest(
        id=DatasetId("lexreason-ladder"),
        revision="1",
        sha256=digest_files(DATA),
        source_uri="https://github.com/BenBotsch/LexReason",
        license_ref="MIT",
        allowed_uses=frozenset({"evaluation"}),
        sensitivity=Sensitivity.PUBLIC,
        group_key="family",
        schema_rev=Reference("dated-question", 1),
    )
    cases = json.loads((DATA / "cases.json").read_text(encoding="utf-8"))["cases"]
    split = SplitManifest(
        id=SplitId("lex-ladder-v1"),
        dataset_digest=dataset.sha256,
        method=Reference("by-question-type", 1),
        seed=0,
        partitions=tuple(
            Partition(
                name,
                frozenset(
                    GroupId(item["family"]) for item in cases if item["family"].startswith(prefix)
                ),
            )
            for name, prefix in PARTITIONS.items()
        ),
    )
    model = ModelManifest.load(MANIFEST)
    fusion: dict[str, str | int] = {"depth": RRF_DEPTH, "k": RRF_K}
    retrievers: dict[str, dict[str, str | int]] = {
        "ladder-bm25": {},
        "ladder-dense": {},
        "ladder-rrf": fusion,
        "ladder-temporal": fusion,
        "ladder-exceptions": {**fusion, "max_edges": MAX_EDGES},
    }
    code = str(digest_files(HERE / "strategy.py"))
    components = [
        _component(name, "retriever", "studies.lex_ret_005.strategy:build", code, params)
        for name, params in retrievers.items()
    ]
    components.append(
        _component(
            "ladder-vectors",
            "index",
            "lexreason.dense:Vectors",
            str(digest_files(VECTORS)),
            {
                "model": model.repository,
                "revision": model.revision,
                "manifest": model.digest,
            },
        )
    )
    empty = ("protocols", "studies", "runs", "predictions", "evidence", "scores")
    bundle = {
        "schema_version": "1.0",
        "components": components,
        "datasets": {"lexreason-ladder@1": dataset.to_json()},
        "splits": {"lex-ladder-v1@1": split.to_json()},
        **{name: [] for name in (*empty, "artifacts", "reviews")},
    }
    return json.dumps(bundle, indent=2) + "\n"


def _component(
    name: str, kind: str, entrypoint: str, digest: str, params: dict[str, str | int]
) -> dict[str, object]:
    return {
        "id": name,
        "version": 1,
        "kind": kind,
        "entrypoint": entrypoint,
        "digest": digest,
        "params": params,
        "capabilities": ["offline"],
        "license_ref": "MIT",
    }


if __name__ == "__main__":
    (HERE / "catalogue.json").write_text(build(), encoding="utf-8", newline="\n")
