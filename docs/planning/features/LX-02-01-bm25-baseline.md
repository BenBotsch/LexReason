---
id: LX-02-01
title: "L0: BM25 with a rule-based checklist"
epic: LX-02
status: planned
priority: p1
owner: unassigned
depends_on: [LX-01-05]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-02-01 L0: BM25 with a rule-based checklist

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Establish what plain keyword search achieves.

## Scope

- Chunking by article, paragraph, sentence and number
- Recall@5 and nDCG@10
- Fixed passage and token budget for all variants

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The budget is part of the protocol
- [ ] Neighbouring context is added only after ranking

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `chunk_addresses_stable`
- `same_budget`

## Expected artifacts

- `plugins/baseline/`

## Depends on

- [LX-01-05](LX-01-05-temporal-mini-suite.md) Offline mini suite and first report

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
