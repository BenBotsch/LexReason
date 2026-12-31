---
id: LX-04-03
title: "Calibrated outcome models"
epic: LX-04
status: idea
priority: p2
owner: unassigned
depends_on: [LX-04-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-04-03 Calibrated outcome models

Epic [LX-04](../epics/LX-04-comparable-cases.md) Comparable cases and outcome check

## Goal

Compare simple and strong models if a suitable dataset becomes available.

## Scope

- Logistic regression, CatBoost, hierarchical Bayes and calibrated ensembles
- Split by time and case family

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The study starts only after the cohort gate is passed
- [ ] Calibration is reported next to discrimination

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `split_by_time_and_family`

## Expected artifacts

- `reports/outcome.md`

## Depends on

- [LX-04-02](LX-04-02-outcome-definition.md) Outcome definition and cohort gate

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
