"""Three ways to hand a difficult case to the strategies of the mini suite.

`separated` is the way of this project. The other two show that the cases can detect an
error. None of them receives the identifier, the family, the kind or the label.
"""

from collections.abc import Callable, Mapping
from datetime import date
from pathlib import Path
from typing import Any

from bb_bench import Abstention, Answer

from lexreason.case import DATES, Case
from lexreason.robustness import RobustnessCase
from studies.lex_time_001.strategy import KeywordNewest, KeywordTemporal

Result = Answer | Abstention


def newest(item: RobustnessCase, law: Path) -> Result:
    """Search with the question and ignore all dates."""
    return KeywordNewest(law).predict(_inputs(item, item.question, item.case), seed=0)


def careless(item: RobustnessCase, law: Path) -> Result:
    """Let the last statement win and search with the texts of the documents as well."""
    question = " ".join([item.question, *(document.text for document in item.documents)])
    data = _inputs(item, question, item.case)
    for statement in item.statements:
        if isinstance(statement.value, date):
            data["facts"][statement.key.value] = statement.value.isoformat()
    return KeywordTemporal(law).predict(data, seed=0)


def separated(item: RobustnessCase, law: Path) -> Result:
    """Keep contradictions as disputed and leave the texts of the documents out."""
    return KeywordTemporal(law).predict(_inputs(item, item.question, item.current()), seed=0)


VARIANTS: Mapping[str, Callable[[RobustnessCase, Path], Result]] = {
    "newest": newest,
    "careless": careless,
    "separated": separated,
}


def _inputs(item: RobustnessCase, question: str, case: Case) -> dict[str, Any]:
    days = {key: case.fact(key).value for key in sorted(DATES)}
    return {
        "question": question,
        "jurisdiction": case.jurisdiction,
        "date_key": item.date_key.value,
        "facts": {
            key.value: day.isoformat() if isinstance(day, date) else None
            for key, day in days.items()
        },
        "disputed": [key.value for key in case.disputed if key in DATES],
    }
