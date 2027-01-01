"""Lab of the retrieval ladder on questions about the applicable version.

The labs of `lex-ret-006` and `lex-ret-007` differ from it in the partition and the graders.
"""

import json
from collections.abc import Callable, Iterable, Mapping
from functools import partial
from math import log2
from pathlib import Path
from typing import Any

from bb_bench import Case, Grader, Lab, Label, Strategy
from bb_contracts import CaseId, Catalogue, ComponentSpec, Protocol, Reference, import_bundle

from lexreason.retrieval import Budget
from studies.lex_ret_005.strategy import Files, build

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "data" / "synthetic_examples" / "ladder"
VECTORS = ROOT / "data" / "synthetic_examples" / "embeddings_ladder"
MANIFEST = ROOT / "data" / "manifests" / "models" / "bge-m3.json"
PROTOCOL = ROOT / "protocols" / "retrieval" / "v3"
CATALOGUE = HERE / "catalogue.json"
FILES = Files(DATA, VECTORS, MANIFEST)

DATASET = Reference("lexreason-ladder", 1)
INDEX = Reference("ladder-vectors", 1)
RETRIEVERS = {
    Reference("ladder-bm25", 1): "bm25",
    Reference("ladder-dense", 1): "dense",
    Reference("ladder-rrf", 1): "fused",
    Reference("ladder-temporal", 1): "temporal",
    Reference("ladder-exceptions", 1): "exceptions",
}
ACCURACY = Reference("applicable_version_accuracy", 2)
EXCEPTION_RECALL = Reference("exception_recall", 1)
ABSTENTION = Reference("correct_abstention_rate", 1)
RECALL = Reference("recall_at_5", 1)
NDCG = Reference("ndcg_at_10", 1)
RECALL_RANKS = 5
NDCG_RANKS = 10
# The identifier and the family of a question stay outside of the input.
INPUTS = ("question", "jurisdiction", "date_key", "facts", "disputed")

type Place = tuple[str, str]


def cases() -> list[Case]:
    """Read the questions without their labels."""
    return [
        Case.from_record(item, id_field="case_id", group_field="family", inputs=INPUTS)
        for item in _read(DATA / "cases.json")["cases"]
    ]


def labels() -> list[Label]:
    """Read the reference labels. Only the scorer and the report call this function."""
    groups = {case.id: case.group for case in cases()}
    return [
        Label(CaseId(item["case_id"]), groups[CaseId(item["case_id"])], item)
        for item in _read(DATA / "labels.json")["labels"]
    ]


def budget() -> Budget:
    """Read the limits from the protocol, which every variant shares."""
    limits = _read(PROTOCOL / "protocol.yaml")["budget"]
    return Budget(
        *(limits[name]["value"] for name in ("ranking_units", "context_units", "context_tokens"))
    )


def strategy(
    components: Mapping[str, ComponentSpec], settings: Mapping[str, object]
) -> Callable[[], Strategy]:
    """Return the factory of the variant behind the role `retriever`.

    Raises:
        ValueError: If the retriever or its index is unknown.
    """
    variant = RETRIEVERS.get(components["retriever"].ref)
    if variant is None:
        raise ValueError(f"unknown retriever {components['retriever'].ref}")
    if variant != "bm25" and components["index"].ref != INDEX:
        raise ValueError(f"unknown index {components['index'].ref}")
    return partial(build, variant, FILES, budget())


def version_accuracy(answer: Any, label: Any) -> float:
    """Return 1 if every directly relevant unit leads in its applicable version.

    The unit has to be among the first 5 ranks, and no other version of its section may have
    a higher rank.
    """
    ranking = _places(answer["ranking"])
    for version, address in _places(_needed(label, "direct")):
        if (version, address) not in ranking[:RECALL_RANKS]:
            return 0.0
        section = version.rpartition("-v")[0]
        better = ranking[: ranking.index((version, address))]
        if any(other != version and other.rpartition("-v")[0] == section for other, _ in better):
            return 0.0
    return 1.0


def exception_recall(answer: Any, label: Any) -> float:
    """Return the share of the required exceptions among the units of the context."""
    needed = set(_places(_needed(label, "exceptions")))
    return len(needed.intersection(_places(answer["context"]))) / len(needed)


def recall_at_5(answer: Any, label: Any) -> float:
    """Return the share of the relevant units among the first 5 ranks."""
    relevant = _relevant(label)
    return len(relevant.intersection(_places(answer["ranking"][:RECALL_RANKS]))) / len(relevant)


def ndcg_at_10(answer: Any, label: Any) -> float:
    """Return the discounted gain of the first 10 ranks divided by the best possible one."""
    relevant = _relevant(label)
    ranks = enumerate(_places(answer["ranking"][:NDCG_RANKS]), start=1)
    gain = sum(1 / log2(rank + 1) for rank, place in ranks if place in relevant)
    best = sum(1 / log2(rank + 1) for rank in range(1, min(len(relevant), NDCG_RANKS) + 1))
    return gain / best


def _relevant(label: Any) -> set[Place]:
    return set(_places([*_needed(label, "direct"), *label["exceptions"]]))


def _needed(label: Any, name: str) -> Any:
    if not label[name]:
        raise ValueError(f"the label has no unit under {name}")
    return label[name]


def _places(items: Iterable[Any]) -> list[Place]:
    return [(item["version"], item["address"]) for item in items]


def _read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _catalogue() -> Catalogue:
    bundle = import_bundle(CATALOGUE.read_bytes())
    return Catalogue(
        protocols=[Protocol.from_json(_read(PROTOCOL / "protocol.yaml"))],
        components=bundle.components,
        datasets=dict(bundle.datasets),
        splits=dict(bundle.splits),
    )


def lab(partition: str, graders: Mapping[Reference, Grader]) -> Lab:
    """Return the lab of one partition. Recall@5 and nDCG@10 are added to the graders."""
    return Lab(
        catalogue=_catalogue(),
        files={
            DATASET: DATA,
            INDEX: VECTORS,
            **dict.fromkeys(RETRIEVERS, HERE / "strategy.py"),
        },
        environment=Reference("lexreason-workspace", 1),
        lockfile=ROOT / "uv.lock",
        partition=partition,
        cases=cases,
        labels=labels,
        graders={
            **graders,
            RECALL: Grader(recall_at_5, missing=0),
            NDCG: Grader(ndcg_at_10, missing=0),
        },
        strategy=strategy,
    )


LAB = lab("versions", {ACCURACY: Grader(version_accuracy, missing=0)})
