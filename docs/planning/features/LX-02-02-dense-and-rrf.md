---
id: LX-02-02
title: "L1 and L2: dense search and rank fusion"
epic: LX-02
status: planned
priority: p1
owner: unassigned
depends_on: [LX-02-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-02-02 L1 and L2: dense search and rank fusion

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Test whether semantics help with lay descriptions and what the fusion adds.

## Scope

- BGE-M3 or multilingual-e5, alternatively Qwen3 Embedding
- Reciprocal rank fusion with k = 60 fixed in advance

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Only one component changes per comparison
- [ ] Model revision, licence and digest are recorded

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `rrf_formula`
- `embedding_revision_pinned`

## Expected artifacts

- `plugins/candidate/`
- `comparison.json`

## Depends on

- [LX-02-01](LX-02-01-bm25-baseline.md) L0: BM25 with a rule-based checklist

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
