# LexReason

**Evidence-grounded legal reasoning with adaptive interviews, versioned statutes and reproducible case-level evaluation.**

LexReason examines when the historical state of the law decides a case. It asks for missing facts, selects the version of a norm that applied on the relevant date and shows for each statement which source supports it. When no documented version is available, it abstains.

> **Status.** This repository contains the plan, the format of the case file and a pilot of 20 constructed disputes with three date variants each. It can keep unchanged copies of two federal laws, and the maintainer has confirmed the current version of both. It can select the version of a provision for a date or abstain with a reason, but it contains no reviewed version of a real provision yet. A first transitional rule, reviewed by the maintainer, covers contracts of sale from October to December 2021. A second one, also reviewed by the maintainer, covers contracts from 2022 up to 30 July 2026. A small offline suite compares a keyword search with and without temporal selection on an invented law. A keyword baseline with a fixed budget runs on two other invented laws, and the second run measures how much of the returned text is evidence. A dense search with a pinned model and its fusion with the keyword search run on the same two laws. On a further invented law with several versions, the ladder adds the selection of the version and the exceptions from other sections. All of them test the mechanics only, and nothing has been measured on real law. There is no application. LexReason is a research project and gives no legal advice.

## First demo

Two almost identical fictional laptop sales differ in the date of the contract. The first pass lacks this date. The visitor sees why the system asks for it, which version of the norm it uses afterwards and which points remain open. A switch shows the same case with and without the temporal filter.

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

## Check the pilot

The command needs [uv](https://docs.astral.sh/uv/) and no graphics card or key. It reads all cases and compares the manifest and the split with them.

```sh
uv sync --frozen
uv run python scripts/build_pilot.py --check
```

## Run the mini suite

The command runs both variants offline and compares the result with the committed [report](reports/temporal-v1.md). Without `--check` it writes the report again.

```sh
uv run python -m studies.lex_time_001.report --check
```

## Run the difficult cases

Twelve further cases on an invented law contain contradictory statements, missing sources or instructions inside a document. Each kind has its own result in the [report](reports/robustness-v1.md).

```sh
uv run python -m studies.lex_robust_001.report --check
```

## Run the keyword baseline

The command searches a third invented law with 40 questions and compares the result with the committed [report](reports/retrieval-v1.md). The later steps of the search get the same budget.

```sh
uv run python -m studies.lex_ret_001.report --check
```

The next command measures the same search on a fourth invented law with 24 questions. Its [report](reports/retrieval-v2.md) shows precision, recall and F1 of the returned characters.

```sh
uv run python -m studies.lex_ret_002.report --check
```

## Run the dense search and the fusion

The command compares the keyword search, a dense search and the fusion of both on the same questions. It reads stored vectors and needs no model. The [report](reports/dense-and-rrf-v1.md) states each difference with its interval, and the [model card](MODEL_CARD.md) explains how to repeat the vectors.

```sh
uv run python -m studies.lex_ret_003.report --check
```

## Run the retrieval ladder

The command compares five steps on questions with a date, from the keyword search up to the search with the applicable version and its exceptions. It needs no model either. The [report](reports/retrieval-ladder-v1.md) states each difference between neighbouring steps, the losses and the time per question.

```sh
uv run python -m studies.lex_ret_005.report --check
```

## Keep a copy of a law

The first command retrieves the current file of the German Civil Code from [Gesetze im Internet](https://www.gesetze-im-internet.de/) and never activates it. The second one lists all copies with their identifiers. A person reads a copy with `show` and activates it with `confirm`.

```sh
uv run python scripts/sources.py fetch gii-bgb
uv run python scripts/sources.py status gii-bgb
uv run python scripts/sources.py show gii-bgb <snapshot> bgb/par-477/abs-1/satz-1
```

The command `links` prints the definitions, exceptions and footnotes that the text names explicitly for an address. They are drafts, and references that it cannot resolve are listed as well.

```sh
uv run python scripts/sources.py links gii-bgb <snapshot> bgb/par-311b
```

[ADR-006](docs/adr/ADR-006-source-snapshots.md) explains the states and the addresses, and [ADR-011](docs/adr/ADR-011-passage-links.md) explains the links.

## Limits

The selection of versions has been tested with fictional versions only. [Its limits](research/temporal/limitations.md) are listed separately.

The public product uses predefined fictional files only. It accepts no real mandates and sends nothing automatically. Before any advice in an individual case, [§ 2 RDG](https://www.gesetze-im-internet.de/rdg/__2.html) and [§ 3 RDG](https://www.gesetze-im-internet.de/rdg/__3.html) need an expert review. A disclaimer alone does not settle whether such a service is permitted.

## Documentation

- [Architecture](docs/architecture/overview.md)
- [Experiments](docs/research/experiments.md) and [research register](docs/research/register.md)
- [Data card](DATA_CARD.md) and [model card](MODEL_CARD.md)
- [Backlog](docs/planning/backlog.md) with 4 epics and 32 features
- [Decisions](docs/adr/README.md)
- [All documents](docs/README.md)

Contracts, benchmark rules and the roadmap across all repositories live in [ResearchKit](https://github.com/BenBotsch/ResearchKit).

## Licence

The code is available under the [MIT licence](LICENSE). Datasets, models and papers keep their own terms.
