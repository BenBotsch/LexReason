---
id: LX-03-01
title: "Legal policy for follow-up questions"
epic: LX-03
status: planned
priority: p1
owner: unassigned
depends_on: [RK-04-04, LX-02-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-03-01 Legal policy for follow-up questions

Epic [LX-03](../epics/LX-03-interview-and-matrix.md) Case interview, element matrix and counterarguments

## Goal

Ask for the decisive missing fact first.

## Scope

- Mandatory facts per claim
- Budget of six questions in the first study
- Comparison of a fixed order with adaptive selection

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] A missing contract date is asked for before a version is chosen
- [ ] With a delivery date only, the contract date is asked for before any further evidence of the purchase
- [ ] An unknown answer remains visible in the report

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `asks_contract_date_first`
- `unknown_stays_visible`

## Expected artifacts

- `src/lexreason/domain/policy.py`

## Depends on

- [RK-04-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-04-04-answer-simulator.md) Answer simulator for fair comparison
- [LX-02-03](LX-02-03-temporal-and-graph.md) L3 and L4: temporal selection and typed references

## Source

[Chapter 3](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/03-data-contracts.md), [chapter 5](../../source/05-lexreason.md) of the guide and section 2 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Added the order between the contract date and further evidence from the LexReason guide. LX-01-04 already asks for the contract date and leaves the order of the questions to this feature.
