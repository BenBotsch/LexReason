---
id: LX-02-01
title: "L0: BM25 with a rule-based checklist"
epic: LX-02
status: planned
priority: p1
owner: unassigned
depends_on: [LX-01-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-02-01 L0: BM25 with a rule-based checklist

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Build the keyword search that all later steps are compared with, and fix the budget and the metrics before the first result.

## Scope

- Chunking into paragraphs or undivided sections with the stable addresses of the parser
- BM25 with fixed parameters and without a new dependency
- Fixed passage and token budget for all variants
- Neighbouring context after the ranking
- Checklist that reports known, unknown and disputed facts per review point
- Recall@5 and nDCG@10 in the protocol `lex.retrieval@1`
- Study `lex-ret-001` on a fictional law with a report

[ADR-016](../../adr/ADR-016-keyword-baseline.md) contains the details and the values.

## Not in scope

- Questions about real law, which follow in [LX-02-09](LX-02-09-questions-on-the-current-bgb.md)
- Semantic search, stemming and splitting of compounds
- Selection of a version by date
- Checklist entries about real law

The limits of the epic apply as well.

## Acceptance

- [ ] The budget is part of the protocol
- [ ] Neighbouring context is added only after ranking
- [ ] Units never overlap, and their addresses are the ones of the parser
- [ ] The final context never exceeds 5 units and 1000 tokens, and a unit that does not fit is reported
- [ ] The same input gives the same ranking, also with a tie
- [ ] Recall@5 and nDCG@10 match values calculated by hand, and an abstention counts as zero
- [ ] The checklist changes no ranking and draws no legal conclusion
- [ ] The report can be repeated with one command and says that it shows mechanics only

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `chunk_addresses_stable`
- `same_budget`
- `units_do_not_overlap`
- `bm25_matches_hand_calculation`
- `tie_broken_by_address`
- `oversized_unit_reported`
- `context_after_ranking`
- `checklist_keeps_ranking`
- `recall_and_ndcg_by_hand`
- `retrieval_report_is_current`

## Expected artifacts

- `src/lexreason/retrieval.py`
- `src/lexreason/checklist.py`
- `studies/lex_ret_001/`
- `protocols/retrieval/v1/`
- `data/synthetic_examples/retrieval/`
- `reports/retrieval-v1.md` and `reports/retrieval-v1.json`

## Depends on

- [LX-01-02](LX-01-02-source-snapshot.md) Unchanged source snapshots with quarantine

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Planned in detail at the request of the maintainer, who allowed the start before [LX-01-05](LX-01-05-temporal-mini-suite.md) is done. The sizes of the units were counted in the confirmed copies of the BGB and the EGBGB. The folder `plugins/baseline/` of the guide was replaced by the places that the rules of this repository name. The feature stays planned until ADR-016 is accepted. No implementation and no measurement yet.
