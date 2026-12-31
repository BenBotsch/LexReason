---
id: LX-03
title: "Case interview, element matrix and counterarguments"
status: planned
priority: p1
depends_on: [LX-02, RK-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-03 Case interview, element matrix and counterarguments

## Goal

Turn a case into a review report in which each statement is supported or marked as open.

## Acceptance

Each conclusion is supported by evidence or explicitly open.

## Not in scope

No automatic dispatch of texts and no upload of real files.

## Depends on

- [LX-02](LX-02-retrieval-ladder.md)
- [RK-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/epics/RK-04-interview.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [LX-03-01](../features/LX-03-01-legal-question-policy.md) | Legal policy for follow-up questions | [RK-04-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-04-04-answer-simulator.md), [LX-02-03](../features/LX-02-03-temporal-and-graph.md) |
| [LX-03-02](../features/LX-03-02-element-matrix.md) | Element matrix per claim | [LX-03-01](../features/LX-03-01-legal-question-policy.md) |
| [LX-03-03](../features/LX-03-03-citation-validation.md) | Deterministic citation check | [LX-03-02](../features/LX-03-02-element-matrix.md) |
| [LX-03-04](../features/LX-03-04-demo-two-laptop-sales.md) | Demo with two almost identical laptop sales | [LX-03-03](../features/LX-03-03-citation-validation.md), [LX-03-05](../features/LX-03-05-invalidate-after-correction.md) |
| [LX-03-05](../features/LX-03-05-invalidate-after-correction.md) | Invalidate assessments after a corrected fact | [LX-03-02](../features/LX-03-02-element-matrix.md) |
| [LX-03-06](../features/LX-03-06-case-report-export.md) | Export of the case report | [LX-03-03](../features/LX-03-03-citation-validation.md) |
| [LX-03-07](../features/LX-03-07-gold-passage-diagnosis.md) | Diagnosis with reference, retrieved and irrelevant passages | [LX-03-03](../features/LX-03-03-citation-validation.md), [LX-02-06](../features/LX-02-06-span-evidence-metric.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide.

The [LexReason guide](../../source/LexReason.md) confirms the goal and the acceptance and adds LX-03-05 to LX-03-07.
