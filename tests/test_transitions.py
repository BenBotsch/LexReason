"""Tests of transitional rules and of the first gold case.

Apart from the committed rules, all rules and versions are fictional.
"""

import json
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from bb_contracts import Digest, EvidenceId, Timestamp

from lexreason import Case, Fact, FactKey, FactState, ReviewState
from lexreason.gii import CONNECTORS
from lexreason.pilot import Pilot, Variant
from lexreason.snapshots import Ledger
from lexreason.transitions import SectionRange, TransitionalRule, load_rules
from lexreason.versions import Reason, Selection, Version, select_version

ROOT = Path(__file__).resolve().parent.parent
CONTRACT = FactKey.CONTRACT_DATE
DELIVERY = FactKey.DELIVERY_DATE
FINANCED = FactKey.FINANCED
PROVISION = "bgb/par-477"
NOW = Timestamp(datetime(2027, 1, 1, tzinfo=UTC))
LEDGERS = tuple(
    Ledger.load(ROOT / f"data/manifests/sources/{name}.json", connector.source)
    for name, connector in CONNECTORS.items()
)
SNAPSHOTS = {
    ledger.source.id: snapshot.id
    for ledger in LEDGERS
    if (snapshot := ledger.active_at(NOW)) is not None
}
RECORDS = load_rules(ROOT / "data/transitional_rules.json")
(RULE,) = (item for item in RECORDS if item.id == "sale-of-goods-2022" and item.known_to is None)
REPAIR_DRAFT, REPAIR = (item for item in RECORDS if item.id == "right-to-repair-2026")
DRAFT = replace(RULE, review=ReviewState.DRAFT)
CURRENT = Version(
    id="fictional-current",
    provision=PROVISION,
    jurisdiction="DE",
    valid_from=date(2022, 1, 1),
    valid_to=None,
    known_from=RULE.known_from,
    known_to=None,
    snapshot=SNAPSHOTS["gii-bgb"],
    evidence_ids=frozenset({EvidenceId("fictional-2")}),
    review=ReviewState.REVIEWED,
)
FORMER = replace(
    CURRENT,
    id="fictional-former",
    valid_from=date(2018, 1, 1),
    valid_to=date(2022, 1, 1),
    evidence_ids=frozenset({EvidenceId("fictional-1")}),
)


@pytest.fixture(scope="module")
def committed() -> Case:
    """The gold case as it is stored, in the format without the fact about the financing."""
    text = (ROOT / "data/synthetic_examples/sale-017.json").read_text(encoding="utf-8")
    return Case.from_json(json.loads(text))


@pytest.fixture(scope="module")
def sale(committed: Case) -> Case:
    """The same purchase, with the statement that it was not financed."""
    return financed(committed, False)


def financed(case: Case, value: bool | None) -> Case:
    state = FactState.UNKNOWN if value is None else FactState.REPORTED
    facts = [fact for fact in case.facts if fact.key is not FINANCED]
    return replace(case, facts=(*facts, Fact(FINANCED, value, state, "answer-10")))


def dated(case: Case, day: date | None, key: FactKey = CONTRACT) -> Case:
    state = FactState.UNKNOWN if day is None else FactState.REPORTED
    facts = tuple(
        replace(fact, value=day, state=state) if fact.key is key else fact for fact in case.facts
    )
    return replace(case, facts=facts)


def select(  # noqa: PLR0913
    case: Case,
    *rules: TransitionalRule,
    versions: tuple[Version, ...] = (CURRENT, FORMER),
    key: FactKey = CONTRACT,
    provision: str = PROVISION,
    ledgers: tuple[Ledger, ...] = LEDGERS,
    time: Timestamp = NOW,
) -> Selection:
    return select_version(
        case, key, provision, versions=versions, rules=rules, ledgers=ledgers, known_at=time
    )


def test_missing_historical_source(committed: Case) -> None:
    """The gold case with the committed case, rule and ledgers, and with the review."""
    data = json.loads((ROOT / "data/labels/gold-cases.json").read_text(encoding="utf-8"))
    assert data["schema"] == "temporal-label@1"
    (label,) = data["labels"]
    assert label["case_id"] == str(committed.case_id)
    assert date(2021, 12, 29) == committed.fact(CONTRACT).value
    # Neither an empty corpus nor the current version may lead to another result.
    for versions in ((), (CURRENT,)):
        selection = select(
            committed,
            *RECORDS,
            versions=versions,
            key=FactKey(label["date_key"]),
            provision=label["provision"],
        )
        assert selection.reason_code == label["reason_code"]
        assert selection.version_id == label["version_id"]
        assert selection.rule_id == label["rule_id"]
        assert selection.question is None
    # Before the review, the committed rule was not binding.
    earlier = Timestamp(RULE.known_from.moment - timedelta(microseconds=1))
    assert select(committed, *RECORDS, time=earlier).reason_code is Reason.UNREVIEWED_RULE


