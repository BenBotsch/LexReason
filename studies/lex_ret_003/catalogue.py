"""Write the components that `lex-ret-003` and `lex-ret-004` add to the keyword baseline.

Run `python -m studies.lex_ret_003.catalogue` after a change of the strategy or of the
vectors. A run with an outdated catalogue is refused, because the bench compares all digests.
"""

import json
from pathlib import Path

from bb_bench import digest_files

from lexreason.dense import RRF_DEPTH, RRF_K, ModelManifest

# The module `lab` needs the finished catalogue, so it cannot be imported here.
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
VECTORS = ROOT / "data" / "synthetic_examples" / "embeddings"
MANIFEST = ROOT / "data" / "manifests" / "models" / "bge-m3.json"


def build() -> str:
    """Return the content of `catalogue.json`."""
    model = ModelManifest.load(MANIFEST)
    code = str(digest_files(HERE / "strategy.py"))
    pinned: dict[str, str | int] = {
        "model": model.repository,
        "revision": model.revision,
        "manifest": model.digest,
    }
    components = [
        _component("dense-bge-m3", "retriever", "studies.lex_ret_003.strategy:build", code, {}),
        _component(
            "rrf-bm25-bge-m3",
            "retriever",
            "studies.lex_ret_003.strategy:build",
            code,
            {"depth": RRF_DEPTH, "k": RRF_K},
        ),
        _component(
            "bge-m3-vectors",
            "index",
            "lexreason.dense:Vectors",
            str(digest_files(VECTORS)),
            pinned,
        ),
    ]
    empty = ("protocols", "studies", "runs", "predictions", "evidence", "scores")
    bundle = {
        "schema_version": "1.0",
        "components": components,
        "datasets": {},
        "splits": {},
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
