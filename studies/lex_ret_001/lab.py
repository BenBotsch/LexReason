"""Lab of the keyword baseline for the command `research`."""

import json
from collections.abc import Callable, Mapping
from functools import partial
from math import log2
from pathlib import Path
from typing import Any

from bb_bench import Case, Grader, Lab, Label, Strategy
from bb_contracts import (
    CaseId,
    Catalogue,
    ComponentSpec,
    Protocol,
    Reference,
    import_bundle,
)

from lexreason.retrieval import Budget
from studies.lex_ret_001.strategy import KeywordBaseline

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "data" / "synthetic_examples" / "retrieval"
PROTOCOL = ROOT / "protocols" / "retrieval" / "v1"
CATALOGUE = HERE / "catalogue.json"

DATASET = Reference("lexreason-retrieval", 1)
RETRIEVER = Reference("keyword-bm25", 1)
RECALL = Reference("recall_at_5", 1)
NDCG = Reference("ndcg_at_10", 1)
RECALL_RANKS = 5
NDCG_RANKS = 10
# The identifier, the family and the kind of a question stay outside of the input.
INPUTS = ("question",)


def cases() -> list[Case]:
    """Read the questions without their labels."""
    return [
        Case.from_record(item, id_field="case_id", group_field="family", inputs=INPUTS)
        for item in _read(DATA / "cases.json")["cases"]
    ]


def labels() -> list[Label]:
    """Read the reference labels. Only the scorer calls this function."""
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
    """Return the factory of the variant behind the role `retriever`."""
    if components["retriever"].ref != RETRIEVER:
        raise ValueError(f"unknown retriever {components['retriever'].ref}")
    return partial(KeywordBaseline, DATA / "law.json", budget())


def recall_at_5(answer: Any, label: Any) -> float:
    """Return the share of the relevant units among the first 5 ranks."""
    relevant = _relevant(label)
    return len(relevant.intersection(answer["ranking"][:RECALL_RANKS])) / len(relevant)


def ndcg_at_10(answer: Any, label: Any) -> float:
    """Return the discounted gain of the first 10 ranks divided by the best possible one."""
    relevant = _relevant(label)
    ranks = enumerate(answer["ranking"][:NDCG_RANKS], start=1)
    gain = sum(1 / log2(rank + 1) for rank, address in ranks if address in relevant)
    best = sum(1 / log2(rank + 1) for rank in range(1, min(len(relevant), NDCG_RANKS) + 1))
    return gain / best


def _relevant(label: Any) -> set[str]:
    if not label["relevant"]:
        raise ValueError("the question has no relevant unit")
    return set(label["relevant"])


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


LAB = Lab(
    catalogue=_catalogue(),
    files={DATASET: DATA, RETRIEVER: HERE / "strategy.py"},
    environment=Reference("lexreason-workspace", 1),
    lockfile=ROOT / "uv.lock",
    partition="mechanics",
    cases=cases,
    labels=labels,
    graders={RECALL: Grader(recall_at_5, missing=0), NDCG: Grader(ndcg_at_10, missing=0)},
    strategy=strategy,
)
