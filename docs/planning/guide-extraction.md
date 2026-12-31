# Extraction of the LexReason guide

The [LexReason guide](../source/LexReason.md) of 31 December 2026 is archived unchanged. Its leading question is how often the search finds the right norm in the wrong version. This page shows where each part of it is used. Section 1 has the same text as the [excerpt](../source/05-lexreason.md) from which the first planning was made. The general parts of sections 3 to 7 repeat chapters that ResearchKit maintains, so they are linked here and not copied.

## Epics

| Epic | Requires | Deliverable | Acceptance in the guide | Result |
|---|---|---|---|---|
| [LX-01](epics/LX-01-applicable-version.md) | RK-02 | Norm snapshot and key dates | Before, on and after the key date, unknown date and missing snapshot are covered | Unchanged, LX-01-06 to LX-01-08 added |
| [LX-02](epics/LX-02-retrieval-ladder.md) | LX-01 | BM25, RRF, temporal filter and graph | L0 to L4 on identical families with visible additional cost | Unchanged, LX-02-06 to LX-02-08 added |
| [LX-03](epics/LX-03-interview-and-matrix.md) | LX-02, RK-04 | Case interview, element matrix and counterarguments | Each conclusion is supported or explicitly open | Unchanged, LX-03-05 to LX-03-07 added |
| [LX-04](epics/LX-04-comparable-cases.md) | LX-03 | Comparable cases and outcome check | An insufficient cohort blocks a percentage | Unchanged, dependency on LX-01-07 added |

RK-01 covers the shared manifest and the result contracts, RK-02 the offline runner with paired evaluation and RK-04 the shared interview logic. The guide asks for local test doubles until these parts are released.

## Features and backlog entries

The guide names one issue explicitly. All other entries are derived from its text.

| Feature | Part of the guide | Change |
|---|---|---|
| [LX-01-01](features/LX-01-01-case-schema-and-fixtures.md) | 1, case file and pilot | none, done |
| [LX-01-02](features/LX-01-02-source-snapshot.md) | 1, source pipeline, steps 1 to 3 | none, done for one source and without links between passages |
| [LX-01-03](features/LX-01-03-applicable-snapshot-or-abstain.md) | 1, time model, 2, reference test, 7, first issue | none, done |
| [LX-01-04](features/LX-01-04-transitional-rules.md) | 1, first gold case, 2, decision path and TransitionRule | scope, acceptance and tests extended, done |
| [LX-01-05](features/LX-01-05-temporal-mini-suite.md) | 1, pilot, 4, study plan | rule for seeds added |
| [LX-01-06](features/LX-01-06-separate-robustness-cases.md) | 1, acceptance, separate tests | new |
| [LX-01-07](features/LX-01-07-further-source-connectors.md) | 1, source pipeline, step 1 | new |
| [LX-01-08](features/LX-01-08-passage-links.md) | 1, source pipeline, step 3 | new, done |
| [LX-02-01](features/LX-02-01-bm25-baseline.md) | 1, L0 | none |
| [LX-02-02](features/LX-02-02-dense-and-rrf.md) | 1, L1 and L2 | none |
| [LX-02-03](features/LX-02-03-temporal-and-graph.md) | 1, L3, L4 and graph | none |
| [LX-02-04](features/LX-02-04-reranking-and-counterarguments.md) | 1, L5 | none |
| [LX-02-05](features/LX-02-05-incremental-index.md) | 1, source pipeline, step 6 | none |
| [LX-02-06](features/LX-02-06-span-evidence-metric.md) | 2, evidence spans | new |
| [LX-02-07](features/LX-02-07-further-retrieval-methods.md) | 1, further retrieval methods | new |
| [LX-02-08](features/LX-02-08-external-benchmarks.md) | 1, benchmarks | new |
| [LX-03-01](features/LX-03-01-legal-question-policy.md) | 1, case intake, 2, decision path, 4, adaptive interviews | acceptance extended |
| [LX-03-02](features/LX-03-02-element-matrix.md) | 1, subsumption, 2, Proposition, 3, `RuleEngine` | scope, acceptance and tests extended |
| [LX-03-03](features/LX-03-03-citation-validation.md) | 1, acceptance, 2, Citation, 3, `ClaimVerifier` | scope, acceptance and tests extended |
| [LX-03-04](features/LX-03-04-demo-two-laptop-sales.md) | 1, first demo, 3, user interface | scope and dependency extended |
| [LX-03-05](features/LX-03-05-invalidate-after-correction.md) | 2, decision path | new |
| [LX-03-06](features/LX-03-06-case-report-export.md) | 2, first release and Option | new |
| [LX-03-07](features/LX-03-07-gold-passage-diagnosis.md) | 2, cross-check with reference passages | new |
| [LX-04-01](features/LX-04-01-case-similarity.md) | 1, comparable cases | dependency extended |
| [LX-04-02](features/LX-04-02-outcome-definition.md) | 1, chances of success | none |
| [LX-04-03](features/LX-04-03-calibrated-outcome-models.md) | 1, chances of success | none |

