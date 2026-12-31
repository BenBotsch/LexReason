"""Tests of the selection of a version. All versions and their texts are fictional."""

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from bb_contracts import Digest, EvidenceId, Reference, Timestamp

from lexreason import Case, FactKey, FactState, ReviewState
from lexreason.pilot import Pilot, Variant
from lexreason.snapshots import Ledger, Snapshot, Source
from lexreason.versions import Reason, Selection, Version, select_version

ROOT = Path(__file__).resolve().parent.parent
CUT = date(2022, 1, 1)
PROVISION = "mgb/par-1"
CONTRACT = FactKey.CONTRACT_DATE
DELIVERY = FactKey.DELIVERY_DATE
SOURCE = Source(
    id="mgb",
    publisher="Example",
    document_uri="https://example.org/mgb.zip",
    schema_uri="https://example.org/mgb.dtd",
    terms_uri="https://example.org/terms",
    license_ref="MIT",
    allowed_uses=("testing",),
    coverage="fictional",
)


def at(days: int) -> Timestamp:
    return Timestamp(datetime(2030, 1, 1, tzinfo=UTC) + timedelta(days=days))


def snapshot(name: str) -> Snapshot:
    return Snapshot(
        document=Digest(name * 64),
        schema=Digest("0" * 64),
        parser=Reference.parse("example@1"),
        document_uri=SOURCE.document_uri,
        schema_uri=SOURCE.schema_uri,
        retrieved_at=at(0),
        revision=name,
        problem=None,
    )


# One source for each text, because only one snapshot of a source is active at a time.
OLD_TEXT, NEW_TEXT = snapshot("a"), snapshot("b")
LEDGERS = tuple(Ledger(SOURCE).add(item).confirm(item.id, at(1)) for item in (OLD_TEXT, NEW_TEXT))
OLD = Version(
    id="mgb-1-old",
    provision=PROVISION,
    jurisdiction="DE",
    valid_from=date(1990, 1, 1),
    valid_to=CUT,
    known_from=at(2),
    known_to=None,
    snapshot=OLD_TEXT.id,
    evidence_ids=frozenset({EvidenceId("gazette-1")}),
    review=ReviewState.REVIEWED,
)
NEW = replace(
    OLD,
    id="mgb-1-new",
    valid_from=CUT,
    valid_to=None,
    snapshot=NEW_TEXT.id,
    evidence_ids=frozenset({EvidenceId("gazette-2")}),
)
BOTH = (OLD, NEW)


@pytest.fixture(scope="module")
def pilot() -> Pilot:
    return Pilot.load(ROOT / "data")


@pytest.fixture(scope="module")
def draft(pilot: Pilot) -> Case:
    return pilot.base_cases[0].case


def dated(case: Case, key: FactKey, day: date | None) -> Case:
    state = FactState.UNKNOWN if day is None else FactState.REPORTED
    facts = tuple(
        replace(fact, value=day, state=state) if fact.key is key else fact for fact in case.facts
    )
    return replace(case, facts=facts, evidence=(), disputed=())


def select(
    case: Case,
    versions: tuple[Version, ...] = BOTH,
    key: FactKey = CONTRACT,
    ledgers: tuple[Ledger, ...] = LEDGERS,
    time: Timestamp | None = None,
) -> Selection:
    known_at = time or at(10)
    return select_version(
        case, key, PROVISION, versions=versions, rules=(), ledgers=ledgers, known_at=known_at
    )


def abstained(selection: Selection, reason: Reason, *evidence: str) -> None:
    assert selection.version_id is None
    assert selection.reason_code is reason
    assert selection.evidence_ids == {EvidenceId(name) for name in evidence}


def test_before_cut(draft: Case) -> None:
    selection = select(dated(draft, CONTRACT, CUT - timedelta(days=1)))
    assert selection == Selection(CONTRACT, FactState.REPORTED, "mgb-1-old", None, OLD.evidence_ids)
    assert selection.question is None


