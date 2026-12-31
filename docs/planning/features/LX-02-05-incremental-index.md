---
id: LX-02-05
title: "Incremental index rebuild"
epic: LX-02
status: planned
priority: p1
owner: unassigned
depends_on: [LX-02-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-02-05 Incremental index rebuild

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Update only what a source change affects.

## Scope

- Rebuild of affected chunks, embeddings and dependent edges
- Replay of affected regression cases before the switch

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] A parser change recomputes dependent products only
- [ ] The old index can be restored

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `selective_rebuild`
- `index_rollback`

## Expected artifacts

- `docs/architecture/overview.md`

## Depends on

- [LX-02-03](LX-02-03-temporal-and-graph.md) L3 and L4: temporal selection and typed references

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
