"""Tests of the temporal pilot, its variants and its split."""

import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest
from bb_contracts import (
    DatasetManifest,
    Digest,
    Exclusion,
    GroupId,
    Partition,
    SplitManifest,
)

from lexreason import FactKey, FactState
from lexreason.pilot import Pilot, Variant

ROOT = Path(__file__).resolve().parent.parent
SPLITS = ROOT / "protocols/temporal/v1/splits.json"
MANIFEST = ROOT / "data/manifests/lex-temporal-pilot.json"


@pytest.fixture(scope="module")
def pilot() -> Pilot:
    return Pilot.load(ROOT / "data")


@pytest.fixture(scope="module")
def split() -> SplitManifest:
    return SplitManifest.from_json(json.loads(SPLITS.read_text(encoding="utf-8")))


def test_60_examples_are_20_groups(pilot: Pilot, split: SplitManifest) -> None:
    cases = pilot.cases()
    assert len({case.case_id for case in cases}) == 60
    assert sorted(Counter(case.family for case in cases).values()) == [3] * 20
    assert sum(len(partition.groups) for partition in split.partitions) == 20
    assert not split.exclusions


def test_variants_differ_only_in_the_contract_date(pilot: Pilot) -> None:
    for base in pilot.base_cases:
        variants = base.variants()
        cut = base.norm_change.applies_from
        dates = {name: case.fact(FactKey.CONTRACT_DATE) for name, case in variants.items()}
        assert dates[Variant.BEFORE_CUT].value == cut - timedelta(days=1)
        assert dates[Variant.ON_CUT].value == cut
        assert dates[Variant.UNKNOWN_DATE].state is FactState.UNKNOWN
        for case in variants.values():
            facts = tuple(
                base.case.fact(fact.key) if fact.key is FactKey.CONTRACT_DATE else fact
                for fact in case.facts
            )
            assert replace(case, case_id=base.case.case_id, facts=facts) == base.case


def test_dates_remain_distinct(pilot: Pilot) -> None:
    for base in pilot.base_cases:
        for case in base.variants().values():
            assert case.fact(FactKey.DELIVERY_DATE) == base.case.fact(FactKey.DELIVERY_DATE)
            assert case.verified_day(FactKey.RISK_TRANSFER_DATE) is None
    # Known and unknown deliveries both occur, so neither can be read off the other fact.
    assert {base.case.fact(FactKey.DELIVERY_DATE).state for base in pilot.base_cases} == {
        FactState.REPORTED,
        FactState.UNKNOWN,
    }


def test_texts_do_not_reveal_the_contract_date(pilot: Pilot) -> None:
    hint = re.compile(r"\d|silvester|neujahr|jahreswechsel|januar|juni|dezember", re.IGNORECASE)
    for base in pilot.base_cases:
        case = base.case
        texts = [party.description for party in case.parties]
        texts += [message.text for message in case.communication]
        texts += [item.description for item in case.evidence]
        texts += [fact.value for fact in case.facts if isinstance(fact.value, str)]
        assert not [text for text in texts if hint.search(text)]
        assert not [item for item in case.evidence if FactKey.CONTRACT_DATE in item.supports]


def test_consumer_rights_cases_are_consumer_contracts(pilot: Pilot) -> None:
    # Art. 229 § 32 EGBGB covers consumer contracts only.
    cases = [b.case for b in pilot.base_cases if b.norm_change.id == "consumer-rights-2014"]
    assert len(cases) == 5
    for case in cases:
        assert case.fact(FactKey.BUYER_STATUS).value == "consumer"
        assert case.fact(FactKey.SELLER_STATUS).value == "business"


def test_family_split(pilot: Pilot, split: SplitManifest) -> None:
    pilot.check_split(split)
    places = {group: part.name for part in split.partitions for group in part.groups}
    assert set(places.values()) == {"development", "test"}
    changes = {(base.norm_change.id, places[base.case.family]) for base in pilot.base_cases}
    assert len(changes) == len({change for change, _ in changes}) == 4


def test_norm_change_in_two_partitions_is_rejected(pilot: Pilot, split: SplitManifest) -> None:
    first, second = split.partitions
    moved = min(first.groups, key=str)
    parts = (
        Partition(first.name, first.groups - {moved}),
        Partition(second.name, second.groups | {moved}),
    )
    with pytest.raises(ValueError, match="is spread over"):
        pilot.check_split(replace(split, partitions=parts))


def test_split_covers_exactly_the_base_cases(pilot: Pilot, split: SplitManifest) -> None:
    first, second = split.partitions
    left_out = min(first.groups, key=str)
    smaller = Partition(first.name, first.groups - {left_out})
    with pytest.raises(ValueError, match="missing or unknown groups"):
        pilot.check_split(replace(split, partitions=(smaller, second)))
    larger = Partition(first.name, first.groups | {GroupId("invented")})
    with pytest.raises(ValueError, match="missing or unknown groups"):
        pilot.check_split(replace(split, partitions=(larger, second)))
    excluded = (Exclusion(left_out, "The case is disputed."),)
    pilot.check_split(replace(split, partitions=(smaller, second), exclusions=excluded))


def test_split_of_other_data_is_rejected(pilot: Pilot, split: SplitManifest) -> None:
    with pytest.raises(ValueError, match="different revision"):
        pilot.check_split(replace(split, dataset_digest=Digest("0" * 64)))


def test_manifest_describes_the_cases(pilot: Pilot) -> None:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert DatasetManifest.from_json(data) == pilot.manifest()


def test_committed_files_are_current() -> None:
    result = subprocess.run(
        [sys.executable, "scripts/build_pilot.py", "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "60 examples in 20 groups" in result.stdout


@pytest.fixture
def copy(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "data", tmp_path / "data")
    return tmp_path / "data"


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_changed_text_changes_the_digest(pilot: Pilot, copy: Path) -> None:
    edit(copy / "synthetic_examples/temporal/temporal-01.json", "Studium", "Hobby")
    assert Pilot.load(copy).digest != pilot.digest


def test_changed_key_date_changes_the_digest(pilot: Pilot, copy: Path) -> None:
    edit(copy / "norm_changes.json", "2002-01-01", "2001-12-30")
    assert Pilot.load(copy).digest != pilot.digest


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ('"sale-of-goods-2022"', '"invented-2023"', "unknown norm change"),
        ('"family": "temporal-01"', '"family": "temporal-02"', "differs from the file name"),
        ("2022-01-05", "2021-12-31", "before the key date"),
        ("2022-03-15", "2021-12-31", "before the key date"),
        (
            '"key": "contract_date",\n        "value": null,\n        "state": "unknown"',
            '"key": "contract_date",\n        "value": "2022-01-01",\n        "state": "reported"',
            "has no contract date",
        ),
    ],
)
def test_invalid_base_case_is_rejected(copy: Path, old: str, new: str, message: str) -> None:
    edit(copy / "synthetic_examples/temporal/temporal-01.json", old, new)
    with pytest.raises(ValueError, match=rf"temporal-01.*{message}"):
        Pilot.load(copy)


def test_repeated_entries_are_rejected(pilot: Pilot, copy: Path) -> None:
    with pytest.raises(ValueError, match="family appears twice"):
        Pilot((pilot.base_cases[0], pilot.base_cases[0]))
    edit(copy / "norm_changes.json", "consumer-rights-2014", "sale-of-goods-2022")
    with pytest.raises(ValueError, match="norm change appears twice"):
        Pilot.load(copy)
