---
id: LX-03-02
title: "Element matrix per claim"
epic: LX-03
status: planned
priority: p1
owner: unassigned
depends_on: [LX-03-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-03-02 Element matrix per claim

Epic [LX-03](../epics/LX-03-interview-and-matrix.md) Case interview, element matrix and counterarguments

## Goal

Assign norm location, facts, supporting and opposing evidence to each element.

## Scope

- States fulfilled, not fulfilled, open and disputed
- Rules in Python or Datalog for unambiguous requirements
- Exceptions with traceable priority
- Propositions with text, issue, predicate, state and evidence for and against

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] An element without evidence is open
- [ ] Each exception names its priority
- [ ] An unknown fact leaves the element open
- [ ] A disputed point keeps the evidence of both sides

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `no_evidence_means_open`
- `exception_priority`
- `unknown_stays_open`
- `dispute_preserved`

## Expected artifacts

- `src/lexreason/domain/matrix.py`

## Depends on

- [LX-03-01](LX-03-01-legal-question-policy.md) Legal policy for follow-up questions

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide and sections 2 and 3 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Added the propositions, the open state of unknown facts and the preserved dispute from the LexReason guide.
