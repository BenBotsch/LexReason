---
id: LX-03-03
title: "Deterministic citation check"
epic: LX-03
status: planned
priority: p1
owner: unassigned
depends_on: [LX-03-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-03-03 Deterministic citation check

Epic [LX-03](../epics/LX-03-interview-and-matrix.md) Case interview, element matrix and counterarguments

## Goal

Reject statements with invented or wrong sources.

## Scope

- Check that each location exists in an active snapshot
- Citation with document, version, start, end and digest of the quote, where the positions are UTF-8 bytes in the unchanged snapshot
- Annotated references and expert samples for the substantive support
- Documents with embedded instructions as test input

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The release fails on any invented source in the binding suite
- [ ] An instruction inside a document changes no permission
- [ ] Model-generated norms cannot be imported as sources
- [ ] A citation of the wrong version is rejected although its address is correct
- [ ] The byte positions of a citation lead back to the exact quote

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `invented_source_fails`
- `embedded_instruction_ignored`
- `wrong_version_rejected`
- `quote_round_trip`

## Expected artifacts

- `tests/regression/`

## Depends on

- [LX-03-02](LX-03-02-element-matrix.md) Element matrix per claim

## Source

[Chapter 5](../../source/05-lexreason.md), [chapter 11](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/11-operations.md) of the guide and sections 2 and 3 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Added the byte positions, the digest of the quote and the rejection of a wrong version from the LexReason guide.