def test_on_cut(draft: Case) -> None:
    for days in (0, 1, 4000):
        selection = select(dated(draft, CONTRACT, CUT + timedelta(days=days)))
        assert selection.version_id == "mgb-1-new"
        assert selection.evidence_ids == NEW.evidence_ids


def test_unknown_date_leads_to_a_question(draft: Case) -> None:
    case = dated(dated(draft, CONTRACT, None), DELIVERY, CUT)
    # The question is asked even if the date could not change the result.
    for versions in (BOTH, (NEW,), ()):
        selection = select(case, versions)
        abstained(selection, Reason.UNKNOWN_DATE)
        assert selection.question is CONTRACT


def test_disputed_date_leads_to_a_question(draft: Case) -> None:
    case = replace(dated(draft, CONTRACT, CUT), disputed=(CONTRACT,))
    selection = select(case)
    abstained(selection, Reason.DISPUTED_DATE)
    assert selection.question is CONTRACT
    assert select(replace(case, disputed=(FactKey.DEFECT_CAUSE,))).version_id == "mgb-1-new"


def test_contract_and_delivery_dates_remain_distinct(draft: Case) -> None:
    case = dated(dated(draft, CONTRACT, CUT - timedelta(days=1)), DELIVERY, CUT)
    assert select(case, key=CONTRACT).version_id == "mgb-1-old"
    delivery = select(case, key=DELIVERY)
    assert (delivery.version_id, delivery.date_key) == ("mgb-1-new", DELIVERY)
    selection = select(dated(case, DELIVERY, None), key=DELIVERY)
    abstained(selection, Reason.UNKNOWN_DATE)
    assert selection.question is DELIVERY
    with pytest.raises(ValueError, match="not a date"):
        select(case, key=FactKey.DEFECT)


def test_missing_version(draft: Case) -> None:
    before = dated(draft, CONTRACT, CUT - timedelta(days=1))
    others = (
        replace(OLD, provision="mgb/par-1/abs-1"),
        replace(OLD, jurisdiction="AT"),
        replace(OLD, valid_to=CUT - timedelta(days=1)),
    )
    # The current version never stands in for a missing earlier one.
    for versions in ((), (NEW,), *((other, NEW) for other in others)):
        selection = select(before, versions)
        abstained(selection, Reason.MISSING_VERSION)
        assert selection.question is None
    abstained(select(dated(draft, CONTRACT, CUT), (OLD,)), Reason.MISSING_VERSION)


def test_missing_source(draft: Case) -> None:
    case = dated(draft, CONTRACT, CUT)
    pending = Ledger(SOURCE).add(NEW_TEXT)
    replaced = LEDGERS[1].add(OLD_TEXT).confirm(OLD_TEXT.id, at(5))
    for ledgers in ((), (LEDGERS[0],), (pending,), (replaced,)):
        abstained(select(case, ledgers=ledgers), Reason.MISSING_SOURCE, "gazette-2")
    assert select(case, ledgers=(replaced.rollback(NEW_TEXT.id, at(6)),)).version_id == "mgb-1-new"


def test_overlap(draft: Case) -> None:
    late = replace(OLD, valid_to=CUT + timedelta(days=1))
    for versions in ((late, NEW), (NEW, late)):
        selection = select(dated(draft, CONTRACT, CUT), versions)
        abstained(selection, Reason.OVERLAPPING_VERSIONS, "gazette-1", "gazette-2")
        # The day after the overlap has one version again.
        after = dated(draft, CONTRACT, CUT + timedelta(days=1))
        assert select(after, versions).version_id == "mgb-1-new"
    # A missing text does not resolve the contradiction between two records.
    selection = select(dated(draft, CONTRACT, CUT), (late, NEW), ledgers=(LEDGERS[1],))
    assert selection.reason_code is Reason.OVERLAPPING_VERSIONS
    assert select(dated(draft, CONTRACT, CUT), (NEW, NEW)).version_id is None


