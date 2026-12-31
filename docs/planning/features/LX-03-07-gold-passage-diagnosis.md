---
id: LX-03-07
title: "Diagnosis with reference, retrieved and irrelevant passages"
epic: LX-03
status: planned
priority: p1
owner: unassigned
depends_on: [LX-03-03, LX-02-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-03-07 Diagnosis with reference, retrieved and irrelevant passages

Epic [LX-03](../epics/LX-03-interview-and-matrix.md) Case interview, element matrix and counterarguments

## Goal

Find out whether the search or the check of the elements limits the quality.

## Scope

- The same generator with reference passages, retrieved passages and deliberately irrelevant passages
- Decision rule: failure with reference passages points to the check of the elements, and a large gap between reference and search points to the retriever

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Only the passages differ between the three runs
- [ ] The diagnosis runs after the configuration is frozen and is never used for selection
- [ ] Results with reference passages are never reported as the quality of the system

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `same_generator`
- `diagnosis_after_freeze`

## Expected artifacts

- `reports/passage-diagnosis.md`

## Depends on

- [LX-03-03](LX-03-03-citation-validation.md) Deterministic citation check
- [LX-02-06](LX-02-06-span-evidence-metric.md) Precision, recall and F1 of evidence spans

## Source

Section 2 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the LexReason guide. No implementation and no measurement yet.
