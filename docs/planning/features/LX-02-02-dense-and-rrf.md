---
id: LX-02-02
title: "L1 and L2: dense search and rank fusion"
epic: LX-02
status: planned
priority: p1
owner: unassigned
depends_on: [LX-02-01]
created_at: 2026-12-31
updated_at: 2027-01-01
---

# LX-02-02 L1 and L2: dense search and rank fusion

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Test whether semantics help with lay descriptions and what the fusion adds.

## Scope

- BGE-M3 in a pinned revision as the step L1, without a comparison of models
- Reciprocal rank fusion of L0 and L1 with k = 60 fixed in advance as the step L2
- Stored vectors of the two fictional laws, so that the studies run offline and without the model
- Studies `lex-ret-003` and `lex-ret-004` with L0, L1 and L2 on the existing questions, with one report
- Model card and record of time and memory of the encoder

[ADR-018](../../adr/ADR-018-dense-search-and-rank-fusion.md) contains the details.

## Not in scope

- Index of the BGB or the EGBGB and questions about real law
- Comparison or fine-tuning of embedding models
- Threshold for an abstention, approximate index, sparse or multi-vector search
- Any change of the budget, the questions, the labels or the protocols

The limits of the epic apply as well.

## Acceptance

- [ ] Only one component changes per comparison, and all variants share the units and the budget
- [ ] Model revision, licence and digest are recorded, and a file with another digest is refused
- [ ] The fused values match values calculated by hand, also for a unit that appears in one ranking only
- [ ] A text without a stored vector, or with a changed content, makes the run fail
- [ ] A text above the limit of the model is refused and not cut
- [ ] The studies run without the model, without network access and without the group `embedding`
- [ ] The vectors can be repeated with one command within the fixed tolerance
- [ ] The report states every difference with its interval, the values by kind of question and the cost of the encoder
- [ ] Existing protocols, data and reports are unchanged
- [ ] The report says that it shows mechanics only and that CI does not repeat the vectors

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `rrf_formula`
- `rrf_tie_and_missing_rank`
- `embedding_revision_pinned`
- `changed_model_file_is_refused`
- `stale_vector_is_refused`
- `long_text_is_refused`
- `dense_ranking_by_hand`
- `variants_share_the_budget`
- `dense_report_is_current`

## Expected artifacts

- `src/lexreason/dense.py`
- `scripts/embed.py`
- `data/manifests/models/bge-m3.json`
- `data/synthetic_examples/embeddings/`
- `studies/lex_ret_003/` and `studies/lex_ret_004/`
- `reports/dense-and-rrf-v1.md` and `reports/dense-and-rrf-v1.json`
- `MODEL_CARD.md`

## Depends on

- [LX-02-01](LX-02-01-bm25-baseline.md) L0: BM25 with a rule-based checklist

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2027-01-01: Planned in detail at the request of the maintainer. Revisions, licences and file sizes of the three models were read from their pages, and the units of the confirmed copies were counted with the three tokenizers. No weights were loaded. The folder `plugins/candidate/` of the guide was replaced by the places that the rules of this repository name, and `comparison.json` became part of the report. The feature stays planned until ADR-018 is accepted. No implementation and no measurement yet.
