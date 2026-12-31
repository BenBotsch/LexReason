"""Constructed pilot for the temporal selection of norm versions.

Each base case is stored once, without a known contract date. Its three variants differ
only in that date, which is derived from the key date of the norm change.
"""

from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date, timedelta
from enum import StrEnum
from pathlib import Path
from typing import Self

from bb_contracts import (
    CaseId,
    DatasetId,
    DatasetManifest,
    Digest,
    Reference,
    Sensitivity,
    SplitManifest,
    digest_of,
)

from lexreason.case import SCHEMA_1, Case, FactKey, FactState, _day, _fields, _list, read_json


class Variant(StrEnum):
    """Position of the contract date relative to the key date."""

    BEFORE_CUT = "before_cut"
    ON_CUT = "on_cut"
    UNKNOWN_DATE = "unknown_date"


@dataclass(frozen=True, slots=True)
class NormChange:
    """Change of the law with a transitional provision.

    Attributes:
        id: Family of norm changes that a base case belongs to.
        provision: Location of the transitional provision.
        applies_from: First day whose contracts fall under the new version.
        source_uri: Page on which the provision was read.
        retrieved_on: Day on which it was read.
    """

    id: str
    provision: str
    applies_from: date
    source_uri: str
    retrieved_on: date

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        id_, provision, applies_from, source_uri, retrieved_on = _fields(
            data, "id", "provision", "applies_from", "source_uri", "retrieved_on"
        )
        return cls(id_, provision, _day(applies_from), source_uri, _day(retrieved_on))

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {
            "id": self.id,
            "provision": self.provision,
            "applies_from": self.applies_from.isoformat(),
            "source_uri": self.source_uri,
            "retrieved_on": self.retrieved_on.isoformat(),
        }


@dataclass(frozen=True, slots=True)
class BaseCase:
    """Dispute with an unknown contract date and the norm change that it was built for."""

    norm_change: NormChange
    case: Case

    def __post_init__(self) -> None:
        if self.case.fact(FactKey.CONTRACT_DATE).state is not FactState.UNKNOWN:
            raise ValueError(f"{self.case.family}: a base case has no contract date")
        days = [fact.value for fact in self.case.facts if isinstance(fact.value, date)]
        days += [message.day for message in self.case.communication if message.day is not None]
        # An earlier date would contradict one variant and give the unknown date away.
        if any(day < self.norm_change.applies_from for day in days):
            raise ValueError(f"{self.case.family}: a date lies before the key date")

    def variants(self) -> dict[Variant, Case]:
        """Return the three cases of this group."""
        cut = self.norm_change.applies_from
        days = {
            Variant.BEFORE_CUT: cut - timedelta(days=1),
            Variant.ON_CUT: cut,
            Variant.UNKNOWN_DATE: None,
        }
        return {
            variant: self._with_contract_date(number, day)
            for number, (variant, day) in enumerate(days.items(), start=1)
        }

    def _with_contract_date(self, number: int, day: date | None) -> Case:
        state = FactState.UNKNOWN if day is None else FactState.REPORTED
        return replace(
            self.case,
            case_id=CaseId(f"{self.case.family}-{number}"),
            facts=tuple(
                replace(fact, value=day, state=state) if fact.key is FactKey.CONTRACT_DATE else fact
                for fact in self.case.facts
            ),
        )


@dataclass(frozen=True, slots=True)
class Pilot:
    """All base cases of the pilot, sorted by family."""

    base_cases: tuple[BaseCase, ...]

    def __post_init__(self) -> None:
        families = [base.case.family for base in self.base_cases]
        if len(set(families)) != len(families):
            raise ValueError("a family appears twice")

    @classmethod
    def load(cls, data: Path) -> Self:
        """Read the norm changes and base cases below the folder `data`.

        Raises:
            ValueError: If a file is malformed or names an unknown norm change.
        """
        text = (data / "norm_changes.json").read_text(encoding="utf-8")
        listed = [NormChange.from_json(item) for item in _list(read_json(text), "norm changes")]
        changes = {change.id: change for change in listed}
        if len(changes) != len(listed):
            raise ValueError("a norm change appears twice")
        base_cases = []
        for path in sorted((data / "synthetic_examples" / "temporal").glob("*.json")):
            try:
                norm_change, case = _fields(
                    read_json(path.read_text(encoding="utf-8")), "norm_change", "case"
                )
                if norm_change not in changes:
                    raise ValueError(f"unknown norm change {norm_change!r}")
                base = BaseCase(changes[norm_change], Case.from_json(case))
                if str(base.case.family) != path.stem:
                    raise ValueError("the family differs from the file name")
            except ValueError as error:
                raise ValueError(f"{path.name}: {error}") from error
            base_cases.append(base)
        return cls(tuple(base_cases))

    def cases(self) -> list[Case]:
        """Return all variants of all base cases."""
        return [case for base in self.base_cases for case in base.variants().values()]

    @property
    def digest(self) -> Digest:
        """Fingerprint of all variants and of the norm changes that they were built for."""
        return digest_of(
            [
                {
                    "norm_change": base.norm_change.to_json(),
                    "variants": {
                        variant.value: case.to_json() for variant, case in base.variants().items()
                    },
                }
                for base in self.base_cases
            ]
        )

    def manifest(self) -> DatasetManifest:
        """Describe the pilot as a dataset."""
        return DatasetManifest(
            id=DatasetId("lex-temporal-pilot"),
            revision="1",
            sha256=self.digest,
            source_uri="https://github.com/BenBotsch/LexReason",
            license_ref="MIT",
            allowed_uses=frozenset({"development", "evaluation"}),
            sensitivity=Sensitivity.PUBLIC,
            group_key="family",
            schema_rev=Reference.parse(SCHEMA_1),
        )

    def check_split(self, split: SplitManifest) -> None:
        """Check that a split keeps every family of norm changes together.

        `SplitManifest` already guarantees that no base case is in two partitions.

        Raises:
            ValueError: If the split belongs to other data, misses or invents a base case
                or spreads one norm change over several partitions.
        """
        if split.dataset_digest != self.digest:
            raise ValueError("the split belongs to a different revision of the data")
        places = {group: part.name for part in split.partitions for group in part.groups}
        places |= {item.group: "excluded" for item in split.exclusions}
        families = {base.case.family for base in self.base_cases}
        if places.keys() != families:
            names = sorted(str(group) for group in places.keys() ^ families)
            raise ValueError(f"missing or unknown groups: {names}")
        used: defaultdict[str, set[str]] = defaultdict(set)
        for part in split.partitions:
            for base in self.base_cases:
                if base.case.family in part.groups:
                    used[base.norm_change.id].add(part.name)
        for norm_change, names_used in used.items():
            if len(names_used) > 1:
                raise ValueError(f"{norm_change} is spread over {sorted(names_used)}")
