---
id: LX-02-10
title: "L0 to L4 on reviewed versions of real provisions"
epic: LX-02
status: idea
priority: p1
owner: unassigned
depends_on: [LX-02-03, LX-02-09, LX-01-10]
created_at: 2027-01-01
updated_at: 2027-01-01
---

# LX-02-10 L0 to L4 on reviewed versions of real provisions

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Test the hypothesis of the project on real law. Temporal selection with transitional rules lowers the share of wrong norm versions.

## Scope

- Reviewed versions of real provisions with evidence for their validity
- Reviewed links for the exceptions of these provisions
- Fictional cases with labels that a person has reviewed
- The variants L0 to L4 with the parameters of LX-02-03

## Not in scope

- Change of a parameter because of the results
- Publication of texts whose terms do not permit it

The limits of the epic apply as well.

## Acceptance

- [ ] No version, link or label enters the measurement before its review is recorded
- [ ] The test partition stays unused until the configuration is frozen
- [ ] The report states the difference between L2 and L3 with its interval

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `unreviewed_version_rejected`
- `unreviewed_label_rejected`

## Expected artifacts

- `data/labels/`
- `reports/`

## Depends on

- [LX-02-03](LX-02-03-temporal-and-graph.md) L3 and L4: temporal selection and typed references
- [LX-02-09](LX-02-09-questions-on-the-current-bgb.md) Reviewed questions on the current BGB
- [LX-01-10](LX-01-10-federal-law-gazette.md) Federal Law Gazette

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2027-01-01: Proposed while LX-02-03 was planned, because no reviewed version of a real provision exists. The feature stays an idea until the maintainer accepts [ADR-019](../../adr/ADR-019-temporal-selection-and-exceptions.md). No implementation and no measurement yet.
- 2027-01-01: The maintainer accepted ADR-019, and [LX-02-03](LX-02-03-temporal-and-graph.md) built L0 to L4 on a fictional law. This feature stays an idea, because it still needs reviewed versions, questions and links. No implementation and no measurement yet.
