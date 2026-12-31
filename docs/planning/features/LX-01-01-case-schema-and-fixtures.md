---
id: LX-01-01
title: "Case schema and constructed cases"
epic: LX-01
status: planned
priority: p0
owner: unassigned
depends_on: [RK-01-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-01 Case schema and constructed cases

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Describe a dispute with facts, their origin and their state.

## Scope

- Case file with parties, roles, consumer status, new goods, contract date, transfer of risk, defect, communication, goals, evidence and missing documents
- Pilot with 20 constructed base cases and three date variants each
- Split by base case with all variants and by family of norm changes

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Contract date and delivery date remain distinct fields
- [ ] A delivery date is not treated as a verified transfer of risk
- [ ] The 60 examples are declared as 20 groups
- [ ] Variants of one family never appear in two partitions

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `dates_remain_distinct`
- `family_split`

## Expected artifacts

- `data/synthetic_examples/`
- `protocols/temporal/v1/splits.json`

## Depends on

- [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) Schema export with valid, invalid and older examples

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