def test_documented_former_version_is_selected(sale: Case) -> None:
    selection = select(sale, RULE)
    assert selection == Selection(
        CONTRACT, FactState.REPORTED, "fictional-former", None, FORMER.evidence_ids, RULE.id
    )
    # A record without its text is no documented version.
    lost = replace(FORMER, snapshot=Digest("0" * 64))
    selection = select(sale, RULE, versions=(CURRENT, lost))
    assert selection.reason_code is Reason.MISSING_HISTORICAL_SOURCE
    assert selection.evidence_ids == FORMER.evidence_ids


def test_rule_refers_to_a_fixed_day_and_not_to_the_contract(sale: Case) -> None:
    split = date(2021, 12, 30)
    older = replace(FORMER, id="fictional-older", valid_to=split)
    last = replace(FORMER, valid_from=split)
    assert select(sale, versions=(older, last)).version_id == "fictional-older"
    assert select(sale, RULE, versions=(older, last)).version_id == "fictional-former"


def test_boundary_and_other_laws(sale: Case) -> None:
    for day, version, rule_id in (
        (RULE.before - timedelta(days=1), "fictional-former", RULE.id),
        (RULE.before, "fictional-current", None),
    ):
        selection = select(dated(sale, day), RULE)
        assert (selection.version_id, selection.rule_id) == (version, rule_id)
    for other in (replace(RULE, laws=("hgb",)), replace(RULE, jurisdiction="AT")):
        assert select(sale, other).rule_id is None
    assert select(sale, RULE, provision="bgbeg/art-1").rule_id == RULE.id


def test_the_contract_decides_even_if_the_caller_names_the_delivery(sale: Case) -> None:
    assert sale.fact(DELIVERY).value == date(2022, 1, 5)
    assert select(sale, key=DELIVERY).version_id == "fictional-current"
    selection = select(sale, RULE, key=DELIVERY)
    assert (selection.version_id, selection.date_key) == ("fictional-former", CONTRACT)
    later = dated(sale, RULE.before)
    assert select(later, RULE, key=DELIVERY).date_key is DELIVERY


def test_controlling_event_first(sale: Case) -> None:
    # Only the delivery is known, and the current version would match its day.
    assert select(dated(sale, None), key=DELIVERY).version_id == "fictional-current"
    for case, reason in (
        (dated(sale, None), Reason.UNKNOWN_DATE),
        (replace(sale, disputed=(CONTRACT,)), Reason.DISPUTED_DATE),
    ):
        for rule in (RULE, DRAFT):
            selection = select(case, rule, key=DELIVERY)
            assert selection.reason_code is reason
            assert selection.question is CONTRACT
            assert selection.rule_id == RULE.id


def test_transitional_rule_priority(sale: Case) -> None:
    earlier = replace(
        RULE,
        id="fictional-earlier",
        before=date(2021, 12, 30),
        as_of=date(2020, 1, 1),
        checked_from=date(2015, 1, 1),
        priority=30,
    )
    versions = (
        CURRENT,
        replace(FORMER, valid_from=date(2021, 1, 1)),
        replace(FORMER, id="fictional-older", valid_to=date(2021, 1, 1)),
    )
    for rules in ((RULE, earlier), (earlier, RULE)):
        assert select(sale, *rules, versions=versions).version_id == "fictional-older"
        # The rule with the higher priority does not cover this contract.
        case = dated(sale, date(2021, 12, 30))
        assert select(case, *rules, versions=versions).rule_id == RULE.id
    lower = replace(earlier, priority=RULE.priority - 1)
    assert select(sale, lower, RULE, versions=versions).rule_id == RULE.id
    same = replace(earlier, priority=RULE.priority)
    selection = select(sale, same, RULE, versions=versions)
    assert selection.version_id is None
    assert selection.reason_code is Reason.CONFLICTING_RULES
    # An open date of a rule with a lower priority does not matter any more.
    on_delivery = replace(lower, date_key=DELIVERY)
    assert select(dated(sale, None, DELIVERY), on_delivery, RULE).rule_id == RULE.id


