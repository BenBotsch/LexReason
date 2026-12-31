"""Lab of the dense search and the rank fusion for the command `research`."""

from collections.abc import Callable, Mapping
from dataclasses import replace
from functools import partial
from pathlib import Path

from bb_bench import Lab, Strategy
from bb_contracts import Catalogue, ComponentSpec, Reference, import_bundle

from studies.lex_ret_001 import lab as first
from studies.lex_ret_003.strategy import Task, build

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CATALOGUE = HERE / "catalogue.json"
VECTORS = ROOT / "data" / "synthetic_examples" / "embeddings"
MANIFEST = ROOT / "data" / "manifests" / "models" / "bge-m3.json"

DENSE = Reference("dense-bge-m3", 1)
FUSED = Reference("rrf-bm25-bge-m3", 1)
INDEX = Reference("bge-m3-vectors", 1)


def extend(base: Lab, task: Task) -> Lab:
    """Add both variants to the lab of a keyword baseline.

    The protocol, the data, the labels, the graders and the baseline itself stay the same.

    Args:
        base: Lab of the keyword baseline.
        task: Law, budget and form of the answer of that baseline.
    """
    catalogue = base.catalogue
    return replace(
        base,
        catalogue=Catalogue(
            protocols=catalogue.protocols.values(),
            components=[
                *catalogue.components.values(),
                *import_bundle(CATALOGUE.read_bytes()).components,
            ],
            datasets=catalogue.datasets,
            splits=catalogue.splits,
        ),
        files={
            **base.files,
            DENSE: HERE / "strategy.py",
            FUSED: HERE / "strategy.py",
            INDEX: VECTORS,
        },
        strategy=partial(_strategy, base, task),
    )


def _strategy(
    base: Lab,
    task: Task,
    components: Mapping[str, ComponentSpec],
    settings: Mapping[str, bool | int | float | str],
) -> Callable[[], Strategy]:
    retriever = components["retriever"].ref
    if retriever not in {DENSE, FUSED}:
        return base.strategy(components, settings)
    if components["index"].ref != INDEX:
        raise ValueError(f"unknown index {components['index'].ref}")
    return partial(build, task, VECTORS, MANIFEST, fused=retriever == FUSED)


LAB = extend(first.LAB, Task(first.DATA / "law.json", first.budget(), spans=False))
