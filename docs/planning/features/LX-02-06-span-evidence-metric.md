---
id: LX-02-06
title: "Precision, recall and F1 of evidence spans"
epic: LX-02
status: planned
priority: p1
owner: unassigned
depends_on: [LX-02-01]
created_at: 2026-12-31
updated_at: 2027-01-01
---

# LX-02-06 Precision, recall and F1 of evidence spans

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Measure whether the search returns the exact passage and not only the right document.

## Scope

- Union of all marked character intervals per document version
- Precision, recall and F1 as defined in the [experiments](../../research/experiments.md#evidence-spans)
- Reference spans for cases that require evidence

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Only cases with a non-empty reference enter the metric
- [ ] A missing output gives recall and F1 of zero and an undefined precision
- [ ] A hit of 300 characters around a reference of 60 characters gives 20% precision, 100% recall and 33.3% F1
- [ ] The same position in another version of the document does not count as a hit

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `span_union`
- `missing_output`
- `long_hit_precision`
- `wrong_version_no_overlap`

## Expected artifacts

- `protocols/retrieval/v2/metrics.yaml`

## Depends on

- [LX-02-01](LX-02-01-bm25-baseline.md) L0: BM25 with a rule-based checklist

## Source

Section 2 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the LexReason guide. No implementation and no measurement yet.
- 2027-01-01: The expected artifact moved to version 2 of the retrieval protocol, because [ADR-016](../../adr/ADR-016-keyword-baseline.md) froze version 1. No implementation and no measurement yet.
