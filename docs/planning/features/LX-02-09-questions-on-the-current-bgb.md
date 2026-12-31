---
id: LX-02-09
title: "Reviewed questions on the current BGB"
epic: LX-02
status: idea
priority: p1
owner: unassigned
depends_on: [LX-02-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-02-09 Reviewed questions on the current BGB

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Measure what the keyword search achieves on the current text of the BGB.

## Scope

- Fictional questions with the addresses that answer them, reviewed by a person
- Split into development and test by groups before the first run
- Report that names the digest of the confirmed copy

## Not in scope

- Earlier versions of the BGB
- Publication of the text of the BGB

The limits of the epic apply as well.

## Acceptance

- [ ] No label enters a measurement before its review is recorded
- [ ] The test partition stays unused until the configuration is frozen
- [ ] The report states that CI cannot repeat the run, because the text is not in the repository

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `unreviewed_label_rejected`
- `snapshot_digest_checked`

## Expected artifacts

- `data/labels/`
- `reports/`

## Depends on

- [LX-02-01](LX-02-01-bm25-baseline.md) L0: BM25 with a rule-based checklist

## Source

[ADR-016](../../adr/ADR-016-keyword-baseline.md). The guide asks for Recall@5 and nDCG@10 but names no questions.

## History

- 2026-12-31: Created while LX-02-01 was planned. The feature stays an idea until the maintainer decides who reviews the questions and labels. No implementation and no measurement yet.
