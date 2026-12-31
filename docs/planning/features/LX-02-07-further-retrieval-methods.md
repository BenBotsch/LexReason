---
id: LX-02-07
title: "Further retrieval methods compared one at a time"
epic: LX-02
status: idea
priority: p2
owner: unassigned
depends_on: [LX-02-04, LX-02-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-02-07 Further retrieval methods compared one at a time

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Test whether a further method improves on the retrieval ladder.

## Scope

- SPLADE, ColBERT, MMR, query decomposition, HyDE, iterative search, RAPTOR, Self-RAG, Corrective RAG, LightRAG and HippoRAG as candidates
- Methods from GraphRAGLab are reused where they fit

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Each comparison changes one method only
- [ ] All methods get the same final budget of passages and tokens
- [ ] A generated hypothetical passage is never evidence

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `same_budget_per_method`
- `hypothetical_passage_not_evidence`

## Expected artifacts

- `research/ablations/`

## Depends on

- [LX-02-04](LX-02-04-reranking-and-counterarguments.md) L5: cross-encoder and search for counterarguments
- [LX-02-06](LX-02-06-span-evidence-metric.md) Precision, recall and F1 of evidence spans

## Source

Section 1 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the LexReason guide. No implementation and no measurement yet.