def test_unreviewed_rule_inactive(sale: Case) -> None:
    # The rule gives no result, and the period of validity does not replace it.
    selection = select(sale, DRAFT)
    assert selection.version_id is None
    assert selection.reason_code is Reason.UNREVIEWED_RULE
    assert selection.rule_id == DRAFT.id
    assert select(dated(sale, DRAFT.before), DRAFT).version_id == "fictional-current"
    # It has no effect next to a reviewed rule with a higher priority.
    draft = replace(DRAFT, id="fictional-draft", priority=RULE.priority - 1)
    assert select(sale, draft, RULE).version_id == "fictional-former"
    for priority in (RULE.priority, RULE.priority + 1):
        stronger = replace(draft, priority=priority)
        assert select(sale, RULE, stronger).reason_code is Reason.UNREVIEWED_RULE


def test_contract_before_the_checked_period(sale: Case) -> None:
    assert select(dated(sale, RULE.checked_from), RULE).version_id == "fictional-former"
    day = RULE.checked_from - timedelta(days=1)
    assert select(dated(sale, day), RULE).reason_code is Reason.UNREVIEWED_RULE


def test_rule_needs_its_own_source_and_the_state_of_knowledge(sale: Case) -> None:
    only_bgb = tuple(ledger for ledger in LEDGERS if ledger.source.id == "gii-bgb")
    selection = select(sale, RULE, ledgers=only_bgb)
    assert (selection.reason_code, selection.rule_id) == (Reason.MISSING_SOURCE, RULE.id)
    replaced = replace(RULE, known_to=NOW)
    assert select(sale, replaced).rule_id is None
    before = Timestamp(NOW.moment - timedelta(microseconds=1))
    assert select(sale, replaced, time=before).rule_id == RULE.id


def test_review_is_a_new_record(sale: Case, tmp_path: Path) -> None:
    data = json.loads((ROOT / "data/transitional_rules.json").read_text(encoding="utf-8"))
    rule = data["rules"][0]
    review = "2027-01-01T00:00:00Z"
    reviewed = {**rule, "known_from": review, "known_to": None, "review": "reviewed"}
    path = tmp_path / "rules.json"
    path.write_text(
        json.dumps({**data, "rules": [{**rule, "known_to": review}, reviewed]}), encoding="utf-8"
    )
    rules = load_rules(path)
    assert select(sale, *rules).version_id == "fictional-former"
    before = Timestamp(NOW.moment - timedelta(microseconds=1))
    assert select(sale, *rules, time=before).reason_code is Reason.UNREVIEWED_RULE


def test_unreviewed_and_overlapping_former_versions(sale: Case) -> None:
    draft = replace(FORMER, review=ReviewState.DRAFT)
    assert select(sale, RULE, versions=(draft,)).reason_code is Reason.UNREVIEWED_VERSION
    selection = select(sale, RULE, versions=(FORMER, replace(FORMER, id="fictional-3")))
    assert (selection.reason_code, selection.rule_id) == (Reason.OVERLAPPING_VERSIONS, RULE.id)


def test_committed_rule_matches_the_norm_change_and_the_active_source() -> None:
    changes = {base.norm_change.id: base.norm_change for base in pilot().base_cases}
    assert RULE.review is ReviewState.REVIEWED
    assert RULE.before == changes[RULE.id].applies_from
    assert RULE.as_of == RULE.before - timedelta(days=1)
    assert RULE.snapshot == SNAPSHOTS["gii-bgbeg"]


def test_variants_of_the_reform_of_2022() -> None:
    for base in pilot().base_cases:
        if base.norm_change.id != RULE.id:
            continue
        variants = base.variants()
        results = {name: select(case, RULE, versions=()) for name, case in variants.items()}
        assert results[Variant.BEFORE_CUT].reason_code is Reason.MISSING_HISTORICAL_SOURCE
        assert results[Variant.ON_CUT].reason_code is Reason.MISSING_VERSION
        assert results[Variant.UNKNOWN_DATE].question is CONTRACT
        # The committed rule for the reform of 2026 also covers a contract on the key date.
        selection = select(variants[Variant.ON_CUT], *RECORDS, versions=())
        assert selection.reason_code is Reason.MISSING_HISTORICAL_SOURCE
        assert selection.rule_id == REPAIR.id


