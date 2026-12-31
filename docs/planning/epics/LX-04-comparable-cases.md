---
id: LX-04
title: "Comparable cases and outcome check"
status: planned
priority: p2
depends_on: [LX-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-04 Comparable cases and outcome check

## Goal

Present comparable decisions with their differences and refuse unsupported probabilities.

## Acceptance

An insufficient cohort blocks any percentage.

## Not in scope

No individual chance of success without a representative population.

## Depends on

- [LX-03](LX-03-interview-and-matrix.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [LX-04-01](../features/LX-04-01-case-similarity.md) | Comparable cases with their three main differences | [LX-03-04](../features/LX-03-04-demo-two-laptop-sales.md), [LX-01-07](../features/LX-01-07-further-source-connectors.md) |
| [LX-04-02](../features/LX-04-02-outcome-definition.md) | Outcome definition and cohort gate | [LX-04-01](../features/LX-04-01-case-similarity.md) |
| [LX-04-03](../features/LX-04-03-calibrated-outcome-models.md) | Calibrated outcome models | [LX-04-02](../features/LX-04-02-outcome-definition.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide.

The [LexReason guide](../../source/LexReason.md) confirms the goal and the acceptance and adds no feature.
