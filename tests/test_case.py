"""Tests of the case file."""

import json
from pathlib import Path
from typing import Any

import pytest

from lexreason import Case, FactKey, FactState
from lexreason.case import read_json

EXAMPLE = Path(__file__).resolve().parent.parent / "data/synthetic_examples/sale-017.json"
DELIVERED = "2022-01-05"


@pytest.fixture
def data() -> dict[str, Any]:
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def fact(data: dict[str, Any], key: str) -> dict[str, Any]:
    return next(item for item in data["facts"] if item["key"] == key)


def verify(data: dict[str, Any], key: str) -> None:
    data["review"] = "reviewed"
    fact(data, key)["state"] = "verified"


FINANCED = {"key": "financed", "value": True, "state": "reported", "source": "answer-10"}


def test_case_format_1_round_trip(data: dict[str, Any]) -> None:
    case = Case.from_json(data)
    assert data["schema"] == "legal-case@1"
    assert case.to_json() == data
    # The missing fact counts as unknown and is not written.
    assert case.fact(FactKey.FINANCED).state is FactState.UNKNOWN


@pytest.mark.parametrize("value", [True, False, None])
def test_case_format_2_round_trip(data: dict[str, Any], value: bool | None) -> None:
    state = "unknown" if value is None else "reported"
    data["schema"] = "legal-case@2"
    data["facts"].append({**FINANCED, "value": value, "state": state})
    case = Case.from_json(data)
    assert case.to_json() == data
    assert case.fact(FactKey.FINANCED).value is value


def test_the_format_and_the_facts_have_to_fit(data: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match="do not fit the format legal-case@2"):
        Case.from_json({**data, "schema": "legal-case@2"})
    with pytest.raises(ValueError, match="a disputed fact has no entry"):
        Case.from_json({**data, "disputed": ["financed"]})
    data["facts"].append(FINANCED)
    with pytest.raises(ValueError, match="do not fit the format legal-case@1"):
        Case.from_json(data)
    data["facts"][-1] = {**FINANCED, "value": "yes"}
    with pytest.raises(ValueError, match="financed: invalid value"):
        Case.from_json({**data, "schema": "legal-case@2"})


def test_dates_remain_distinct(data: dict[str, Any]) -> None:
    case = Case.from_json(data)
    assert str(case.fact(FactKey.CONTRACT_DATE).value) == "2021-12-29"
    assert str(case.fact(FactKey.DELIVERY_DATE).value) == DELIVERED

    fact(data, "contract_date").update(value=None, state="unknown")
    verify(data, "delivery_date")
    case = Case.from_json(data)
    assert case.fact(FactKey.CONTRACT_DATE).value is None
    assert case.verified_day(FactKey.CONTRACT_DATE) is None


def test_delivery_is_no_verified_transfer_of_risk(data: dict[str, Any]) -> None:
    verify(data, "delivery_date")
    case = Case.from_json(data)
    day = case.verified_day(FactKey.DELIVERY_DATE)
    assert day is not None
    assert day.to_json() == {"day": DELIVERED, "jurisdiction": "DE"}
    assert case.verified_day(FactKey.RISK_TRANSFER_DATE) is None


def test_delivery_record_does_not_verify_the_transfer_of_risk(data: dict[str, Any]) -> None:
    fact(data, "risk_transfer_date")["value"] = DELIVERED
    verify(data, "risk_transfer_date")
    assert Case.from_json(data).verified_day(FactKey.RISK_TRANSFER_DATE) is not None

    fact(data, "risk_transfer_date")["source"] = fact(data, "delivery_date")["source"]
    with pytest.raises(ValueError, match="does not verify the transfer of risk"):
        Case.from_json(data)


def test_reported_date_is_not_verified(data: dict[str, Any]) -> None:
    assert Case.from_json(data).verified_day(FactKey.CONTRACT_DATE) is None


def test_verified_day_needs_a_date(data: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match="is not a date"):
        Case.from_json(data).verified_day(FactKey.DEFECT)


