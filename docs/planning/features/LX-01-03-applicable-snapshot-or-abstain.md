---
id: LX-01-03
title: "Select the applicable source snapshot or abstain"
epic: LX-01
status: planned
priority: p0
owner: unassigned
depends_on: [LX-01-02, RK-02-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-03 Select the applicable source snapshot or abstain

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Return exactly one applicable version or a reason why none can be named.

## Scope

- Inputs `case_date`, `verified_intervals` and `source_snapshot`
- Outputs `version_id`, `reason_code` and `evidence_ids`
- Half-open validity `[valid_from, valid_to)` and system knowledge `[known_from, known_to)`

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Boundary date selects the new half-open interval
- [ ] Unknown date triggers a clarification request
- [ ] Missing and overlapping versions fail closed
- [ ] Contract and delivery dates remain distinct

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `before_cut`
- `on_cut`
- `unknown_date`
- `missing_source`
- `overlap`

## Expected artifacts

- `predictions.jsonl`
- `comparison.json`
- `limitations.md`

## Depends on

- [LX-01-02](LX-01-02-source-snapshot.md) Unchanged source snapshots with quarantine
- [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) Command line for validate, run and compare

## Source

[Chapter 5](../../source/05-lexreason.md), [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