The API, the MCP server and the shared comparison view of section 4 are features of ResearchKit and not of this repository.

## All sections

| Section | Content | Place |
|---|---|---|
| 1 | Case intake, source pipeline, reasoning, comparable cases | [architecture](../architecture/overview.md) |
| 1 | Variants L0 to L5, gold case, pilot, metrics, benchmarks | [experiments](../research/experiments.md) |
| 1 | Limits of the public product, RDG | [ADR-003](../adr/ADR-003-fictional-cases-only.md), [register](../research/register.md) |
| 2 | Decision path and domain objects | [architecture](../architecture/overview.md) |
| 2 | Evidence spans and diagnosis | [experiments](../research/experiments.md) |
| 2 | Reference test of the time logic | `src/lexreason/versions.py`, [ADR-001](../adr/ADR-001-half-open-validity.md), [ADR-007](../adr/ADR-007-version-selection.md) |
| 3 | Boundaries, modules, layout | [architecture](../architecture/overview.md) |
| 3 | Packages, entry points and design patterns | [ResearchKit, architecture](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/overview.md), [ResearchKit, packaging](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/packaging-and-release.md) |
| 4 | Data model, metric format, operations, run states | [ResearchKit, data contracts](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/data-contracts.md) |
| 4 | Study plan | [experiments](../research/experiments.md) |
| 4 | Adaptive interviews | [ResearchKit, adaptive interviews](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/adaptive-interviews.md) |
| 4 | Tables for a local experiment | [ResearchKit, local store](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/local-store.sql) |
| 5 | Fair comparison, statistics, update decision, new methods | [ResearchKit, benchmarks](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/benchmarking.md) |
| 5 | Unit of comparison for LexReason | [experiments](../research/experiments.md) |
| 5 | Register and updates | [ResearchKit, register process](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/research/register-process.md) |
| 6 | Profiles, threat model, CI/CD, observability, recovery | [ResearchKit, operations and security](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/operations-and-security.md) |
| 7 | Epics and first issue | This page and the [backlog](backlog.md) |
| 7 | Instructions for coding agents | [AGENTS.md](../../AGENTS.md) |
| 7 | Definition of done | [Definition of done](definition-of-done.md) |
| 7 | Release report | [Report template](../research/report-template.md) |

## Differences from the guide

The current planning and the accepted decisions were kept. On 31 December 2026 the maintainer decided on the seeds, the split and the names. The reason codes follow from the accepted ADR-007 and ADR-008. The names of the study and the folders in this repository stay. No point is open.

| Topic | LexReason guide | Repository | Feature |
|---|---|---|---|
| Unknown date, settled | `clarify_date` | `unknown_date` in ADR-007 | [LX-01-04](features/LX-01-04-transitional-rules.md) |
| No version found, settled | `missing_historical_source` | `missing_version` or `missing_source` in ADR-007, and `missing_historical_source` in ADR-008 if a transitional rule leads to a missing earlier text | [LX-01-04](features/LX-01-04-transitional-rules.md) |
| Several versions, settled | `review_overlap` | `overlapping_versions` in ADR-007 | [LX-01-04](features/LX-01-04-transitional-rules.md) |
| Study, decided | `lx-pilot-001` | `lex-time-001` | [LX-01-05](features/LX-01-05-temporal-mini-suite.md) |
| Seeds, decided | 17, 29 and 43 | The three seeds apply only to variants with a random part | [LX-01-05](features/LX-01-05-temporal-mini-suite.md) |
| Split, decided | `case_family@1`, grouped by case family | `norm-change-holdout@1` of ADR-004 stays | [LX-01-05](features/LX-01-05-temporal-mini-suite.md) |
| Protocol folder, decided | `protocols/lex.temporal/v1/` | `protocols/temporal/v1/` | [LX-01-05](features/LX-01-05-temporal-mini-suite.md) |
| Fixtures, decided | `data/fixtures/` | `data/synthetic_examples/` | [LX-01-05](features/LX-01-05-temporal-mini-suite.md) |
| Backlog folder | `docs/backlog/` | `docs/planning/` | no action proposed |
| Issue LX-01-01 | Resolve historical statute versions with explicit abstention, module `case_intake`, high priority | This content is LX-01-03, and LX-01-01 is the case schema. Existing IDs never change | no action proposed |

The tests of the proposed issue are `missing_date`, `before_boundary` and `overlapping_versions`. LX-01-03 covers them as `unknown_date`, `before_cut` and `overlap`. The requested evidence is a test report, a manifest of the fixtures and a description of the limits.

The guide measures evidence spans in characters and stores citations as UTF-8 byte positions. LX-02-06 and LX-03-03 keep both units, so an implementation has to convert between them.
