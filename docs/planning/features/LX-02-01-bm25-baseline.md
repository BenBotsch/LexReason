---
id: LX-02-01
title: "L0: BM25 with a rule-based checklist"
epic: LX-02
status: done
priority: p1
owner: unassigned
depends_on: [LX-01-02]
created_at: 2026-12-31
updated_at: 2027-01-01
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

- [x] The budget is part of the protocol
- [x] Neighbouring context is added only after ranking
- [x] Units never overlap, and their addresses are the ones of the parser
- [x] The final context never exceeds 5 units and 1000 tokens, and a unit that does not fit is reported
- [x] The same input gives the same ranking, also with a tie
- [x] Recall@5 and nDCG@10 match values calculated by hand, and an abstention counts as zero
- [x] The checklist changes no ranking and draws no legal conclusion
- [x] The report can be repeated with one command and says that it shows mechanics only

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
- 2027-01-01: The maintainer accepted ADR-016. Added the search, the budget, the checklist, the protocol `lex.retrieval@1`, the fictional law `qgb` with 40 questions in 20 groups, the study and its report. The labels were written before the first run and were not changed afterwards.
- 2027-01-01: The study reached a Recall@5 of 0.750 and an nDCG@10 of 0.724 on the fictional law. The groups that avoid the words of their provision reached a Recall@5 of 0.333, which the design explains. Both values describe the mechanics only.
- 2027-01-01: Negative findings. The search abstained on none of the 40 questions, because common words such as articles almost always match. The label of `retrieval-13-2` is arguably incomplete and stays unchanged, as the report explains. The provisions of the fictional law are too short for the token limit to have an effect, so only tests cover it.
- 2027-01-01: The tests named above pass. The definition of done asks for no model card here, because no model exists, and time, memory and hardware are unmeasured. The tests ran on Windows only, and the run on Linux follows in CI after a push.
- 2027-01-01: The units were compared once with the confirmed copies. The BGB has 4981 and the EGBGB 831 units with text, which matches the counts in ADR-016 without the 9 and 55 empty ones. The address of Art. 229 EGBGB is the beginning of the addresses of its sections, but its own text consists only of "(weggefallen)", so no text is covered twice. No question was asked, and nothing was measured on real law.