@pytest.mark.parametrize(
    ("provision", "covered"),
    [
        ("bgb/par-433", False),
        ("bgb/par-433a", False),
        ("bgb/par-434", True),
        ("bgb/par-434/abs-3/satz-2", True),
        ("bgb/par-445a", True),
        ("bgb/par-475e/abs-1", True),
        ("bgb/par-479", True),
        ("bgb/par-479a", False),
        ("bgb/par-480", False),
        ("bgb/par-1000", False),
        ("bgb", False),
        ("bgb/anlage-434", False),
        ("hgb/par-434", False),
        ("bgbeg/art-246a/par-1", True),
    ],
)
def test_range_of_sections(sale: Case, provision: str, covered: bool) -> None:
    case = dated(sale, date(2023, 5, 1))
    selection = select(case, REPAIR, provision=provision)
    assert selection.rule_id == (REPAIR.id if covered else None)


def test_reform_of_2026(sale: Case) -> None:
    reform = date(2026, 7, 31)
    former = replace(CURRENT, id="fictional-2022", valid_to=reform)
    current = replace(CURRENT, valid_from=reform)
    both = (former, current)
    for day, version, rule_id in (
        (REPAIR.checked_from, "fictional-2022", REPAIR.id),
        (reform - timedelta(days=1), "fictional-2022", REPAIR.id),
        (reform, "fictional-current", None),
    ):
        selection = select(dated(sale, day), REPAIR, versions=both)
        assert (selection.version_id, selection.rule_id) == (version, rule_id)
    # A change after 22 July 2026 does not concern a contract from the days before the key date.
    case = dated(sale, reform - timedelta(days=1))
    changed = replace(CURRENT, valid_from=REPAIR.as_of + timedelta(days=1))
    assert select(case, versions=(changed,)).version_id == "fictional-current"
    selection = select(case, REPAIR, versions=(changed,))
    assert selection.reason_code is Reason.MISSING_HISTORICAL_SOURCE
    assert select(case, *RECORDS, versions=both).version_id == "fictional-2022"
    assert select(dated(sale, reform), *RECORDS, versions=both).version_id == "fictional-current"


def test_review_of_the_rule_of_2026(sale: Case) -> None:
    """The review is a new record, and the draft stays the state of knowledge before it."""
    assert REPAIR.review is ReviewState.REVIEWED
    assert REPAIR.snapshot == SNAPSHOTS["gii-bgbeg"]
    assert REPAIR_DRAFT.known_to == REPAIR.known_from
    assert (
        replace(
            REPAIR_DRAFT, known_from=REPAIR.known_from, known_to=None, review=ReviewState.REVIEWED
        )
        == REPAIR
    )
    case = dated(sale, date(2023, 5, 1))
    before = Timestamp(REPAIR.known_from.moment - timedelta(microseconds=1))
    assert select(case, *RECORDS, time=before).reason_code is Reason.UNREVIEWED_RULE
    assert select(case, *RECORDS, time=REPAIR.known_from).rule_id == REPAIR.id


def test_rule_of_2022_precedes_the_rule_of_2026(sale: Case) -> None:
    assert RULE.priority > REPAIR.priority
    assert REPAIR.checked_from == RULE.before
    for rules in ((RULE, REPAIR), (REPAIR, RULE)):
        assert select(sale, *rules).rule_id == RULE.id
        assert select(dated(sale, RULE.before), *rules).rule_id == REPAIR.id
    # Without the older rule, the newer one gives no result for a contract from 2021.
    assert select(sale, REPAIR).reason_code is Reason.UNREVIEWED_RULE


def test_financed_purchase_abstains(sale: Case) -> None:
    case = financed(sale, True)
    selection = select(case, *RECORDS)
    assert selection == Selection(
        CONTRACT,
        FactState.REPORTED,
        None,
        Reason.FINANCED_PURCHASE,
        FORMER.evidence_ids,
        RULE.id,
    )
    assert selection.question is None
    # The check does not replace an earlier reason, and it concerns two laws only.
    selection = select(case, *RECORDS, versions=())
    assert selection.reason_code is Reason.MISSING_HISTORICAL_SOURCE
    for provision, version in (("bgbeg/art-1", None), ("hgb/par-1", "fictional-current")):
        versions = (replace(CURRENT, provision=provision, valid_from=date(2018, 1, 1)),)
        assert select(case, versions=versions, provision=provision).version_id == version


