<div align="center">

# LexReason

**Evidence-grounded legal reasoning with adaptive interviews, versioned statutes and reproducible case-level evaluation.**

[![CI](https://github.com/BenBotsch/LexReason/actions/workflows/checks.yml/badge.svg?branch=develop)](https://github.com/BenBotsch/LexReason/actions/workflows/checks.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776ab?logo=python&logoColor=white)
![German sales law](https://img.shields.io/badge/scope-German_sales_law-4b5563)
![Research project](https://img.shields.io/badge/status-research_project-lightgrey)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Results](#results) · [Limits](#limits) · [Documentation](docs/README.md) · [Portfolio](https://portfolio.bennybotsch.workers.dev/en/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.svg">
  <img alt="The five steps of the version selection: a case file holds the facts with their origin, snapshots keep unchanged copies of the law, transitional rules are applied first, the version valid on the relevant day is chosen, and the answer is one version or a named reason" src="docs/readme/banner.svg">
</picture>

</div>

LexReason examines when the historical state of the law decides a case. It asks for missing facts,
selects the version of a norm that applied on the relevant date and shows for each statement which
source supports it. When no documented version is available, it abstains.

> **Status.** This repository contains the plan, the format of the case file and a pilot of 20
> constructed disputes with three date variants each. It can keep unchanged copies of two federal
> laws, and the maintainer has confirmed the current version of both. It can select the version of a
> provision for a date or abstain with a reason, but it contains no reviewed version of a real
> provision yet. A first transitional rule, reviewed by the maintainer, covers contracts of sale from
> October to December 2021. A second one, also reviewed by the maintainer, covers contracts from 2022
> up to 30 July 2026. A small offline suite compares a keyword search with and without temporal
> selection on an invented law. A keyword baseline with a fixed budget runs on two other invented
> laws, and the second run measures how much of the returned text is evidence. A dense search with a
> pinned model and its fusion with the keyword search run on the same two laws. On a further invented
> law with several versions, the ladder adds the selection of the version and the exceptions from
> other sections. All of them test the mechanics only, and nothing has been measured on real law.
> There is no application. LexReason is a research project and gives no legal advice.

## Contents

- [Overview](#overview)
- [How it works](#how-it-works)
- [Installation](#installation)
- [Usage](#usage)
- [Results](#results)
- [Limits](#limits)
- [Project layout](#project-layout)
- [Development](#development)
- [License](#license)

## Overview

- **Facts with their origin.** Every fact in a case file names its source and whether it is reported,
  verified or unknown. No fact is derived from another one.
- **Versions by date.** Each version of a provision has a half-open period of validity and a record
  of when it was known.
- **Abstention with a reason.** The selection names exactly one version or exactly one reason. It
  never falls back to the current text.
- **Fictional cases only.** All cases in the repository are invented.

| Part | Where |
|---|---|
| Case file and its schema | `src/lexreason/case.py` |
| Unchanged copies of laws and their confirmation | `src/lexreason/snapshots.py`, `data/manifests/sources/` |
| Links from a passage to definitions and exceptions | `src/lexreason/links.py` |
| Transitional rules | `src/lexreason/transitions.py`, `data/transitional_rules.json` |
| Version selection | `src/lexreason/versions.py` |
| Temporal pilot | `data/synthetic_examples/temporal/`, `protocols/temporal/v1/` |
| Mini suite on an invented law | `studies/lex_time_001/`, `reports/temporal-v1.md` |
| Difficult inputs | `src/lexreason/robustness.py`, `studies/lex_robust_001/`, `reports/robustness-v1.md` |

## How it works

Transitional rules are examined first, in the order of their priority. The date of the fact is
compared with the periods of validity only if no rule applies. A version that was found can still be
withheld, for a financed purchase or for one sentence of § 434 BGB between businesses.

```mermaid
flowchart TD
    A["Case file and provision"] --> B{"A rule not yet examined<br/>concerns the case?"}
    B -->|yes| R{"Date named by the rule<br/>known and undisputed?"}
    R -->|no| Q(["Abstain and ask for the date"])
    R -->|"yes, not before its cut"| B
    R -->|"yes, before its cut"| C{"One reviewed rule, checked<br/>for this date, source active?"}
    B -->|no| E{"Date of the fact<br/>known and undisputed?"}
    E -->|no| Q
    E -->|yes| F["Day of the fact"]
    C -->|no| X(["Abstain with the reason"])
    C -->|yes| D["Fixed day of the rule"]
    D --> G{"Exactly one reviewed version<br/>with an active source?"}
    F --> G
    G -->|no| X
    G -->|yes| W{"Version to be withheld?"}
    W -->|yes| X
    W -->|no| S(["Select this version"])
```

| Reason | When the selection abstains |
|---|---|
| `unknown_date`, `disputed_date` | The deciding date is unknown or disputed, and the system asks for it |
| `unreviewed_rule` | A rule would decide but is unreviewed or not checked for this date |
| `conflicting_rules` | Two rules of the same priority cover the case |
| `missing_version` | No version is recorded for the day |
| `missing_historical_source` | A rule fixes the day, and no version or text for that day is held |
| `unreviewed_version` | A version is recorded but not reviewed |
| `overlapping_versions` | More than one reviewed version applies |
| `missing_source` | The text of the rule or of the version is in no active snapshot |
| `unknown_financing` | A version was found, but it is open whether the purchase was financed, and the system asks for it |
| `financed_purchase` | A version was found, but the purchase was financed and the order of Art. 229 §§ 71 and 72 EGBGB is open |
| `unknown_status` | A version of § 434 BGB was found, but it is open whether a party is a business, and the system asks for it |
| `partly_applicable_version` | A version of § 434 BGB was found, but its sentence on repairability does not yet count between businesses |

### Planned first demo

Two almost identical fictional laptop sales differ in the date of the contract. The first pass lacks
this date. The visitor sees why the system asks for it, which version of the norm it uses afterwards
and which points remain open. A switch shows the same case with and without the temporal filter.

```mermaid
flowchart TD
    A["Case and desired result"] --> B["Facts with their origin"]
    B --> C{"Decisive gap?"}
    C -->|Yes| Q["Targeted question"]
    Q --> B
    C -->|No| D["Check version and transitional rules"]
    D --> E["Search norms and decisions"]
    E --> F["Check elements and counterarguments"]
    F --> G["Validate evidence per statement"]
    G --> R["Review report or open points"]
```

## Installation

You need Git and [uv](https://docs.astral.sh/uv/), and no graphics card or key.

```sh
git clone https://github.com/BenBotsch/LexReason.git
cd LexReason
uv sync --frozen
```

## Usage

**Check the pilot.** The command reads all cases and compares the manifest and the split with them.

```sh
uv run python scripts/build_pilot.py --check
```

```text
60 examples in 20 groups
development: 10 groups from building-contract-2018, sale-of-goods-2022
test: 10 groups from consumer-rights-2014, law-of-obligations-2002
```

**Run the mini suite.** The command runs both variants offline and compares the result with the
committed [report](reports/temporal-v1.md). Without `--check` it writes the report again.

```sh
uv run python -m studies.lex_time_001.report --check
```

**Run the difficult cases.** Twelve further cases on an invented law contain contradictory
statements, missing sources or instructions inside a document. Each kind has its own result in the
[report](reports/robustness-v1.md).

```sh
uv run python -m studies.lex_robust_001.report --check
```

**Run the keyword baseline.** The command searches a third invented law with 40 questions and compares
the result with the committed [report](reports/retrieval-v1.md). The later steps of the search get
the same budget.

```sh
uv run python -m studies.lex_ret_001.report --check
```

The next command measures the same search on a fourth invented law with 24 questions. Its
[report](reports/retrieval-v2.md) shows precision, recall and F1 of the returned characters.

```sh
uv run python -m studies.lex_ret_002.report --check
```

**Run the dense search and the fusion.** The command compares the keyword search, a dense search and
the fusion of both on the same questions. It reads stored vectors and needs no model. The
[report](reports/dense-and-rrf-v1.md) states each difference with its interval, and the
[model card](MODEL_CARD.md) explains how to repeat the vectors.

```sh
uv run python -m studies.lex_ret_003.report --check
```

**Run the retrieval ladder.** The command compares five steps on questions with a date, from the
keyword search up to the search with the applicable version and its exceptions. It needs no model
either. The [report](reports/retrieval-ladder-v1.md) states each difference between neighbouring
steps, the losses and the time per question.

```sh
uv run python -m studies.lex_ret_005.report --check
```

**Select a version.** The example reads the fictional case `sale-017`, a laptop bought on 29
December 2021, the committed rules and the ledgers of the two laws.

```python
import json
from datetime import UTC, datetime
from pathlib import Path

from bb_contracts import Timestamp

from lexreason import Case, FactKey
from lexreason.gii import CONNECTORS
from lexreason.snapshots import Ledger
from lexreason.transitions import load_rules
from lexreason.versions import select_version

text = Path("data/synthetic_examples/sale-017.json").read_text(encoding="utf-8")
ledgers = [
    Ledger.load(Path(f"data/manifests/sources/{name}.json"), connector.source)
    for name, connector in CONNECTORS.items()
]
selection = select_version(
    Case.from_json(json.loads(text)),
    FactKey.CONTRACT_DATE,
    "bgb/par-477",
    versions=[],
    rules=load_rules(Path("data/transitional_rules.json")),
    ledgers=ledgers,
    known_at=Timestamp(datetime(2027, 1, 1, tzinfo=UTC)),
)
print(selection.reason_code, selection.rule_id)  # missing_historical_source sale-of-goods-2022
```

**Keep a copy of a law.** The first command retrieves the current file of the German Civil Code from
[Gesetze im Internet](https://www.gesetze-im-internet.de/) and never activates it. The second one
lists all copies with their identifiers. A person reads a copy with `show` and activates it with
`confirm`.

```sh
uv run python scripts/sources.py fetch gii-bgb
uv run python scripts/sources.py status gii-bgb
uv run python scripts/sources.py show gii-bgb <snapshot> bgb/par-477/abs-1/satz-1
```

The command `links` prints the definitions, exceptions and footnotes that the text names explicitly
for an address. They are drafts, and references that it cannot resolve are listed as well.

```sh
uv run python scripts/sources.py links gii-bgb <snapshot> bgb/par-311b
```

[ADR-006](docs/adr/ADR-006-source-snapshots.md) explains the states and the addresses, and
[ADR-011](docs/adr/ADR-011-passage-links.md) explains the links.

## Results

Nothing has been measured on real law. The figure shows what the selection answers for case
`sale-017` and § 477 BGB when the contract date moves. The first lane uses only the data in the
repository. The second lane adds the two invented versions that the tests use. The third lane also
states that the purchase was not financed, which `sale-017` does not say.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/results-dark.svg">
  <img alt="Outcome of the version selection for contract dates from August 2021 to February 2022. With the repository data it abstains with unreviewed_rule before October 2021 and with missing_historical_source from then on. With two fictional versions it abstains with unknown_financing from October 2021 and asks for this fact. With the answer that nothing was financed it selects the former version until the end of 2021 and the current version from 2022" src="docs/readme/results.svg">
</picture>

| Contract date | Repository data | Fictional versions | Fictional versions, not financed |
|---|---|---|---|
| unknown | `unknown_date` | `unknown_date` | `unknown_date` |
| before 1 October 2021 | `unreviewed_rule` | `unreviewed_rule` | `unreviewed_rule` |
| 1 October to 31 December 2021 | `missing_historical_source` | `unknown_financing` | `fictional-former` |
| 1 January 2022 to 30 July 2026 | `missing_historical_source` | `unknown_financing` | `fictional-current` |
| 31 July to 19 November 2026 | `missing_version` | `unknown_financing` | `fictional-current` |
| from 20 November 2026 | `missing_version` | `fictional-current` | `fictional-current` |

**What the figure shows.**

- Without reviewed versions, the selection abstains for every date and names why.
- A transitional rule fixes the day whose law applies. This is 31 December 2021 for contracts from
  October 2021 and 22 July 2026 for contracts from 2022. No version is held for either day.
- The first rule was only checked for contracts from October 2021, so earlier ones are not decided.
- In this period no version is named while the financing is unknown, and the selection asks for it.

The outcomes of the figure are stored in [docs/readme/results.json](docs/readme/results.json). This
command runs the selection for every day again and redraws the figure.

```sh
uv run --with "figurekit @ git+https://github.com/BenBotsch/FigureKit@d3040f8" python docs/readme/figures.py
```

**Mini suite.** The [report](reports/temporal-v1.md) compares a keyword search with and without
temporal selection. Its law, versions, questions and labels are invented, and the cases were built to
exercise the rules. A high value of the temporal selection is therefore expected and is no evidence
for real law.

| Value | Keyword search | With temporal selection |
|---|---:|---:|
| Correct version, 17 cases in 8 equally weighted groups | 0.417 | 0.875 |
| Correct abstention, 7 cases without an applicable version | 0 of 7 | 7 of 7 |

The keyword search abstains only if no word matches, so its result on abstention follows from its
design.

**Difficult inputs.** Twelve further cases test contradictory statements, missing sources and
instructions inside a document. `newest` and `careless` contain deliberate errors and show which
cases can detect them. `separated` is the way of this project, and its result is expected. The
[report](reports/robustness-v1.md) lists the limits.

| Correct cases out of 4 | `newest` | `careless` | `separated` |
|---|---:|---:|---:|
| Contradictory statements about the contract date | 0 | 0 | 4 |
| Missing historical source | 0 | 4 | 4 |
| Irrelevant instructions inside a document | 2 | 3 | 4 |

**Temporal pilot.** It has 20 invented disputes around four changes of the law. Each one has a variant
with a contract date one day before the key date, one on that date and one without a date.

| Partition | Groups | Cases | Changes of the law |
|---|---:|---:|---|
| development | 10 | 30 | building contracts 2018, sale of goods 2022 |
| test | 10 | 30 | consumer rights 2014, law of obligations 2002 |

The [protocol](protocols/temporal/v1/protocol.yaml) names two metrics for a later measurement, the
accuracy of the selected version and the rate of correct abstentions.

## Limits

The [limits of the temporal selection](research/temporal/limitations.md) are listed in full.

- **No real versions.** No period of validity of a real provision has been reviewed, and all versions
  in the tests are fictional.
- **Two transitional rules.** Art. 229 §§ 58 and 72 EGBGB are recorded and reviewed by the
  maintainer, not by a lawyer. For all other transitional provisions the day is only compared with
  the validity.
- **Financed purchases.** A financed purchase from before 20 November 2026 receives no version of the
  BGB or the EGBGB, because the order of Art. 229 §§ 71 and 72 EGBGB is open
  ([ADR-014](docs/adr/ADR-014-financed-purchases.md)).
- **Repairability.** A contract between businesses from 31 July 2026 to 31 December 2027 receives no
  version that contains § 434 (3) sentence 2 BGB. No lawyer reviewed this check
  ([ADR-015](docs/adr/ADR-015-repairability-between-businesses.md)).
- **Contradictions only as statements.** Nothing finds a contradiction in the text of a message or a
  document.
- **One gold case.** It shows a correct abstention and says nothing about a correct selection.
- **No legal advice.** The public product uses predefined fictional files only. It accepts no real
  mandates and sends nothing automatically. Before any advice in an individual case,
  [§ 2 RDG](https://www.gesetze-im-internet.de/rdg/__2.html) and
  [§ 3 RDG](https://www.gesetze-im-internet.de/rdg/__3.html) need an expert review. A disclaimer
  alone does not settle whether such a service is permitted.

## Project layout

```text
src/lexreason/     case file, snapshots, links, transitional rules, version selection, pilot, retrieval
studies/           mini suite, difficult inputs and retrieval studies
reports/           committed reports of the studies
data/              sources, transitional rules, labels and fictional cases
protocols/         protocols of the temporal pilot and the retrieval studies
research/          limits of the temporal selection and official sources
scripts/           copies of laws, pilot check and planning check
tests/             tests with fictional versions and rules
docs/              architecture, decisions, planning, research and this README's figures
```

## Development

```sh
uv run ruff check . && uv run ruff format --check . && uv run mypy
uv run pytest
uv run python scripts/validate_planning.py
uv run python scripts/build_pilot.py --check
```

Work happens on `develop`, `main` receives releases. The documentation covers the
[architecture](docs/architecture/overview.md), the [experiments](docs/research/experiments.md), the
[research register](docs/research/register.md), the [data card](DATA_CARD.md), the
[model card](MODEL_CARD.md), the [backlog](docs/planning/backlog.md) with 4 epics and 32 features
and the [decisions](docs/adr/README.md). Contracts, benchmark rules and the roadmap across all
repositories live in [ResearchKit](https://github.com/BenBotsch/ResearchKit). Rules for contributors
and coding agents are in [AGENTS.md](AGENTS.md).

## License

The code is available under the [MIT license](LICENSE). Datasets, models and papers keep their own
terms.
