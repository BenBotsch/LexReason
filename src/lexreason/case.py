"""Case file of a dispute about a sale.

Every fact names its origin and its state. A gap is stated as `unknown` instead of being
left out, and no fact is ever derived from another one.
"""

import json
import re
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Any, Self

from bb_contracts import CalendarDay, CaseId, GroupId

# The second format adds the fact `financed`. The pilot stays in the first one.
SCHEMA_1 = "legal-case@1"
SCHEMA_2 = "legal-case@2"

# Address of a provision, such as `bgb/par-477`, or the name of a record.
ADDRESS = re.compile(r"(?=.{1,128}$)[a-z0-9]+(?:[/-][a-z0-9]+)*")

_DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_NAME = re.compile(r"(?=.{1,64}$)[a-z0-9]+(?:[_-][a-z0-9]+)*")
_ANSWER = re.compile(r"answer-[1-9][0-9]{0,3}")
_TEXT = re.compile(r"(?=.{1,2000}$)\S(?:.*\S)?")


class Role(StrEnum):
    """Role of a party in the contract of sale."""

    BUYER = "buyer"
    SELLER = "seller"


class Goal(StrEnum):
    """What the buyer wants to achieve. A goal says nothing about its chance of success."""

    REPAIR = "repair"
    REPLACEMENT = "replacement"
    PRICE_REDUCTION = "price_reduction"
    RESCISSION = "rescission"
    REVOCATION = "revocation"
    EXPENSES = "expenses"
    DAMAGES = "damages"


class FactKey(StrEnum):
    """Facts that every case file has to address.

    `financed` states whether the price is paid wholly or partly with a loan or in
    instalments, and only `legal-case@2` contains it. It does not say whether the contracts
    are linked under § 358 (3) BGB.
    """

    BUYER_STATUS = "buyer_status"
    SELLER_STATUS = "seller_status"
    NEW_GOODS = "new_goods"
    CONTRACT_DATE = "contract_date"
    DELIVERY_DATE = "delivery_date"
    RISK_TRANSFER_DATE = "risk_transfer_date"
    DEFECT = "defect"
    DEFECT_APPEARANCE_DATE = "defect_appearance_date"
    DEFECT_CAUSE = "defect_cause"
    FINANCED = "financed"


class FactState(StrEnum):
    """State of a fact. `verified` is reserved for a case file that was reviewed."""

    REPORTED = "reported"
    VERIFIED = "verified"
    UNKNOWN = "unknown"


class ReviewState(StrEnum):
    """State of the whole case file."""

    DRAFT = "draft"
    REVIEWED = "reviewed"


DATES = frozenset(
    {
        FactKey.CONTRACT_DATE,
        FactKey.DELIVERY_DATE,
        FactKey.RISK_TRANSFER_DATE,
        FactKey.DEFECT_APPEARANCE_DATE,
    }
)
_STATUS = frozenset({FactKey.BUYER_STATUS, FactKey.SELLER_STATUS})
_FLAGS = frozenset({FactKey.NEW_GOODS, FactKey.FINANCED})


@dataclass(frozen=True, slots=True)
class Fact:
    """Statement about the dispute.

    Attributes:
        key: Subject of the statement.
        value: Date, truth value or text, depending on the key. An unknown fact has none.
        state: Whether the value is reported, verified or unknown.
        source: Answer, message or document that the statement comes from.
    """

    key: FactKey
    value: date | bool | str | None
    state: FactState
    source: str

    def __post_init__(self) -> None:
        if (self.value is None) != (self.state is FactState.UNKNOWN):
            raise ValueError(f"{self.key}: exactly an unknown fact has no value")
        if self.value is None:
            return
        if self.key in DATES:
            valid = type(self.value) is date
        elif self.key in _FLAGS:
            valid = isinstance(self.value, bool)
        elif self.key in _STATUS:
            valid = self.value in ("consumer", "business")
        else:
            valid = isinstance(self.value, str) and _TEXT.fullmatch(self.value) is not None
        if not valid:
            raise ValueError(f"{self.key}: invalid value {self.value!r}")

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        key_text, value, state, source = _fields(data, "key", "value", "state", "source")
        key = FactKey(key_text)
        if key in DATES and value is not None:
            value = _day(value)
        return cls(key, value, FactState(state), _match(_NAME, source, "source"))

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        value = self.value.isoformat() if isinstance(self.value, date) else self.value
        return {
            "key": self.key.value,
            "value": value,
            "state": self.state.value,
            "source": self.source,
        }


