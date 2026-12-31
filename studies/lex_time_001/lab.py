"""Labs of the mini suite for the command `research`.

`LAB` evaluates the cases with exactly one applicable version and `ABSTENTION_LAB` those
without one. The metrics of the protocol count one of the two kinds each, while the bench
takes the mean over a whole partition. ADR-010 explains the consequences.
"""

import json
from collections.abc import Callable, Mapping
from dataclasses import replace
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

from studies.lex_time_001 import strategy as methods

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "data" / "synthetic_examples" / "temporal_suite"
PROTOCOL = ROOT / "protocols" / "temporal" / "v1"
CATALOGUE = HERE / "catalogue.json"

DATASET = Reference("lexreason-fixtures", 1)
ACCURACY = Reference("applicable_version_accuracy", 1)
METHODS: Mapping[Reference, Callable[[Path], Strategy]] = {
    Reference("keyword-newest", 1): methods.KeywordNewest,
    Reference("keyword-temporal", 1): methods.KeywordTemporal,
}
# The identifier and the family stay outside of the input, as ADR-004 demands.
INPUTS = ("question", "jurisdiction", "date_key", "facts", "disputed")


def cases() -> list[Case]:
    """Read the questions without their labels."""
    return [
        Case.from_record(item, id_field="case_id", group_field="family", inputs=INPUTS)
        for item in _read("cases.json")["cases"]
    ]


def labels() -> list[Label]:
    """Read the reference labels. Only the scorer calls this function."""
    groups = {case.id: case.group for case in cases()}
    return [
        Label(CaseId(item["case_id"]), groups[CaseId(item["case_id"])], item)
        for item in _read("labels.json")["labels"]
    ]


def strategy(
    components: Mapping[str, ComponentSpec], settings: Mapping[str, object]
) -> Callable[[], Strategy]:
    """Return the factory of the variant behind the role `retriever`."""
    return partial(METHODS[components["retriever"].ref], DATA / "law.json")


def names_version(answer: object, label: Any) -> float:
    """Return 1 if the answer is the applicable version.

    Raises:
        ValueError: If no version applies, because the metric does not count such a case.
    """
    if label["version_id"] is None:
        raise ValueError("the case has no applicable version")
    return float(answer == label["version_id"])


def _read(name: str) -> Any:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def _catalogue() -> Catalogue:
    bundle = import_bundle(CATALOGUE.read_bytes())
    protocol = json.loads((PROTOCOL / "protocol.yaml").read_text(encoding="utf-8"))
    return Catalogue(
        protocols=[Protocol.from_json(protocol)],
        components=bundle.components,
        datasets=dict(bundle.datasets),
        splits=dict(bundle.splits),
    )


LAB = Lab(
    catalogue=_catalogue(),
    files={DATASET: DATA, **dict.fromkeys(METHODS, HERE / "strategy.py")},
    environment=Reference("lexreason-workspace", 1),
    lockfile=ROOT / "uv.lock",
    partition="solvable",
    cases=cases,
    labels=labels,
    graders={ACCURACY: Grader(names_version, missing=0)},
    strategy=strategy,
)
# A grader sees no reason of an abstention and cannot tell it from a failure, so
# `report.py` counts the correct abstentions from the predictions.
ABSTENTION_LAB = replace(LAB, partition="unsolvable", graders={})