def test_unknown_financing_asks(committed: Case, sale: Case) -> None:
    cases = [committed, financed(sale, None)]
    cases += [replace(financed(sale, value), disputed=(FINANCED,)) for value in (True, False)]
    for case in cases:
        # The question is asked for the delivery as well, and only if the answer matters.
        for key in (CONTRACT, DELIVERY):
            selection = select(case, key=key)
            assert selection.version_id is None
            assert selection.reason_code is Reason.UNKNOWN_FINANCING
            assert selection.question is FINANCED
        assert select(case, versions=()).question is None


def test_financing_before_and_on_the_key_date(sale: Case) -> None:
    reform = date(2026, 11, 20)
    for value, reason in (
        (True, Reason.FINANCED_PURCHASE),
        (None, Reason.UNKNOWN_FINANCING),
        (False, None),
    ):
        case = financed(sale, value)
        assert select(dated(case, reform - timedelta(days=1)), *RECORDS).reason_code is reason
        assert select(dated(case, reform), *RECORDS).version_id == "fictional-current"


def test_financing_needs_the_day_of_the_contract(sale: Case) -> None:
    # The delivery decides here, and it cannot stand in for the day of the contract.
    for value in (True, None):
        case = financed(sale, value)
        for changed, reason in (
            (dated(case, None), Reason.UNKNOWN_DATE),
            (replace(case, disputed=(CONTRACT,)), Reason.DISPUTED_DATE),
        ):
            selection = select(changed, key=DELIVERY)
            assert (selection.reason_code, selection.question) == (reason, CONTRACT)


SECTION_434 = "bgb/par-434"
START = date(2026, 7, 31)
END = date(2027, 12, 31)
BUYER, SELLER = FactKey.BUYER_STATUS, FactKey.SELLER_STATUS


def parties(case: Case, buyer: str | None, seller: str | None) -> Case:
    values = {BUYER: buyer, SELLER: seller}
    facts = tuple(
        replace(
            fact,
            value=values[fact.key],
            state=FactState.UNKNOWN if values[fact.key] is None else FactState.REPORTED,
        )
        if fact.key in values
        else fact
        for fact in case.facts
    )
    return replace(case, facts=facts)


def select_434(case: Case, provision: str = SECTION_434, key: FactKey = CONTRACT) -> Selection:
    versions = tuple(replace(item, provision=provision) for item in (CURRENT, FORMER))
    return select(case, *RECORDS, versions=versions, key=key, provision=provision)


def test_contract_between_businesses_abstains(sale: Case) -> None:
    case = dated(parties(sale, "business", "business"), START)
    for part in ("", "/abs-3", "/abs-3/satz-2"):
        assert select_434(case, SECTION_434 + part) == Selection(
            CONTRACT,
            FactState.REPORTED,
            None,
            Reason.PARTLY_APPLICABLE_VERSION,
            CURRENT.evidence_ids,
        )
    assert select_434(case).question is None
    # Neither an earlier reason nor the check of the financing is replaced.
    selection = select(case, *RECORDS, versions=(), provision=SECTION_434)
    assert selection.reason_code is Reason.MISSING_VERSION
    assert select_434(financed(case, True)).reason_code is Reason.FINANCED_PURCHASE


def test_repairability_on_the_key_dates(sale: Case) -> None:
    case = parties(sale, "business", "business")
    for day in (START, END):
        assert select_434(dated(case, day)).reason_code is Reason.PARTLY_APPLICABLE_VERSION
    after = select_434(dated(case, END + timedelta(days=1)))
    assert after.version_id == "fictional-current"
    # The rule for the first sentence decides about the day before.
    before = select_434(dated(case, START - timedelta(days=1)))
    assert (before.version_id, before.rule_id) == ("fictional-current", REPAIR.id)


def test_consumer_is_not_affected(sale: Case) -> None:
    for buyer, seller in (
        ("consumer", "business"),
        ("business", "consumer"),
        ("consumer", None),
        (None, "consumer"),
    ):
        case = dated(parties(sale, buyer, seller), START)
        assert select_434(case).version_id == "fictional-current"


def test_unknown_status_asks(sale: Case) -> None:
    case = dated(sale, START)
    businesses = parties(case, "business", "business")
    for changed, question in (
        (parties(case, None, "business"), BUYER),
        (parties(case, "business", None), SELLER),
        (parties(case, None, None), BUYER),
        (replace(businesses, disputed=(BUYER,)), BUYER),
        (replace(businesses, disputed=(SELLER,)), SELLER),
        (replace(parties(case, "consumer", "business"), disputed=(BUYER,)), BUYER),
    ):
        selection = select_434(changed)
        assert (selection.reason_code, selection.question) == (Reason.UNKNOWN_STATUS, question)
        assert selection.date_key is CONTRACT
        # The answer does not matter for a contract after the period.
        assert select_434(dated(changed, END + timedelta(days=1))).question is None


