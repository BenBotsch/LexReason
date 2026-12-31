---
id: LX-01-05
title: "Offline mini suite and first report"
epic: LX-01
status: planned
priority: p0
owner: unassigned
depends_on: [LX-01-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-05 Offline mini suite and first report

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Compare hybrid search with and without temporal selection as the first consumer of ResearchKit.

## Scope

- Study `lex-time-001` with the primary metric `applicable_version_accuracy@1`
- CPU suite that runs offline in each pull request
- Report with number of groups, interval, coverage and limits

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The suite runs on published wheels only
- [ ] Correct abstention on unsolvable cases is reported separately
- [ ] The report states that constructed cases do not prove legal quality

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `mini_suite_offline`
- `abstention_reported`

## Expected artifacts

- `reports/temporal-v1.md`
- `protocols/temporal/v1/metrics.yaml`

## Depends on

- [LX-01-04](LX-01-04-transitional-rules.md) Transitional rules and the first gold case

## Source

[Chapter 3](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/03-data-contracts.md), [chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
