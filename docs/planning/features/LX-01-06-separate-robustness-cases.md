---
id: LX-01-06
title: "Separate cases for contradictions, missing sources and foreign instructions"
epic: LX-01
status: planned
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

- [ ] Each of the three kinds has its own number of cases and its own result
- [ ] A contradiction never replaces the earlier statement silently
- [ ] The pilot, its split and its digest stay unchanged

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
