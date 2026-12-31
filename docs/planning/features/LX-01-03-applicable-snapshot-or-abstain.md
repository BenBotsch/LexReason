---
id: LX-01-03
title: "Select the applicable source snapshot or abstain"
epic: LX-01
status: done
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

- [x] Boundary date selects the new half-open interval
- [x] Unknown date triggers a clarification request
- [x] Missing and overlapping versions fail closed
- [x] Contract and delivery dates remain distinct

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
- 2026-12-31: `lexreason.versions` selects one version or names one of six reasons. The input `source_snapshot` is a set of ledgers, so a snapshot that was not active cannot be passed by mistake. [ADR-007](../../adr/ADR-007-version-selection.md) records the new assumptions and waits for the maintainer, as does [ADR-001](../../adr/ADR-001-half-open-validity.md).
- 2026-12-31: Ruff, mypy, 148 tests, the planning check and the check of the pilot passed with the built package on clean copies under Windows with Python 3.12 and 3.13 and under Linux with Python 3.12. The tests noticed all 29 inserted defects, and the control run without a defect passed.
- 2026-12-31: Only `limitations.md` of the expected artifacts exists, in [research/temporal](../../../research/temporal/limitations.md). `predictions.jsonl` and `comparison.json` are open, because version 0.1.0 of `bb-research-bench` contains neither the runner nor the comparison, and because no real provision has a reviewed period of validity. The reference labels announced in [ADR-004](../../adr/ADR-004-temporal-pilot.md) are open for the second reason as well. The accuracy is unmeasured.
- 2026-12-31: The maintainer accepted ADR-001 and ADR-007 and closed the feature. `predictions.jsonl` and `comparison.json` remain open and need the runner, reviewed periods of validity and reference labels.
