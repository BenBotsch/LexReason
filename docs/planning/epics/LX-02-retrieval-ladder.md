---
id: LX-02
title: "Retrieval ladder from L0 to L5"
status: planned
priority: p1
depends_on: [LX-01]
created_at: 2026-12-31
updated_at: 2026-12-31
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
| [LX-02-01](../features/LX-02-01-bm25-baseline.md) | L0: BM25 with a rule-based checklist | [LX-01-05](../features/LX-01-05-temporal-mini-suite.md) |
| [LX-02-02](../features/LX-02-02-dense-and-rrf.md) | L1 and L2: dense search and rank fusion | [LX-02-01](../features/LX-02-01-bm25-baseline.md) |
| [LX-02-03](../features/LX-02-03-temporal-and-graph.md) | L3 and L4: temporal selection and typed references | [LX-02-02](../features/LX-02-02-dense-and-rrf.md) |
| [LX-02-04](../features/LX-02-04-reranking-and-counterarguments.md) | L5: cross-encoder and search for counterarguments | [LX-02-03](../features/LX-02-03-temporal-and-graph.md) |
| [LX-02-05](../features/LX-02-05-incremental-index.md) | Incremental index rebuild | [LX-02-03](../features/LX-02-03-temporal-and-graph.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide.
