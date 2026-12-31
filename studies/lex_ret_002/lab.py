"""Lab of the evidence spans for the command `research`.

The bench grades all metrics except the precision, which is undefined without returned
text. `report.py` computes it from the stored predictions.
"""

import json
from collections.abc import Callable, Mapping
from functools import partial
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
from lexreason.spans import Span, SpanScore, locate, score
from studies.lex_ret_001.lab import NDCG, RECALL, ndcg_at_10, recall_at_5
from studies.lex_ret_002.strategy import KeywordBaseline, load_law

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "data" / "synthetic_examples" / "evidence_spans"
PROTOCOL = ROOT / "protocols" / "retrieval" / "v2"
CATALOGUE = HERE / "catalogue.json"

DATASET = Reference("lexreason-evidence-spans", 1)
RETRIEVER = Reference("keyword-bm25-spans", 1)
SPAN_PRECISION = Reference("span_precision", 1)
SPAN_RECALL = Reference("span_recall", 1)
SPAN_F1 = Reference("span_f1", 1)
# The identifier, the family and the kind of a question stay outside of the input.
INPUTS = ("question",)


def cases() -> list[Case]:
    """Read the questions without their labels."""
    return [
        Case.from_record(item, id_field="case_id", group_field="family", inputs=INPUTS)
        for item in _read(DATA / "cases.json")["cases"]
    ]


def labels() -> list[Label]:
    """Read the reference labels. Only the scorer calls this function.

    The intervals and the relevant units are derived from the quotes.

    Raises:
        ValueError: If a quote names another version or does not occur exactly once.
    """
    version, units = load_law(DATA / "law.json")
    texts = {unit.address: unit.text for unit in units}
    groups = {case.id: case.group for case in cases()}
    found = []
    for item in _read(DATA / "labels.json")["labels"]:
        spans = []
        for evidence in item["evidence"]:
            if evidence["version"] != version:
                raise ValueError(f"{item['case_id']}: unknown version {evidence['version']}")
            address = evidence["address"]
            spans.append(locate(version, address, texts[address], evidence["quote"]))
        value = {
            "kind": item["kind"],
            "relevant": sorted({span.address for span in spans}),
            "spans": [
                {"version": s.version, "address": s.address, "start": s.start, "end": s.end}
                for s in spans
            ],
        }
        case = CaseId(item["case_id"])
        found.append(Label(case, groups[case], value))
    return found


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


def span_score(answer: Any, label: Any, *, neighbours: bool = False) -> SpanScore:
    """Compare the context of an answer with the reference.

    Args:
        answer: Answer of the strategy, or None for an abstention or a failure.
        label: Label with the intervals of the reference.
        neighbours: Whether the neighbouring paragraphs count as returned.
    """
    parts = ("context", "neighbours") if neighbours else ("context",)
    returned = [] if answer is None else [span for part in parts for span in answer[part]]
    return score((Span(**item) for item in returned), (Span(**item) for item in label["spans"]))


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
    graders={
        RECALL: Grader(recall_at_5, missing=0),
        NDCG: Grader(ndcg_at_10, missing=0),
        SPAN_RECALL: Grader(lambda answer, label: span_score(answer, label).recall, missing=0),
        SPAN_F1: Grader(lambda answer, label: span_score(answer, label).f1, missing=0),
    },
    strategy=strategy,
)
