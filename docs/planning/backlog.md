# Backlog

This file lists all features of LexReason. The feature files contain scope, acceptance criteria and tests. The first one, [LX-01-01](features/LX-01-01-case-schema-and-fixtures.md), is implemented and waits for the decision on [ADR-004](../adr/ADR-004-temporal-pilot.md) and [ADR-005](../adr/ADR-005-pinned-contracts.md). [LX-01-02](features/LX-01-02-source-snapshot.md) follows.

`ready` means that all dependencies are done. `idea` means that the feature needs a separate decision before it is planned. The order within an epic follows the dependencies. Dependencies between features are binding, those between epics give orientation. The [roadmap](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/roadmap.md) shows the order across all repositories.

## [LX-01](epics/LX-01-applicable-version.md) Norm snapshots and key dates

Select the version of a norm that applies to the case date, or abstain with a reason.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [LX-01-01](features/LX-01-01-case-schema-and-fixtures.md) | Case schema and constructed cases | review | p0 | RK-01-06 |
| [LX-01-02](features/LX-01-02-source-snapshot.md) | Unchanged source snapshots with quarantine | planned | p0 | LX-01-01 |
| [LX-01-03](features/LX-01-03-applicable-snapshot-or-abstain.md) | Select the applicable source snapshot or abstain | planned | p0 | LX-01-02, RK-02-06 |
| [LX-01-04](features/LX-01-04-transitional-rules.md) | Transitional rules and the first gold case | planned | p0 | LX-01-03 |
| [LX-01-05](features/LX-01-05-temporal-mini-suite.md) | Offline mini suite and first report | planned | p0 | LX-01-04 |

## [LX-02](epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

Measure what each additional retrieval step contributes and what it costs.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [LX-02-01](features/LX-02-01-bm25-baseline.md) | L0: BM25 with a rule-based checklist | planned | p1 | LX-01-05 |
| [LX-02-02](features/LX-02-02-dense-and-rrf.md) | L1 and L2: dense search and rank fusion | planned | p1 | LX-02-01 |
| [LX-02-03](features/LX-02-03-temporal-and-graph.md) | L3 and L4: temporal selection and typed references | planned | p1 | LX-02-02 |
| [LX-02-04](features/LX-02-04-reranking-and-counterarguments.md) | L5: cross-encoder and search for counterarguments | planned | p1 | LX-02-03 |
| [LX-02-05](features/LX-02-05-incremental-index.md) | Incremental index rebuild | planned | p1 | LX-02-03 |

## [LX-03](epics/LX-03-interview-and-matrix.md) Case interview, element matrix and counterarguments

Turn a case into a review report in which each statement is supported or marked as open.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [LX-03-01](features/LX-03-01-legal-question-policy.md) | Legal policy for follow-up questions | planned | p1 | RK-04-04, LX-02-03 |
| [LX-03-02](features/LX-03-02-element-matrix.md) | Element matrix per claim | planned | p1 | LX-03-01 |
| [LX-03-03](features/LX-03-03-citation-validation.md) | Deterministic citation check | planned | p1 | LX-03-02 |
| [LX-03-04](features/LX-03-04-demo-two-laptop-sales.md) | Demo with two almost identical laptop sales | planned | p1 | LX-03-03 |

## [LX-04](epics/LX-04-comparable-cases.md) Comparable cases and outcome check

Present comparable decisions with their differences and refuse unsupported probabilities.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [LX-04-01](features/LX-04-01-case-similarity.md) | Comparable cases with their three main differences | planned | p2 | LX-03-04 |
| [LX-04-02](features/LX-04-02-outcome-definition.md) | Outcome definition and cohort gate | planned | p2 | LX-04-01 |
| [LX-04-03](features/LX-04-03-calibrated-outcome-models.md) | Calibrated outcome models | idea | p2 | LX-04-02 |

## Dependencies on other repositories

| Feature | Repository | Title |
|---|---|---|
| [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) | ResearchKit | Schema export with valid, invalid and older examples |
| [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) | ResearchKit | Command line for validate, run and compare |
| [RK-04-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-04-04-answer-simulator.md) | ResearchKit | Answer simulator for fair comparison |
