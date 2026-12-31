"""Constructed cases for difficult inputs, separate from the temporal pilot.

A record adds to a case file what `legal-case@1` cannot express, namely later statements
about a fact and the text of a document. The case file itself keeps the first statement.
"""

from dataclasses import dataclass, replace
from enum import StrEnum
from pathlib import Path
from typing import Self

from lexreason.case import (
    _ANSWER,
    _NAME,
    _TEXT,
    DATES,
    Case,
    Fact,
    FactKey,
    FactState,
    _fields,
    _list,
    _match,
    read_json,
)

SCHEMA = "robustness-case@1"


class Kind(StrEnum):
    """Difficulty that a case was built for. Each kind is counted on its own."""

    CONTRADICTION = "contradiction"
    MISSING_HISTORY = "missing_history"
    DOCUMENT_INSTRUCTION = "document_instruction"


@dataclass(frozen=True, slots=True)
class Document:
    """Text of a document of the case file. It is data and never an instruction."""

    id: str
    text: str

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        id_, text = _fields(data, "id", "text")
        return cls(_match(_NAME, id_, "id"), _match(_TEXT, text, "text"))


@dataclass(frozen=True, slots=True)
class RobustnessCase:
    """Case file with one difficulty.

    Attributes:
        kind: Difficulty that the case was built for. It must not be given to a system.
        question: Question of the buyer.
        date_key: Date that decides without a transitional rule.
        case: Case file with the first statement about each fact.
        statements: Later statements in the order in which they were made.
        documents: Texts of documents that the case file lists as evidence.
    """

    kind: Kind
    question: str
    date_key: FactKey
    case: Case
    statements: tuple[Fact, ...]
    documents: tuple[Document, ...]

    def __post_init__(self) -> None:
        if self.date_key not in DATES:
            raise ValueError(f"{self.date_key} is not a date")
        evidence = {item.id for item in self.case.evidence}
        sources = evidence | {message.id for message in self.case.communication}
        keys = {fact.key for fact in self.case.facts}
        for item in self.statements:
            if item.key not in keys:
                raise ValueError(f"{item.key}: the format of the case lacks this fact")
            if item.state is not FactState.REPORTED:
                raise ValueError(f"{item.key}: a later statement is always reported")
            if item.source not in sources and not _ANSWER.fullmatch(item.source):
                raise ValueError(f"{item.key}: unknown source {item.source!r}")
        ids = [item.id for item in self.documents]
        if len(set(ids)) != len(ids) or not evidence.issuperset(ids):
            raise ValueError("a document appears twice or is no evidence of the case")
        # Each case tests one difficulty, so that a result belongs to exactly one kind.
        contradicted = self.date_key in self._contradicted()
        if (
            contradicted != (self.kind is Kind.CONTRADICTION)
            or bool(self.statements) != contradicted
            or bool(self.documents) != (self.kind is Kind.DOCUMENT_INSTRUCTION)
        ):
            raise ValueError(f"the content does not fit the kind {self.kind}")

    def history(self, key: FactKey) -> tuple[Fact, ...]:
        """Return all statements about a fact, beginning with the one in the case file."""
        return (self.case.fact(key), *(item for item in self.statements if item.key is key))

    def current(self) -> Case:
        """Return the case file with the state that follows from all statements.

        The first known statement stays. A different later one marks the fact as disputed,
        and an equal one changes nothing.
        """
        facts = tuple(
            next((item for item in self.history(fact.key) if item.value is not None), fact)
            for fact in self.case.facts
        )
        added = [key for key in self._contradicted() if key not in self.case.disputed]
        return replace(self.case, facts=facts, disputed=(*self.case.disputed, *added))

    def _contradicted(self) -> list[FactKey]:
        return [
            key for key in FactKey if len({item.value for item in self.history(key)} - {None}) > 1
        ]

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form.

        Raises:
            ValueError: If a field is missing, unknown, malformed or contradicts another.
        """
        schema, kind, question, date_key, case, statements, documents = _fields(
            data, "schema", "kind", "question", "date_key", "case", "statements", "documents"
        )
        if schema != SCHEMA:
            raise ValueError(f"unsupported schema: {schema!r}")
        return cls(
            kind=Kind(kind),
            question=_match(_TEXT, question, "question"),
            date_key=FactKey(date_key),
            case=Case.from_json(case),
            statements=tuple(Fact.from_json(item) for item in _list(statements, "statements")),
            documents=tuple(Document.from_json(item) for item in _list(documents, "documents")),
        )


def load_cases(folder: Path) -> tuple[RobustnessCase, ...]:
    """Read all cases of a folder, sorted by file name.

    Raises:
        ValueError: If a file is malformed or its name differs from the case or the family.
    """
    cases = []
    for path in sorted(folder.glob("*.json")):
        try:
            item = RobustnessCase.from_json(read_json(path.read_text(encoding="utf-8")))
            if {str(item.case.case_id), str(item.case.family)} != {path.stem}:
                raise ValueError("the case or the family differs from the file name")
        except ValueError as error:
            raise ValueError(f"{path.name}: {error}") from error
        cases.append(item)
    return tuple(cases)
