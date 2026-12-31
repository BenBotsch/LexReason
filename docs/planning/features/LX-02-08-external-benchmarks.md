---
id: LX-02-08
title: "Evaluation on external benchmarks"
epic: LX-02
status: idea
priority: p2
owner: unassigned
depends_on: [LX-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-02-08 Evaluation on external benchmarks

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Check whether results carry over from constructed cases to independent data.

## Scope

- GerDaLIR for German retrieval, BenGER for subsumption and Asking For An Old Friend for temporal errors
- OpenLegalRetrieval-DE strictly by its evaluation terms
- MultiEURLEX, CUAD, ContractNLI and Legal RAG Bench only as separate tasks

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Terms, revision and digest of a dataset are recorded before its first use
- [ ] OpenLegalRetrieval-DE is never used for model selection or prompt optimisation
- [ ] Each task is reported separately, and other legal systems are never presented as proof of quality in German law

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `external_terms_required`
- `evaluation_only_dataset_blocked`

## Expected artifacts

- `data/manifests/`
- `reports/external-benchmarks.md`

## Depends on

- [LX-02-04](LX-02-04-reranking-and-counterarguments.md) L5: cross-encoder and search for counterarguments

## Source

Section 1 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the LexReason guide. No implementation and no measurement yet.
