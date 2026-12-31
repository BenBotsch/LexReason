---
id: LX-04-01
title: "Comparable cases with their three main differences"
epic: LX-04
status: planned
priority: p2
owner: unassigned
depends_on: [LX-03-04, LX-01-07]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-04-01 Comparable cases with their three main differences

Epic [LX-04](../epics/LX-04-comparable-cases.md) Comparable cases and outcome check

## Goal

Find similar decisions without hiding what separates them.

## Scope

- Filter by legal system, instance, time and subject
- Combination of text and element similarity

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Each hit lists its three most important differences
- [ ] A decision published later is excluded from historical backtests

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `differences_listed`
- `no_future_decision`

## Expected artifacts

- `src/lexreason/application/similar_cases.py`

## Depends on

- [LX-03-04](LX-03-04-demo-two-laptop-sales.md) Demo with two almost identical laptop sales
- [LX-01-07](LX-01-07-further-source-connectors.md) Connectors for decisions and further official sources

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Added the dependency on LX-01-07, because comparable cases need a source of decisions.