@dataclass(frozen=True, slots=True)
class Party:
    """Fictional party. The description contains no name."""

    id: str
    role: Role
    description: str

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        id_, role, description = _fields(data, "id", "role", "description")
        return cls(_match(_NAME, id_, "id"), Role(role), _match(_TEXT, description, "description"))

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {"id": self.id, "role": self.role.value, "description": self.description}


@dataclass(frozen=True, slots=True)
class Message:
    """Message between the parties. The day is `None` when it is unknown."""

    id: str
    sender: str
    day: date | None
    text: str

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        id_, sender, day, text = _fields(data, "id", "sender", "day", "text")
        return cls(
            _match(_NAME, id_, "id"),
            _match(_NAME, sender, "sender"),
            None if day is None else _day(day),
            _match(_TEXT, text, "text"),
        )

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        day = None if self.day is None else self.day.isoformat()
        return {"id": self.id, "sender": self.sender, "day": day, "text": self.text}


@dataclass(frozen=True, slots=True)
class Evidence:
    """Available document and the facts that it is offered for."""

    id: str
    kind: str
    description: str
    supports: tuple[FactKey, ...]

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        id_, kind, description, supports = _fields(data, "id", "kind", "description", "supports")
        return cls(
            _match(_NAME, id_, "id"),
            _match(_NAME, kind, "kind"),
            _match(_TEXT, description, "description"),
            tuple(FactKey(key) for key in _list(supports, "supports")),
        )

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {
            "id": self.id,
            "kind": self.kind,
            "description": self.description,
            "supports": [key.value for key in self.supports],
        }


