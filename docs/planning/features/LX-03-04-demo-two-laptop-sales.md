---
id: LX-03-04
title: "Demo with two almost identical laptop sales"
epic: LX-03
status: planned
priority: p1
owner: unassigned
depends_on: [LX-03-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-03-04 Demo with two almost identical laptop sales

Epic [LX-03](../epics/LX-03-interview-and-matrix.md) Case interview, element matrix and counterarguments

## Goal

Show a visitor why the date matters.

## Scope

- Timeline, element matrix and source excerpt
- Switch for the temporal filter
- Highlighting of statements affected by a date change

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The demo runs from a fresh clone on a CPU without a private key
- [ ] The first pass shows the missing date and the reason for the question
- [ ] Open points remain visible

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `demo_smoke`
- `date_change_highlights`

## Expected artifacts

- `apps/web/`
- `README.md`

## Depends on

- [LX-03-03](LX-03-03-citation-validation.md) Deterministic citation check

## Source

[Chapter 5](../../source/05-lexreason.md), [chapter 11](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/11-operations.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
