---
id: LX-03-05
title: "Invalidate assessments after a corrected fact"
epic: LX-03
status: planned
priority: p1
owner: unassigned
depends_on: [LX-03-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-03-05 Invalidate assessments after a corrected fact

Epic [LX-03](../epics/LX-03-interview-and-matrix.md) Case interview, element matrix and counterarguments

## Goal

Prevent a result from surviving the fact on which it was based.

## Scope

- Dependencies from facts through the selected version to elements, conclusions and approvals
- Invalidation of everything that depends on a corrected fact
- Earlier statement and correction both stay in the interview log

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] A corrected contract date invalidates all dependent assessments and approvals
- [ ] Assessments that do not depend on the corrected fact stay valid
- [ ] An invalidated approval has to be given again

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `correction_invalidates_dependents`
- `independent_assessment_kept`
- `approval_revoked`

## Expected artifacts

- `src/lexreason/`

## Depends on

- [LX-03-02](LX-03-02-element-matrix.md) Element matrix per claim

## Source

Section 2 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the LexReason guide. No implementation and no measurement yet.