@dataclass(frozen=True, slots=True)
class Case:
    """Complete case file.

    Attributes:
        case_id: Identifier of this case.
        family: Group of cases that share one dispute. It is the unit of every split.
        jurisdiction: Legal system, for example `DE`.
        goals: What the buyer wants.
        parties: Exactly one buyer and one seller.
        facts: One entry for each `FactKey`. Without `financed`, the format is `legal-case@1`.
        communication: Messages between the parties in the given order.
        evidence: Documents that are available.
        missing_documents: Kinds of documents that nobody has provided yet.
        disputed: Facts that the parties disagree about.
        review: State of the case file.
    """

    case_id: CaseId
    family: GroupId
    jurisdiction: str
    goals: tuple[Goal, ...]
    parties: tuple[Party, ...]
    facts: tuple[Fact, ...]
    communication: tuple[Message, ...]
    evidence: tuple[Evidence, ...]
    missing_documents: tuple[str, ...]
    disputed: tuple[FactKey, ...]
    review: ReviewState

    def __post_init__(self) -> None:
        CalendarDay(date(2000, 1, 1), self.jurisdiction)  # Checks the form of the code.
        if not self.goals:
            raise ValueError("a case needs at least one goal")
        if sorted(party.role for party in self.parties) != sorted(Role):
            raise ValueError("a case needs exactly one buyer and one seller")
        keys = [fact.key for fact in self.facts]
        expected = [key for key in FactKey if key is not FactKey.FINANCED or key in keys]
        if sorted(keys) != sorted(expected):
            raise ValueError("a case needs exactly one entry for each fact, unknown ones included")
        if not set(keys).issuperset(self.disputed):
            raise ValueError("a disputed fact has no entry")
        records = [message.id for message in self.communication]
        records += [item.id for item in self.evidence]
        for name, items in (
            ("goal", self.goals),
            ("party", [party.id for party in self.parties]),
            ("message or document", records),
            ("missing document", self.missing_documents),
            ("disputed fact", self.disputed),
        ):
            if len(set(items)) != len(items):
                raise ValueError(f"a {name} appears twice")
        if any(_ANSWER.fullmatch(record) for record in records):
            raise ValueError("the form answer-N is reserved for answers of the interview")
        senders = {party.id for party in self.parties}
        for message in self.communication:
            if message.sender not in senders:
                raise ValueError(f"{message.id}: unknown sender {message.sender!r}")
        self._check_facts(records)

    def _check_facts(self, records: list[str]) -> None:
        for fact in self.facts:
            if fact.source not in records and not _ANSWER.fullmatch(fact.source):
                raise ValueError(f"{fact.key}: unknown source {fact.source!r}")
            if fact.state is FactState.VERIFIED and self.review is not ReviewState.REVIEWED:
                raise ValueError(f"{fact.key}: a draft contains no verified facts")
        for item in self.evidence:
            for key in item.supports:
                if self.fact(key).state is FactState.UNKNOWN:
                    raise ValueError(f"{item.id}: supports the unknown fact {key}")
        # The transfer of risk is a legal assessment and not a copy of the delivery record.
        transfer = self.fact(FactKey.RISK_TRANSFER_DATE)
        if (
            transfer.state is FactState.VERIFIED
            and transfer.source == self.fact(FactKey.DELIVERY_DATE).source
        ):
            raise ValueError("a delivery record alone does not verify the transfer of risk")

    @property
    def schema(self) -> str:
        """The format of this case file, which follows from its facts."""
        financed = any(fact.key is FactKey.FINANCED for fact in self.facts)
        return SCHEMA_2 if financed else SCHEMA_1

    def fact(self, key: FactKey) -> Fact:
        """Return the fact with this key. A fact that the format lacks is unknown."""
        for fact in self.facts:
            if fact.key is key:
                return fact
        return Fact(key, None, FactState.UNKNOWN, self.schema)

    def verified_day(self, key: FactKey) -> CalendarDay | None:
        """Return the day of a verified date fact, or `None` if it is not verified.

        There is no fallback to another date, so a delivery never stands in for the
        conclusion of the contract or the transfer of risk.

        Raises:
            ValueError: If the key does not name a date.
        """
        if key not in DATES:
            raise ValueError(f"{key} is not a date")
        fact = self.fact(key)
        if fact.state is not FactState.VERIFIED or not isinstance(fact.value, date):
            return None
        return CalendarDay(fact.value, self.jurisdiction)

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form.

        Raises:
            ValueError: If a field is missing, unknown, malformed or contradicts another.
        """
        (
            schema,
            case_id,
            family,
            jurisdiction,
            goals,
            parties,
            facts,
            communication,
            evidence,
            missing_documents,
            disputed,
            review,
        ) = _fields(
            data,
            "schema",
            "case_id",
            "family",
            "jurisdiction",
            "goals",
            "parties",
            "facts",
            "communication",
            "evidence",
            "missing_documents",
            "disputed",
            "review",
        )
        if schema not in (SCHEMA_1, SCHEMA_2):
            raise ValueError(f"unsupported schema: {schema!r}")
        case = cls(
            case_id=CaseId(case_id),
            family=GroupId(family),
            jurisdiction=jurisdiction,
            goals=tuple(Goal(goal) for goal in _list(goals, "goals")),
            parties=tuple(Party.from_json(item) for item in _list(parties, "parties")),
            facts=tuple(Fact.from_json(item) for item in _list(facts, "facts")),
            communication=tuple(
                Message.from_json(item) for item in _list(communication, "communication")
            ),
            evidence=tuple(Evidence.from_json(item) for item in _list(evidence, "evidence")),
            missing_documents=tuple(
                _match(_NAME, kind, "missing document")
                for kind in _list(missing_documents, "missing_documents")
            ),
            disputed=tuple(FactKey(key) for key in _list(disputed, "disputed")),
            review=ReviewState(review),
        )
        if case.schema != schema:
            raise ValueError(f"the facts do not fit the format {schema}")
        return case

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {
            "schema": self.schema,
            "case_id": str(self.case_id),
            "family": str(self.family),
            "jurisdiction": self.jurisdiction,
            "goals": [goal.value for goal in self.goals],
            "parties": [party.to_json() for party in self.parties],
            "facts": [fact.to_json() for fact in self.facts],
            "communication": [message.to_json() for message in self.communication],
            "evidence": [item.to_json() for item in self.evidence],
            "missing_documents": list(self.missing_documents),
            "disputed": [key.value for key in self.disputed],
            "review": self.review.value,
        }


def read_json(text: str) -> Any:
    """Read JSON and reject an object with a repeated key instead of keeping the last one."""
    return json.loads(text, object_pairs_hook=_object)


def _object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("an object contains a key twice")
    return data


def _fields(data: object, *names: str) -> list[Any]:
    """Return the values in the given order and reject missing and unknown fields."""
    if not isinstance(data, dict):
        raise ValueError("not an object")
    if data.keys() != set(names):
        raise ValueError(f"missing or unknown fields: {sorted(data.keys() ^ set(names))}")
    return [data[name] for name in names]


def _list(data: object, name: str) -> list[Any]:
    if not isinstance(data, list):
        raise ValueError(f"{name} is not a list")
    return data


def _match(pattern: re.Pattern[str], value: object, name: str) -> str:
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(f"missing or invalid {name}: {value!r}")
    return value


def _day(value: object) -> date:
    return date.fromisoformat(_match(_DAY, value, "day"))
