---
id: LX-03-06
title: "Export of the case report"
epic: LX-03
status: planned
priority: p1
owner: unassigned
depends_on: [LX-03-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-03-06 Export of the case report

Epic [LX-03](../epics/LX-03-interview-and-matrix.md) Case interview, element matrix and counterarguments

## Goal

Give each case a compact file that a reader can check. The guide names it as the first release.

## Scope

- Request, relevant events, applicable version, element matrix, counterarguments and missing documents
- Options with goal, prerequisites, missing evidence, caveats and review state
- Separate statements about the legal result, the data quality and the ability to make a forecast

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Each prerequisite of an option can be traced to an element
- [ ] The three statements are never averaged or combined into a chance of success
- [ ] Open points and abstentions appear in the report

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `option_traceable`
- `no_combined_score`
- `open_points_exported`

## Expected artifacts

- `src/lexreason/application/export_report.py`

## Depends on

- [LX-03-03](LX-03-03-citation-validation.md) Deterministic citation check

## Source

Section 2 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the LexReason guide. No implementation and no measurement yet.