def test_repairability_needs_the_day_of_the_contract(sale: Case) -> None:
    versions = (replace(CURRENT, provision=SECTION_434),)
    for buyer in ("business", None):
        case = dated(parties(sale, buyer, "business"), START, DELIVERY)
        for changed, reason in (
            (dated(case, None), Reason.UNKNOWN_DATE),
            (replace(case, disputed=(CONTRACT,)), Reason.DISPUTED_DATE),
        ):
            # Without a transitional rule, the delivery alone would lead to a version.
            selection = select(changed, versions=versions, key=DELIVERY, provision=SECTION_434)
            assert (selection.reason_code, selection.question) == (reason, CONTRACT)


@pytest.mark.parametrize(
    "provision",
    [
        "bgb/par-434/abs-1",
        "bgb/par-434/abs-3/satz-1",
        "bgb/par-434/abs-3/satz-4",
        "bgb/par-434a",
        "bgb/par-477",
        "bgbeg/art-434",
        "xgb/par-434",
    ],
)
def test_other_parts_of_section_434(sale: Case, provision: str) -> None:
    case = dated(parties(sale, "business", "business"), START)
    assert select_434(case, provision).version_id == "fictional-current"


@pytest.mark.parametrize(
    ("law", "first", "last", "message"),
    [
        ("bgb", "479", "434", "ends before it starts"),
        ("bgb", "475b", "475a", "ends before it starts"),
        ("bgb", "§ 434", "479", "invalid section"),
        ("bgb", "0434", "479", "invalid section"),
        ("bgb/par-1", "434", "479", "not a whole law"),
    ],
)
def test_invalid_ranges(law: str, first: str, last: str, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        SectionRange(law, first, last)


def pilot() -> Pilot:
    return Pilot.load(ROOT / "data")


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"as_of": RULE.before}, "before the key date"),
        ({"checked_from": RULE.before}, "before the key date"),
        ({"laws": ()}, "scope is empty"),
        ({"laws": ("bgb", "bgb")}, "duplicate"),
        ({"laws": ("bgb/par-477",)}, "not a whole law"),
        ({"sections": (SectionRange("bgb", "434", "479"),)}, "duplicate"),
        ({"date_key": FactKey.DEFECT}, "not a date"),
        ({"priority": True}, "not an integer"),
        ({"known_to": RULE.known_from}, "known_to is not after"),
        ({"jurisdiction": "Germany"}, "jurisdiction"),
        ({"provision": "Art. 229 § 58"}, "provision"),
    ],
)
def test_invalid_rules(change: dict[str, object], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        replace(RULE, **change)


def test_malformed_files(tmp_path: Path) -> None:
    data = json.loads((ROOT / "data/transitional_rules.json").read_text(encoding="utf-8"))
    path = tmp_path / "rules.json"
    rule = data["rules"][0]
    without = {name: value for name, value in rule.items() if name != "review"}
    number = {"law": "hgb", "first": 434, "last": 479}
    for changed, message in (
        ({**data, "schema": "transitional-rules@1"}, "unsupported schema"),
        ({**data, "rules": [rule, rule]}, "two records are in use"),
        ({**data, "rules": [{**rule, "sections": [["bgb", 434, 479]]}]}, "object|fields"),
        ({**data, "rules": [{**rule, "sections": [number]}]}, "invalid section"),
        ({**data, "rules": [without]}, "missing or unknown fields"),
        ({**data, "rules": [{**rule, "before": "01.01.2022"}]}, "invalid day"),
        ({**data, "rules": [{**rule, "review": "approved"}]}, "not a valid ReviewState"),
    ):
        path.write_text(json.dumps(changed), encoding="utf-8")
        with pytest.raises(ValueError, match=message):
            load_rules(path)


def test_protocol_names_the_metrics_and_the_label_schema() -> None:
    folder = ROOT / "protocols/temporal/v1"
    protocol = json.loads((folder / "protocol.yaml").read_text(encoding="utf-8"))
    labels = json.loads((ROOT / "data/labels/gold-cases.json").read_text(encoding="utf-8"))
    assert protocol["label_schema"] == labels["schema"]
    names = [metric["name"] for metric in protocol["metric_specs"]]
    assert names == ["applicable_version_accuracy", "correct_abstention_rate"]
