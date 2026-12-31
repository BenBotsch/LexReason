---
id: LX-04-02
title: "Outcome definition and cohort gate"
epic: LX-04
status: planned
priority: p2
owner: unassigned
depends_on: [LX-04-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-04-02 Outcome definition and cohort gate

Epic [LX-04](../epics/LX-04-comparable-cases.md) Comparable cases and outcome check

## Goal

Define what would be predicted and block it when data is insufficient.

## Scope

- Exact outcome for one type of action in one cohort
- Disclosure of publication bias and missing out-of-court settlements
- Removal of result passages and later reasons from the inputs

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] An insufficient cohort blocks the percentage
- [ ] The blocked view shows options, required evidence, objections and open facts instead

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `cohort_gate`
- `no_outcome_leakage`

## Expected artifacts

- `protocols/outcome/v1/protocol.yaml`

## Depends on

- [LX-04-01](LX-04-01-case-similarity.md) Comparable cases with their three main differences

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
