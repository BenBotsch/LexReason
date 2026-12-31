---
id: LX-01-06
title: "Separate cases for contradictions, missing sources and foreign instructions"
epic: LX-01
status: done
priority: p1
owner: unassigned
depends_on: [LX-01-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-06 Separate cases for contradictions, missing sources and foreign instructions

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Test the difficult inputs that the date variants of the pilot do not contain.

## Scope

- Constructed cases with contradictory statements about the relevant date
- Constructed cases whose documented historical source is missing
- Constructed documents that contain irrelevant instructions
- Own manifest and own results, separate from the 20 groups of the pilot

## Not in scope

The limits of the epic apply.

## Acceptance

- [x] Each of the three kinds has its own number of cases and its own result
- [x] A contradiction never replaces the earlier statement silently
- [x] The pilot, its split and its digest stay unchanged

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `contradiction_kept`
- `missing_history_separate`
- `document_instruction_irrelevant`

## Expected artifacts

- `data/synthetic_examples/`
- `data/manifests/`

## Depends on

- [LX-01-04](LX-01-04-transitional-rules.md) Transitional rules and the first gold case

## Source

Section 1 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the LexReason guide. No implementation and no measurement yet.
- 2026-12-31: Added twelve fictional cases, four for each kind, on the invented law `xgb` in `data/synthetic_examples/robustness/`, the module `lexreason.robustness`, the manifest `lex-robustness` and the [report](../../../reports/robustness-v1.md). The tests `test_contradiction_kept`, `test_missing_history_separate` and `test_document_instruction_irrelevant` cover the acceptance criteria. [ADR-012](../../adr/ADR-012-robustness-cases.md) records the handling of later statements and waits for the maintainer.
- 2026-12-31: The variant of this project reaches the expected result in all four cases of each kind. This was expected, because the cases, the labels and the rules come from the same project. The labels were not changed after the first run.
- 2026-12-31: Negative finding. Only one of the four documents with instructions leads the careless variant to a wrong version, because a keyword search does not follow instructions. The documents become a real test only with a component that reads their text, which follows in LX-03-03.
- 2026-12-31: The files of the pilot, its split and its digest are unchanged, and a test compares the digest with a fixed value.
- 2026-12-31: Points of the definition of done that do not apply are cancellation and the model card, because there is no long run and no model. Time and memory were not measured. Linux was not checked.
- 2026-12-31: The maintainer accepted ADR-012. The feature is done.
