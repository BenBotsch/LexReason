# ADR-019 Temporal selection and exceptions in the retrieval ladder

Status: accepted

Date: 2027-01-01

## Context

[LX-02-03](../planning/features/LX-02-03-temporal-and-graph.md) adds two steps to the ladder. L3 adds the temporal selection and the transitional rules to the fusion of [ADR-018](ADR-018-dense-search-and-rank-fusion.md), and L4 adds typed references with at most two edges. The guide asks whether the share of wrong versions falls and whether exceptions are found that are spread over several norms.

The feature asks for a comparison on reviewed versions of real provisions. No such version exists. Gesetze im Internet offers the current text only, as [ADR-007](ADR-007-version-selection.md) explains, and the [Federal Law Gazette](../planning/features/LX-01-10-federal-law-gazette.md) is blocked until its terms have been read.

The draft links of [ADR-011](ADR-011-passage-links.md) were counted between the units of [ADR-016](ADR-016-keyword-baseline.md) in the confirmed copies on 1 January 2027. No person has reviewed them.

| Count | BGB | EGBGB |
|---|---|---|
| Units with text | 4981 | 831 |
| Units with an exception in another unit | 259 | 46 |
| Largest number of such exceptions for one unit | 3 | 2 |
| Units that reach a further unit with a second exception edge | 7 | 0 |
| Units with a definition in another unit | 86 | 10 |
| Largest number of such definitions for one unit | 14 | 2 |
| Exceptions without a reference, such as "Dies gilt nicht" | 64 | 7 |

## Considered alternatives

- Waiting for real versions would block L3, L4 and three further features for an unknown time.
- An index with the current text only would make every earlier version unreachable for L0 to L2. The comparison would then measure the index and not the selection.
- Filtering before the search would change the word statistics of BM25 for each question. The difference between L2 and L3 would then contain two changes.
- Placing linked units behind the five hits would give L4 more text than L3.
- Following definitions as well would let one hit add up to 14 units, which is more than the whole budget.
- A graph with all seven node types and six edge types of the guide would contain types that nothing fills or reads yet.
- Counting any wrong version in the context as an error would make L2 fail by construction, because its index contains all versions.

## Decision

1. **Fictional law.** A new invented law `tgb` tests the mechanics. The comparison on real law moves to the new feature [LX-02-10](../planning/features/LX-02-10-ladder-on-real-versions.md).
2. **Entries.** An entry of the index is a unit in one version of its section. All variants search the same entries, vectors and questions. L0 to L2 ignore the dates. If the scores are equal, the newer version comes first, as in [ADR-010](ADR-010-fictional-mini-suite.md).
3. **L3.** The ranking of L2 is computed over all entries. For each section in this ranking, `select_version` names one version or a reason. Entries of other versions are removed, and the following ones move up. The word statistics and the vectors stay unchanged.
4. **Abstention.** If the section of the first rank has no selectable version, L3 abstains with the reason of this section. If a lower section has none, its entries are left out and the answer lists the section with its reason. An answer therefore never replaces the best hit silently by a less suitable provision.
5. **L4.** Directly behind each hit of L3, the exceptions of this hit are inserted into the ranking. An exception that already has a lower rank moves up, and nothing appears twice. The path has at most two edges, so an exception to an exception is found as well. The nearer edge comes first, and the address decides a tie.
6. **Binding edges.** Only a reviewed link counts, and only if its snapshot supplies the selected version of the text that states it. A draft is ignored and counted in the report. The target needs a selectable version of its own. Otherwise it is listed with its reason.
7. **No second graph.** The links of `lexreason.links` are the edges. An exception link is `EXCEPTS`, and definitions and footnotes are `CITES`. Consecutive versions of a section are `AMENDS`. L4 follows `EXCEPTS` only. `REQUIRES`, `SUPPORTS` and `CONTRADICTS` need elements and claims and follow in [LX-03-02](../planning/features/LX-03-02-element-matrix.md) and [LX-03-03](../planning/features/LX-03-03-citation-validation.md).
8. **Budget.** All variants keep 10 ranks, 5 units and 1000 tokens. Exceptions take places of the ranking, so L4 pays for them with lower hits.
9. **Edges from the text.** The links of `tgb` are extracted with `lexreason.links` and then marked as reviewed or left as a draft in the data. No edge is written by hand. In at least four of the twelve groups with an exception, the text names no reference or the link stays a draft. L4 cannot find these exceptions through an edge.
10. **Three partitions.** Version 3 of the protocol `lex.retrieval` gets the facts of the case as a further input. The bench cannot exclude cases from a metric, so each question type has its own partition and its own study. All five variants run on each of them.

| Study | Questions | Primary comparison |
|---|---|---|
| `lex-ret-005` | 24 in 12 groups with an applicable version, among them cases with a transitional rule and with a delivery after the key date | L3 against L2 in `applicable_version_accuracy@2` |
| `lex-ret-006` | 24 in 12 groups that need a rule and its exception in another section | L4 against L3 in `exception_recall@1` |
| `lex-ret-007` | 12 in 6 groups without a selectable version, each with its reason | none, `correct_abstention_rate@1` is described only |

11. **Metrics.** For `applicable_version_accuracy@2`, a question is a hit if the applicable version of every directly relevant unit lies within the first five ranks and no other version of the same section has a higher rank. An abstention is a miss, so abstaining cannot raise the value. `exception_recall@1` is the share of the required exceptions among the units of the context. Recall@5 and nDCG@10 keep their definition and count a unit in a wrong version as not relevant. The report also states how many questions have text of a version in their context that does not apply.
12. **Fixed vectors.** The vectors of `tgb` come from the pinned model of ADR-018 and lie in a folder of their own, so the digests of the earlier studies stay unchanged. The law has at most 100 entries, so the depth of the fusion covers all of them.
13. **Latency and cost.** A script measures the time for building the index and the median time per question for each variant on one computer. It writes a separate file that CI does not compare. The encoder is counted once for L1 to L4.

## Consequences

L3 and L4 can lose against the step before. L3 abstains if the search puts a wrong section without a version first, and L4 can push a relevant unit out of the first five ranks. Both effects show up in Recall@5.

The same language model writes the law, the questions, the labels and the review state of the links. L3 uses the same rules that define its labels, so a gain in the correct version is expected. The studies show whether the steps work together and what they cost. They do not show a gain on real law, and the hypothesis of the project stays untested.

The second edge is rare in the confirmed copies. Its value on `tgb` cannot be transferred, because the fictional law contains it on purpose.

## Open points

- Whether definitions belong into the context is open. They need a limit per hit, which would have to be chosen on reviewed questions.
- Exceptions without a reference stay invisible. The BGB has at least 64 of them.
- The number of real links that a person has to review before L4 can run on the BGB is known only for the drafts. The share of wrong drafts is unmeasured.
- A question whose best hit is an exception does not lead back to its rule.

## Origin

The guide supplies both steps, the question of each step, the limit of two edges, the types and the rule that only reviewed relations are binding. The fictional law, the entries, the place of the selection, the abstention by the first rank, the place of the exceptions, the restriction to exceptions, the partitions and both new metrics were new assumptions, and the maintainer accepted them on 2027-01-01.
