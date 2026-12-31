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
- Reference spans as literal quotes for cases that require evidence
- Version 2 of the protocol `lex.retrieval` with the unchanged metrics and budget of version 1
- Study `lex-ret-002` of the keyword baseline on a new fictional law with a report

[ADR-017](../../adr/ADR-017-evidence-spans.md) contains the details.

## Not in scope

- Check of citations, which follows in [LX-03-03](LX-03-03-citation-validation.md)
- Search over several versions of a provision
- Shorter output of the search or a change of its budget
- Questions about real law

The limits of the epic apply as well.

## Acceptance

- [ ] Only cases with a non-empty reference enter the metric
- [ ] A missing output gives recall and F1 of zero and an undefined precision
- [ ] A hit of 300 characters around a reference of 60 characters gives 20% precision, 100% recall and 33.3% F1
- [ ] The same position in another version of the document does not count as a hit
- [ ] A quote that does not occur exactly once in its unit is rejected
- [ ] The report states the number of undefined precisions, the values with neighbours and the best possible values
- [ ] Version 1 of the protocol, its data and its report are unchanged
- [ ] The report can be repeated with one command and says that it shows mechanics only

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `span_union`
- `missing_output`
- `long_hit_precision`
- `wrong_version_no_overlap`
- `ambiguous_quote_is_refused`
- `empty_reference_is_refused`
- `neighbours_are_reported_separately`
- `protocol_keeps_the_first_metrics`
- `span_report_is_current`

## Expected artifacts

- `src/lexreason/spans.py`
- `protocols/retrieval/v2/`
- `studies/lex_ret_002/`
- `data/synthetic_examples/evidence_spans/`
- `reports/retrieval-v2.md` and `reports/retrieval-v2.json`

## Depends on

- [LX-02-01](LX-02-01-bm25-baseline.md) L0: BM25 with a rule-based checklist

## Source

Section 2 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the LexReason guide. No implementation and no measurement yet.
- 2027-01-01: The expected artifact moved to version 2 of the retrieval protocol, because [ADR-016](../../adr/ADR-016-keyword-baseline.md) froze version 1. No implementation and no measurement yet.
- 2027-01-01: Planned in detail at the request of the maintainer. The positions of all sentences were counted in the confirmed copies of the BGB and the EGBGB. The feature stays planned until ADR-017 is accepted. No implementation and no measurement yet.
