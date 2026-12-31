---
id: LX-02-03
title: "L3 and L4: temporal selection and typed references"
epic: LX-02
status: planned
priority: p1
owner: unassigned
depends_on: [LX-02-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-02-03 L3 and L4: temporal selection and typed references

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Measure the reduction of wrong versions and the value of exceptions spread over several norms.

## Scope

- Comparison of hybrid search with and without temporal selection on reviewed versions of real provisions
- Node types norm, version, element, exception, decision, claim and evidence
- Edges AMENDS, REQUIRES, EXCEPTS, CITES, SUPPORTS and CONTRADICTS with location and review status
- At most two edges per expansion

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Extracted relations become hard rules only after review
- [ ] L0 to L4 are reported on the same families with latency and cost

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `unreviewed_edge_ignored`
- `max_two_edges`

## Expected artifacts

- `comparison.json`
- `reports/retrieval-ladder.md`

## Depends on

- [LX-02-02](LX-02-02-dense-and-rrf.md) L1 and L2: dense search and rank fusion

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: The maintainer moved the comparison of hybrid search from [LX-01-05](LX-01-05-temporal-mini-suite.md) to this feature. It needs reviewed versions of real provisions, which do not exist yet. [ADR-010](../../adr/ADR-010-fictional-mini-suite.md) lists findings about the bench that affect it.