def test_draft_contains_no_verified_fact(data: dict[str, Any]) -> None:
    fact(data, "contract_date")["state"] = "verified"
    with pytest.raises(ValueError, match="a draft contains no verified facts"):
        Case.from_json(data)


@pytest.mark.parametrize(
    ("key", "changes"),
    [
        ("contract_date", {"value": None}),
        ("contract_date", {"state": "unknown"}),
        ("contract_date", {"value": "20211229"}),
        ("contract_date", {"value": "2021-02-30"}),
        ("contract_date", {"value": True}),
        ("contract_date", {"state": "assumed"}),
        ("contract_date", {"source": ""}),
        ("contract_date", {"source": "document-9"}),
        ("contract_date", {"source": "answer-0"}),
        ("contract_date", {"note": "extra"}),
        ("contract_date", {"key": "delivery_date"}),
        ("contract_date", {"key": "purchase_date"}),
        ("new_goods", {"value": "yes"}),
        ("new_goods", {"value": 1}),
        ("buyer_status", {"value": "private"}),
        ("defect", {"value": " "}),
        ("defect", {"value": 3}),
    ],
)
def test_invalid_fact_is_rejected(data: dict[str, Any], key: str, changes: dict[str, Any]) -> None:
    fact(data, key).update(changes)
    with pytest.raises(ValueError):
        Case.from_json(data)


PARTY = {"id": "buyer-2", "role": "buyer", "description": "Privatperson"}
MESSAGE = {"id": "message-1", "sender": "buyer-1", "day": None, "text": "Hallo"}
DOCUMENT = {"id": "document-1", "kind": "photo", "description": "Foto", "supports": ["defect"]}


def test_messages_and_documents_can_be_sources(data: dict[str, Any]) -> None:
    data["communication"] = [MESSAGE]
    data["evidence"] = [DOCUMENT]
    fact(data, "defect")["source"] = "document-1"
    fact(data, "contract_date")["source"] = "message-1"
    assert Case.from_json(data).to_json() == data


@pytest.mark.parametrize(
    "changes",
    [
        {"schema": "legal-case@3"},
        {"case_id": "Sale 17"},
        {"family": ""},
        {"jurisdiction": "Germany"},
        {"goals": []},
        {"goals": ["repair", "repair"]},
        {"goals": ["win"]},
        {"goals": "repair"},
        {"parties": []},
        {"parties": [PARTY]},
        {"parties": [PARTY, {**PARTY, "role": "seller"}]},
        {"facts": []},
        {"communication": [MESSAGE, MESSAGE]},
        {"communication": [{**MESSAGE, "sender": "witness-1"}]},
        {"communication": [{**MESSAGE, "id": "answer-1"}]},
        {"communication": [{**MESSAGE, "day": "gestern"}]},
        {"communication": [MESSAGE], "evidence": [{**DOCUMENT, "id": "message-1"}]},
        {"evidence": [{**DOCUMENT, "supports": ["risk_transfer_date"]}]},
        {"missing_documents": ["order_confirmation", "order_confirmation"]},
        {"missing_documents": ["Order confirmation"]},
        {"disputed": ["defect", "defect"]},
        {"disputed": ["cause_of_damage"]},
        {"review": "final"},
        {"chance_of_success": 0.7},
    ],
)
def test_invalid_case_is_rejected(data: dict[str, Any], changes: dict[str, Any]) -> None:
    data.update(changes)
    with pytest.raises(ValueError):
        Case.from_json(data)


def test_every_fact_is_addressed(data: dict[str, Any]) -> None:
    data["facts"] = [item for item in data["facts"] if item["key"] != "risk_transfer_date"]
    with pytest.raises(ValueError, match="unknown ones included"):
        Case.from_json(data)


def test_missing_field_and_wrong_type_are_rejected(data: dict[str, Any]) -> None:
    del data["disputed"]
    with pytest.raises(ValueError, match="disputed"):
        Case.from_json(data)
    with pytest.raises(ValueError, match="not an object"):
        Case.from_json([])


def test_repeated_key_is_rejected() -> None:
    with pytest.raises(ValueError, match="twice"):
        read_json('{"value": "2021-12-31", "value": "2022-01-01"}')
