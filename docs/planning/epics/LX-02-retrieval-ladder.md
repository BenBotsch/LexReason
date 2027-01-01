---
id: LX-02
title: "Retrieval ladder from L0 to L5"
status: planned
priority: p1
depends_on: [LX-01]
created_at: 2026-12-31
updated_at: 2027-01-01
---

# LX-02 Retrieval ladder from L0 to L5

## Goal

Measure what each additional retrieval step contributes and what it costs.

## Acceptance

L0 to L4 run on identical case families and their additional costs are visible.

## Not in scope

A generated hypothetical passage is never evidence.

## Depends on

- [LX-01](LX-01-applicable-version.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [LX-02-01](../features/LX-02-01-bm25-baseline.md) | L0: BM25 with a rule-based checklist | [LX-01-02](../features/LX-01-02-source-snapshot.md) |
| [LX-02-02](../features/LX-02-02-dense-and-rrf.md) | L1 and L2: dense search and rank fusion | [LX-02-01](../features/LX-02-01-bm25-baseline.md) |
| [LX-02-03](../features/LX-02-03-temporal-and-graph.md) | L3 and L4: temporal selection and typed references | [LX-02-02](../features/LX-02-02-dense-and-rrf.md) |
| [LX-02-04](../features/LX-02-04-reranking-and-counterarguments.md) | L5: cross-encoder and search for counterarguments | [LX-02-03](../features/LX-02-03-temporal-and-graph.md) |
| [LX-02-05](../features/LX-02-05-incremental-index.md) | Incremental index rebuild | [LX-02-03](../features/LX-02-03-temporal-and-graph.md) |
| [LX-02-06](../features/LX-02-06-span-evidence-metric.md) | Precision, recall and F1 of evidence spans | [LX-02-01](../features/LX-02-01-bm25-baseline.md) |
| [LX-02-07](../features/LX-02-07-further-retrieval-methods.md) | Further retrieval methods compared one at a time | [LX-02-04](../features/LX-02-04-reranking-and-counterarguments.md), [LX-02-06](../features/LX-02-06-span-evidence-metric.md) |
| [LX-02-08](../features/LX-02-08-external-benchmarks.md) | Evaluation on external benchmarks | [LX-02-04](../features/LX-02-04-reranking-and-counterarguments.md) |
| [LX-02-09](../features/LX-02-09-questions-on-the-current-bgb.md) | Reviewed questions on the current BGB | [LX-02-01](../features/LX-02-01-bm25-baseline.md) |
| [LX-02-10](../features/LX-02-10-ladder-on-real-versions.md) | L0 to L4 on reviewed versions of real provisions | [LX-02-03](../features/LX-02-03-temporal-and-graph.md), [LX-02-09](../features/LX-02-09-questions-on-the-current-bgb.md), [LX-01-10](../features/LX-01-10-federal-law-gazette.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide.

The [LexReason guide](../../source/LexReason.md) confirms the goal and the acceptance and adds LX-02-06 to LX-02-08. LX-02-09 was added while LX-02-01 was planned, and LX-02-10 while LX-02-03 was planned.
