---
id: LX-02-03
title: "L3 and L4: temporal selection and typed references"
epic: LX-02
status: done
priority: p1
owner: unassigned
depends_on: [LX-02-02]
created_at: 2026-12-31
updated_at: 2027-01-01
---

# LX-02-03 L3 and L4: temporal selection and typed references

Epic [LX-02](../epics/LX-02-retrieval-ladder.md) Retrieval ladder from L0 to L5

## Goal

Measure the reduction of wrong versions and the value of exceptions spread over several norms.

## Scope

- L3 as the fusion with the selection of versions and transitional rules, computed on the same ranking as L2
- L4 as L3 with the exceptions of each hit, at most two edges away
- Fictional law `tgb` with several versions, transitional rules and links that are extracted from its text
- Version 3 of the protocol `lex.retrieval` with the facts of the case as input
- Studies `lex-ret-005`, `lex-ret-006` and `lex-ret-007` with L0 to L4 and one common report
- Record of the time per question and of the time for building the index

[ADR-019](../../adr/ADR-019-temporal-selection-and-exceptions.md) contains the details.

## Not in scope

- Comparison on real provisions, which moves to [LX-02-10](LX-02-10-ladder-on-real-versions.md)
- Links from definitions and footnotes, and edges that need elements or claims
- Any change of the model, the fusion, the budget or the earlier data, protocols and reports
- Review of links or versions of the BGB and the EGBGB

The limits of the epic apply as well.

## Acceptance

- [x] L0 to L4 run on the same families with the same entries, vectors and budget, and each step changes one component only
- [x] No answer of L3 or L4 contains a version that the selection did not name
- [x] If the section of the first rank has no selectable version, L3 and L4 abstain with its reason
- [x] A withheld section below the first rank is listed with its reason
- [x] A draft link and a link of another snapshot have no effect
- [x] A path has at most two edges, also in a cycle, and no unit appears twice
- [x] The links of the fictional law equal the extraction from its text, and at least four groups contain an exception that no binding edge reaches
- [x] Values of both new metrics match values calculated by hand, also for an abstention and for two versions of one section
- [x] The report states every difference between neighbouring steps with its interval, the losses in Recall@5 and the number of ignored drafts
- [x] The report states the latency and the cost of each step with the hardware
- [x] Existing protocols, data and reports are unchanged
- [x] The report says that it shows mechanics only and does not test the hypothesis on real law

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `unreviewed_edge_ignored`
- `max_two_edges`
- `edge_of_another_snapshot_ignored`
- `cycle_ends`
- `only_selected_versions_returned`
- `first_rank_decides_abstention`
- `withheld_section_is_listed`
- `version_accuracy_by_hand`
- `exception_recall_by_hand`
- `links_equal_the_extraction`
- `variants_share_the_budget`
- `ladder_report_is_current`

## Expected artifacts

- `src/lexreason/ladder.py`
- `protocols/retrieval/v3/`
- `data/synthetic_examples/ladder/`
- `studies/lex_ret_005/`, `studies/lex_ret_006/` and `studies/lex_ret_007/`
- `reports/retrieval-ladder-v1.md` and `reports/retrieval-ladder-v1.json`
- `data/synthetic_examples/embeddings_ladder/`
- `reports/retrieval-ladder-cost.json` and `reports/encoder-bge-m3-ladder.json`
- `scripts/ladder_cost.py`

## Depends on

- [LX-02-02](LX-02-02-dense-and-rrf.md) L1 and L2: dense search and rank fusion

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: The maintainer moved the comparison of hybrid search from [LX-01-05](LX-01-05-temporal-mini-suite.md) to this feature. It needs reviewed versions of real provisions, which do not exist yet. [ADR-010](../../adr/ADR-010-fictional-mini-suite.md) lists findings about the bench that affect it.
- 2027-01-01: Planned in detail at the request of the maintainer. The draft links between the units of the confirmed BGB and EGBGB were counted. A second exception edge reaches a further unit for 7 of 259 units of the BGB and for none of the EGBGB. The comparison on real versions would move to LX-02-10, because no reviewed version exists. `comparison.json` became part of the report. The feature stays planned until ADR-019 is accepted. No implementation and no measurement yet.
- 2027-01-01: The maintainer accepted ADR-019. Added the law `tgb` with 75 entries, 60 questions in 30 groups and 13 extracted links, version 3 of the protocol, `lexreason.ladder`, the three studies with one report and the script for the times. The data, the labels, the review state of the links and all parameters were fixed before the first run and were not changed afterwards. Only the selection of versions and the extraction of links were compared with the labels before, and neither of them searches.
- 2027-01-01: Primary comparisons. On `lex-ret-005`, L3 raised the accuracy of the applicable version against L2 from 0.375 to 0.833, a difference of 0.458 with an interval from 0.292 to 0.625. On `lex-ret-006`, L4 raised the exception recall against L3 from 0.333 to 0.500, a difference of 0.167 with an interval from 0.000 to 0.333. This interval contains zero, so the second comparison shows no clear difference. On `lex-ret-007`, L3 and L4 abstained with the right reason for 9 of 12 questions. All values describe the mechanics only.
- 2027-01-01: Negative findings. L4 lowered Recall@5 for 2 of 24 questions of each of the first two studies, because inserted exceptions push relevant units down. It did not find any of the exceptions behind the two draft links, and for the three groups without a reference it fell from 0.333 to 0.167 in exception recall. L3 answered 3 of 12 questions that have no selectable version, because another section had the first rank. For 4 of the 9 right abstentions the date was unknown or disputed, so they do not depend on the search. The fusion stayed below the dense search alone in every metric of both studies.
- 2027-01-01: The median time per question was 1.22 ms for L2, 2.39 ms for L3 and 2.69 ms for L4 on an Intel Core i5-10600K, and the encoder took a further 97 ms per question from L1 on. A second run of the encoder on the same computer deviated from the stored vectors by at most 6e-09 in the cosine similarity.
- 2027-01-01: The tests named above pass. Earlier protocols, data and reports are unchanged. The definition of done asks for a migration, which does not apply, because no earlier index of several versions exists. The tests ran on Windows only, and the run on Linux follows in CI after a push.
