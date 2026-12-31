---
id: LX-02-04
title: "L5: cross-encoder and search for counterarguments"
epic: LX-02
status: planned
priority: p1
owner: unassigned
depends_on: [LX-02-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-02-04 L5: cross-encoder and search for counterarguments

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Show how completeness and cost change.

## Scope

- Cross-encoder reranking
- Counterargument search measured on its own

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Both additions have separate results
- [ ] The cost per solved case is stated

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `ablation_separate`

## Expected artifacts

- `reports/reranking.md`

## Depends on

- [LX-02-03](LX-02-03-temporal-and-graph.md) L3 and L4: temporal selection and typed references

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