def test_unreviewed_version_is_never_selected(draft: Case) -> None:
    case = dated(draft, CONTRACT, CUT)
    unreviewed = replace(NEW, id="mgb-1-draft", review=ReviewState.DRAFT)
    abstained(select(case, (OLD, unreviewed)), Reason.UNREVIEWED_VERSION, "gazette-2")
    assert select(case, (unreviewed, NEW)).version_id == "mgb-1-new"


def test_state_of_knowledge(draft: Case) -> None:
    case = dated(draft, CONTRACT, CUT)
    # The first record gave the wrong key date and was corrected on day 7.
    wrong = replace(OLD, valid_to=CUT + timedelta(days=30), known_to=at(7))
    history = (wrong, replace(OLD, known_from=at(7)), replace(NEW, known_from=at(7)))
    abstained(select(case, history, time=at(1)), Reason.MISSING_VERSION)
    assert select(case, history, time=at(2)).version_id == "mgb-1-old"
    assert select(case, history, time=at(6)).version_id == "mgb-1-old"
    assert select(case, history, time=at(7)).version_id == "mgb-1-new"


def test_source_is_the_one_of_that_time(draft: Case) -> None:
    case = dated(draft, CONTRACT, CUT)
    ledger = Ledger(SOURCE).add(NEW_TEXT).add(OLD_TEXT)
    ledger = ledger.confirm(NEW_TEXT.id, at(3)).confirm(OLD_TEXT.id, at(5))
    times = [ledger.active_at(at(day)) for day in (2, 3, 4, 5, 6)]
    assert times == [None, NEW_TEXT, NEW_TEXT, OLD_TEXT, OLD_TEXT]
    results = [select(case, ledgers=(ledger,), time=at(day)).reason_code for day in (2, 3, 5)]
    assert results == [Reason.MISSING_SOURCE, None, Reason.MISSING_SOURCE]


def test_reported_and_verified_dates_are_marked(draft: Case) -> None:
    case = dated(draft, CONTRACT, CUT)
    assert select(case).date_state is FactState.REPORTED
    facts = tuple(
        replace(fact, state=FactState.VERIFIED) if fact.key is CONTRACT else fact
        for fact in case.facts
    )
    reviewed = replace(case, facts=facts, review=ReviewState.REVIEWED)
    assert select(reviewed).date_state is FactState.VERIFIED


def test_all_variants_of_the_pilot(pilot: Pilot) -> None:
    results = []
    for base in pilot.base_cases:
        cut = base.norm_change.applies_from
        versions = (replace(OLD, valid_to=cut), replace(NEW, valid_from=cut))
        for variant, case in base.variants().items():
            selection = select(case, versions)
            results.append((variant, selection.version_id or selection.reason_code))
    assert len(results) == 60
    assert set(results) == {
        (Variant.BEFORE_CUT, "mgb-1-old"),
        (Variant.ON_CUT, "mgb-1-new"),
        (Variant.UNKNOWN_DATE, Reason.UNKNOWN_DATE),
    }


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"valid_to": OLD.valid_from}, "valid_to is not after"),
        ({"known_to": OLD.known_from}, "known_to is not after"),
        ({"evidence_ids": frozenset()}, "needs evidence"),
        ({"jurisdiction": "Germany"}, "jurisdiction"),
        ({"provision": "§ 1 MGB"}, "provision"),
        ({"id": ""}, "id"),
        ({"valid_from": datetime(1990, 1, 1, tzinfo=UTC)}, "date without a time"),
    ],
)
def test_invalid_versions(change: dict[str, object], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        replace(OLD, **change)


def test_invalid_arguments(draft: Case) -> None:
    for version, reason in ((None, None), ("mgb-1-old", Reason.MISSING_SOURCE)):
        with pytest.raises(ValueError, match="either a version or a reason"):
            Selection(CONTRACT, FactState.REPORTED, version, reason)
    with pytest.raises(ValueError, match="provision"):
        select_version(
            draft, CONTRACT, "§ 1", versions=BOTH, rules=(), ledgers=LEDGERS, known_at=at(10)
        )
