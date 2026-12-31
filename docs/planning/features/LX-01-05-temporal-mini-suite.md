---
id: LX-01-05
title: "Offline mini suite and first report"
epic: LX-01
status: review
priority: p0
owner: unassigned
depends_on: [LX-01-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-05 Offline mini suite and first report

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Compare a keyword search with and without temporal selection on a fictional law as the first consumer of ResearchKit.

## Scope

- Study `lex-time-001` with the primary metric `applicable_version_accuracy@1`
- CPU suite that runs offline in each pull request
- Report with number of groups, interval, coverage and limits
- Seeds 17, 29 and 43 for variants with a random part, and one run for deterministic variants

## Not in scope

The limits of the epic apply. The comparison of hybrid search on reviewed real versions belongs to [LX-02-03](LX-02-03-temporal-and-graph.md).

## Acceptance

- [ ] The suite runs on published wheels only
- [x] Correct abstention on unsolvable cases is reported separately
- [x] The report states that constructed cases do not prove legal quality

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `mini_suite_offline`
- `abstention_reported`

## Expected artifacts

- `reports/temporal-v1.md`
- `protocols/temporal/v1/metrics.yaml`
- `reports/temporal-v1.json`

## Depends on

- [LX-01-04](LX-01-04-transitional-rules.md) Transitional rules and the first gold case

## Source

[Chapter 3](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/03-data-contracts.md), [chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: The LexReason guide contains a study plan with another identifier, three seeds and other names. Nothing was changed here, see the [extraction](../guide-extraction.md#differences-from-the-guide).
- 2026-12-31: The maintainer decided that the three seeds of the guide apply only to variants with a random part, and that the split of [ADR-004](../../adr/ADR-004-temporal-pilot.md) stays.
- 2026-12-31: The maintainer decided to keep the study identifier `lex-time-001` and the folders `protocols/temporal/v1/` and `data/synthetic_examples/`.
- 2026-12-31: The maintainer limited the feature to mechanics on fictional versions with a simple keyword search, moved the comparison of hybrid search to LX-02-03 and chose a pinned commit of ResearchKit instead of published wheels. The criterion about wheels stays open, and the feature stays in review until they are published.
- 2026-12-31: Implemented as described in [ADR-010](../../adr/ADR-010-fictional-mini-suite.md). The suite has 17 cases in 8 groups with an applicable version and 7 cases in 7 groups without one. The accuracy with equal weight per group is 0.417 for `keyword` and 0.875 for `temporal`. The difference is 0.458 with a 95 percent interval from 0.312 to 0.562. `temporal` abstained with the correct reason in 7 of 7 unsolvable cases and `keyword` in none. The outcome is expected by construction and is no evidence of legal quality. The [report](../../../reports/temporal-v1.md) and its [values](../../../reports/temporal-v1.json) come from `uv run python -m studies.lex_time_001.report`.
- 2026-12-31: Negative findings. The search misses the provision of `suite-08` in both variants. The bench cannot measure the two metrics in one partition and cannot see the reason of an abstention, so the report counts correct abstentions itself. Time, memory and hardware were not measured. The memory limit and cancellation of the definition of done are matters of the bench and were not tested here. The suite was run on Windows only, and the run on Linux follows in CI after a push.
- 2026-12-31: The maintainer accepted [ADR-010](../../adr/ADR-010-fictional-mini-suite.md).
- 2026-12-31: Examined what the open criterion needs. Version 0.1.0 of ResearchKit does not contain the runner, the scorer and the comparison that the suite uses, so it needs version 0.2.0 of `bb-research-contracts` and `bb-research-bench`. The maintainer decided that `bb-research-testkit` stays pinned to a Git commit, because only the tests import it and the suite runs without it. The feature stays in review until version 0.2.0 is published.
