r"""Draw what the version selection answers for each contract date, and write the outcomes.

The script runs `select_version` for every day of a period, with the committed case, rule and
source ledgers. The second row adds the two fictional versions that the tests use, because no
reviewed version of a real provision exists yet. The third row also states that the purchase was
not financed, because the selection asks for this fact before it names a version. Run it from the
repository root:

    uv run --with "figurekit @ git+https://github.com/BenBotsch/FigureKit@d3040f8" \
        python docs/readme/figures.py
"""

import json
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from functools import partial
from itertools import groupby
from pathlib import Path

import figkit
import matplotlib.pyplot as plt
from bb_contracts import EvidenceId, Timestamp
from matplotlib.figure import Figure

from lexreason import Case, Fact, FactKey, FactState, ReviewState
from lexreason.gii import CONNECTORS
from lexreason.snapshots import Ledger
from lexreason.transitions import load_rules
from lexreason.versions import Version, select_version

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
PROVISION = "bgb/par-477"
START, END = date(2021, 8, 1), date(2022, 3, 1)
KNOWN_AT = Timestamp(datetime(2027, 1, 1, tzinfo=UTC))


def _inputs() -> tuple[Case, tuple, tuple]:
    text = (ROOT / "data/synthetic_examples/sale-017.json").read_text(encoding="utf-8")
    ledgers = tuple(
        Ledger.load(ROOT / f"data/manifests/sources/{name}.json", connector.source)
        for name, connector in CONNECTORS.items()
    )
    return (
        Case.from_json(json.loads(text)),
        load_rules(ROOT / "data/transitional_rules.json"),
        ledgers,
    )


def _unfinanced(case: Case) -> Case:
    """The case with the added answer that nothing was financed."""
    answer = Fact(FactKey.FINANCED, False, FactState.REPORTED, "answer-10")
    return replace(case, facts=(*case.facts, answer))


def _fictional(ledgers: tuple) -> tuple[Version, ...]:
    """The current and the former version of the tests, with invented evidence."""
    snapshot = next(
        ledger.active_at(KNOWN_AT).id for ledger in ledgers if ledger.source.id == "gii-bgb"
    )
    current = Version(
        id="fictional-current",
        provision=PROVISION,
        jurisdiction="DE",
        valid_from=date(2022, 1, 1),
        valid_to=None,
        known_from=Timestamp(datetime(2026, 12, 31, 21, tzinfo=UTC)),
        known_to=None,
        snapshot=snapshot,
        evidence_ids=frozenset({EvidenceId("fictional-2")}),
        review=ReviewState.REVIEWED,
    )
    former = replace(
        current,
        id="fictional-former",
        valid_from=date(2018, 1, 1),
        valid_to=date(2022, 1, 1),
        evidence_ids=frozenset({EvidenceId("fictional-1")}),
    )
    return current, former


def _dated(case: Case, day: date | None) -> Case:
    state = FactState.UNKNOWN if day is None else FactState.REPORTED
    facts = tuple(
        replace(fact, value=day, state=state) if fact.key is FactKey.CONTRACT_DATE else fact
        for fact in case.facts
    )
    return replace(case, facts=facts)


def measure() -> dict[str, object]:
    """Ask for the version on every day of the period, once for each of the three inputs."""
    case, rules, ledgers = _inputs()
    versions = _fictional(ledgers)
    inputs = {
        "repository": (case, ()),
        "fictional_versions": (case, versions),
        "fictional_versions_not_financed": (_unfinanced(case), versions),
    }

    def outcome(day: date | None, name: str) -> str:
        used_case, used_versions = inputs[name]
        selection = select_version(
            _dated(used_case, day), FactKey.CONTRACT_DATE, PROVISION,
            versions=used_versions, rules=rules, ledgers=ledgers, known_at=KNOWN_AT,
        )  # fmt: skip
        return selection.version_id or str(selection.reason_code)

    days = [START + timedelta(days=offset) for offset in range((END - START).days)]
    rows = {}
    for name in inputs:
        periods = []
        for result, group in groupby(days, key=lambda day: outcome(day, name)):
            matching = list(group)
            periods.append(
                {"from": matching[0].isoformat(), "to": matching[-1].isoformat(), "outcome": result}
            )
        rows[name] = {"unknown_date": outcome(None, name), "periods": periods}
    return {"provision": PROVISION, "known_at": KNOWN_AT.to_json(), "rows": rows}


def draw(results: dict, theme: figkit.Theme) -> Figure:
    """Return one lane per input set, with the outcome of every period of contract dates."""
    figure, axes = plt.subplots(3, 1, figsize=(6.4, 4.1), sharex=True, gridspec_kw={"hspace": 0.55})
    titles = {
        "repository": "Repository data, no reviewed version yet",
        "fictional_versions": "With the two fictional versions of the tests",
        "fictional_versions_not_financed": "With these versions and an unfinanced purchase",
    }
    for axis, (name, row) in zip(axes, results["rows"].items(), strict=True):
        for period in row["periods"]:
            first = date.fromisoformat(period["from"])
            last = date.fromisoformat(period["to"]) + timedelta(days=1)
            selected = period["outcome"].startswith("fictional")
            color = theme.series[0] if selected else theme.muted
            axis.axvspan(first, last, ymin=0.05, ymax=0.95, color=color, alpha=0.16, lw=0)
            axis.axvspan(first, first + timedelta(days=1.5), ymin=0.05, ymax=0.95, color=color)
            middle = first + (last - first) / 2
            asks = period["outcome"].startswith("unknown")
            verb = "selects" if selected else "abstains and asks" if asks else "abstains"
            axis.text(
                middle, 0.66, verb, ha="center", va="center", color=theme.secondary,
                fontsize=theme.type.annotation,
            )  # fmt: skip
            axis.text(
                middle, 0.32, period["outcome"], ha="center", va="center", color=theme.ink,
                fontsize=theme.type.annotation, fontfamily=theme.type.mono,
            )  # fmt: skip
        axis.set_ylim(0, 1)
        axis.set_yticks([])
        for spine in ("left", "right", "top"):
            axis.spines[spine].set_visible(False)
        figkit.title(axis, titles[name], theme)
    ticks = [START, date(2021, 10, 1), date(2022, 1, 1), END]
    axes[-1].set_xlim(START, END)
    axes[-1].set_xticks(ticks, [f"{day.day} {day:%b %Y}" for day in ticks])
    axes[-1].set_xlabel("Contract date", color=theme.secondary, fontsize=theme.type.label)
    return figure


def main() -> None:
    """Write `results.json` and the figure in a light and a dark version."""
    results = measure()
    (OUT / "results.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    figkit.render(OUT, "results", partial(draw, results), outputs=(figkit.SVG,))


if __name__ == "__main__":
    main()
