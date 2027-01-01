# Retrieval ladder from L0 to L4, version 1

> **This report shows mechanics and no legal quality.** The law `tgb` and all questions are fictional. The values do not test the hypothesis of the project on real law and give no reason to expect the same gain there.

`python -m studies.lex_ret_005.report` writes this file and [retrieval-ladder-v1.json](retrieval-ladder-v1.json), which contains all values. The tests repeat the run and compare both files. The run reads stored vectors, so neither the tests nor CI repeat the step from the text to the vector.

## Question

Does the selection of the version reduce the number of wrong versions, and do typed references find exceptions in other sections? L0 to L2 are the keyword search, the dense search and their fusion, which ignore all dates. L3 keeps only the version that applies to the case in the ranking of L2. L4 inserts the exceptions of each hit directly behind it. [ADR-019](../docs/adr/ADR-019-temporal-selection-and-exceptions.md) fixed the steps, the metrics and the comparisons before the first run.

All variants search the same 75 entries with the same vectors and the same budget of 10 ranks, 5 units and 1000 tokens. An entry is a unit in one version of its section.

## Primary comparisons

On `lex-ret-005`, L3 changes `applicable_version_accuracy@2` against L2 by +0.458. The 95 percent bootstrap interval reaches from +0.292 to +0.625. The interval lies above zero.

On `lex-ret-006`, L4 changes `exception_recall@1` against L3 by +0.167. The 95 percent bootstrap interval reaches from +0.000 to +0.333. The interval contains zero, so the study shows no clear difference.

## Applicable version

The study `lex-ret-005` has 24 questions in 12 groups with an applicable version. A question is a hit if the applicable version of every directly relevant unit is among the first five ranks and no other version of the same section stands above it. Every group has the same weight. The brackets contain 95 percent bootstrap intervals over the groups.

| Metric | L0, keywords | L1, dense | L2, fusion | L3, versions | L4, exceptions |
| --- | --- | --- | --- | --- | --- |
| Applicable version | 0.333 (0.125 to 0.542) | 0.417 (0.208 to 0.625) | 0.375 (0.167 to 0.583) | 0.833 (0.708 to 0.958) | 0.792 (0.583 to 0.958) |
| Recall@5 | 0.688 (0.542 to 0.833) | 0.938 (0.833 to 1.000) | 0.833 (0.708 to 0.958) | 0.854 (0.708 to 0.958) | 0.812 (0.646 to 0.958) |
| nDCG@10 | 0.559 (0.439 to 0.683) | 0.759 (0.675 to 0.846) | 0.654 (0.519 to 0.784) | 0.837 (0.710 to 0.949) | 0.824 (0.687 to 0.937) |

| Difference | L1 against L0 | L2 against L1 | L3 against L2 | L4 against L3 |
| --- | --- | --- | --- | --- |
| Applicable version | +0.083 (-0.167 to +0.333) | -0.042 (-0.250 to +0.167) | +0.458 (+0.292 to +0.625) | -0.042 (-0.125 to +0.000) |
| Recall@5 | +0.250 (+0.125 to +0.375) | -0.104 (-0.229 to +0.000) | +0.021 (+0.000 to +0.062) | -0.042 (-0.125 to +0.000) |
| nDCG@10 | +0.199 (+0.054 to +0.333) | -0.104 (-0.243 to +0.025) | +0.183 (+0.118 to +0.246) | -0.013 (-0.034 to +0.000) |

| Applicable version by kind | Groups | L0, keywords | L1, dense | L2, fusion | L3, versions | L4, exceptions |
| --- | --- | --- | --- | --- | --- | --- |
| Version by its period | 8 | 0.375 | 0.375 | 0.438 | 0.875 | 0.812 |
| Transitional rule | 2 | 0.250 | 0.250 | 0.000 | 0.750 | 0.750 |
| Delivery after the change | 2 | 0.250 | 0.750 | 0.500 | 0.750 | 0.750 |

## Exceptions in another section

The study `lex-ret-006` has 24 questions in 12 groups that need a rule and its exception. The exception recall is the share of the required exceptions among the units of the context.

| Metric | L0, keywords | L1, dense | L2, fusion | L3, versions | L4, exceptions |
| --- | --- | --- | --- | --- | --- |
| Exception recall | 0.125 (0.000 to 0.250) | 0.375 (0.167 to 0.583) | 0.271 (0.104 to 0.438) | 0.333 (0.167 to 0.500) | 0.500 (0.250 to 0.750) |
| Recall@5 | 0.382 (0.278 to 0.500) | 0.583 (0.493 to 0.688) | 0.493 (0.368 to 0.625) | 0.528 (0.382 to 0.674) | 0.604 (0.438 to 0.771) |
| nDCG@10 | 0.439 (0.357 to 0.527) | 0.629 (0.531 to 0.729) | 0.510 (0.397 to 0.629) | 0.543 (0.425 to 0.664) | 0.645 (0.515 to 0.774) |

| Difference | L1 against L0 | L2 against L1 | L3 against L2 | L4 against L3 |
| --- | --- | --- | --- | --- |
| Exception recall | +0.250 (+0.042 to +0.417) | -0.104 (-0.292 to +0.083) | +0.062 (+0.000 to +0.167) | +0.167 (+0.000 to +0.333) |
| Recall@5 | +0.201 (+0.097 to +0.292) | -0.090 (-0.188 to +0.014) | +0.035 (+0.000 to +0.090) | +0.076 (-0.021 to +0.174) |
| nDCG@10 | +0.189 (+0.106 to +0.276) | -0.119 (-0.180 to -0.055) | +0.034 (+0.008 to +0.063) | +0.102 (+0.032 to +0.176) |

| Exception recall by kind | Groups | L0, keywords | L1, dense | L2, fusion | L3, versions | L4, exceptions |
| --- | --- | --- | --- | --- | --- | --- |
| One edge | 5 | 0.300 | 0.500 | 0.500 | 0.500 | 0.800 |
| Two edges | 2 | 0.000 | 0.250 | 0.125 | 0.250 | 0.750 |
| Link is a draft | 2 | 0.000 | 0.250 | 0.000 | 0.000 | 0.000 |
| No reference in the text | 3 | 0.000 | 0.333 | 0.167 | 0.333 | 0.167 |

The links were extracted from the text of the law. L4 follows the 10 reviewed exception links. It ignores 2 drafts, and 1 link from a definition is not followed. In 5 of the groups, no binding edge leads to the exception, so L4 can find it through the search only.

## Losses in Recall@5

L3 and L4 can push a relevant unit out of the first five ranks. The table names each question whose Recall@5 changes from one step to the next.

| Study | Step | Lower Recall@5 | Higher Recall@5 |
| --- | --- | --- | --- |
| `lex-ret-005` | L1 against L0 | 0 | 6: `version-04-2`, `version-06-2`, `version-07-2`, `version-08-2`, `version-11-2`, `version-12-2` |
| `lex-ret-005` | L2 against L1 | 3: `version-04-2`, `version-08-2`, `version-12-2` | 0 |
| `lex-ret-005` | L3 against L2 | 0 | 1: `version-08-1` |
| `lex-ret-005` | L4 against L3 | 2: `version-08-1`, `version-08-2` | 0 |
| `lex-ret-006` | L1 against L0 | 1: `exception-02-2` | 11: `exception-01-2`, `exception-03-2`, `exception-04-2`, `exception-05-2`, `exception-06-2`, `exception-07-1`, `exception-07-2`, `exception-08-2`, `exception-09-2`, `exception-10-2`, `exception-11-2` |
| `lex-ret-006` | L2 against L1 | 7: `exception-01-2`, `exception-06-2`, `exception-07-1`, `exception-08-2`, `exception-09-2`, `exception-10-2`, `exception-11-2` | 2: `exception-02-2`, `exception-12-2` |
| `lex-ret-006` | L3 against L2 | 0 | 2: `exception-07-1`, `exception-10-2` |
| `lex-ret-006` | L4 against L3 | 2: `exception-04-2`, `exception-12-2` | 6: `exception-02-1`, `exception-04-1`, `exception-05-1`, `exception-06-1`, `exception-07-1`, `exception-07-2` |

## Text of a version that does not apply

The table counts the questions whose context contains at least one unit of another version than the selected one, neighbours included. L0 to L2 know no date, so a high number is expected. L3 and L4 reach zero by construction.

| Study | Questions | L0, keywords | L1, dense | L2, fusion | L3, versions | L4, exceptions |
| --- | --- | --- | --- | --- | --- | --- |
| `lex-ret-005` | 24 | 23 | 24 | 24 | 0 | 0 |
| `lex-ret-006` | 24 | 16 | 17 | 16 | 0 | 0 |
| `lex-ret-007` | 12 | 12 | 11 | 11 | 0 | 0 |

## Questions without a selectable version

The study `lex-ret-007` has 12 questions in 6 groups. A correct abstention names the reason of the label. This study is described only and has no comparison, because L0 to L2 have no way to abstain for such a reason.

| Outcome | L0, keywords | L1, dense | L2, fusion | L3, versions | L4, exceptions |
| --- | --- | --- | --- | --- | --- |
| `correct_abstention_rate@1` | 0.000 | 0.000 | 0.000 | 0.750 | 0.750 |
| Abstention with the right reason | 0 | 0 | 0 | 9 | 9 |
| Abstention with another reason | 0 | 0 | 0 | 0 | 0 |
| Answer | 12 | 12 | 12 | 3 | 3 |
| Failure | 0 | 0 | 0 | 0 | 0 |

L3 answers 3 of these questions, because the search puts another section first. The abstention is decided by the first rank only. For 4 of the questions the date is unknown or disputed, and then every section has the same reason, so the abstention does not depend on the search.

## Latency and cost

`python scripts/ladder_cost.py` measured the times on one computer with the processor Intel Core i5-10600K. The medians come from 5 repetitions with 60 questions each. Building includes reading the law and the vectors. The record is in [retrieval-ladder-cost.json](retrieval-ladder-cost.json), and no check compares it.

| Step | Building the index | Search per question | Encoder per question |
| --- | --- | --- | --- |
| L0, keywords | 7 ms | 0.10 ms | none |
| L1, dense | 13 ms | 1.05 ms | 97 ms |
| L2, fusion | 14 ms | 1.22 ms | 97 ms |
| L3, versions | 13 ms | 2.39 ms | 97 ms |
| L4, exceptions | 15 ms | 2.69 ms | 97 ms |

The encoder was measured separately in a single run, which [encoder-bge-m3-ladder.json](encoder-bge-m3-ladder.json) records. It computed 72 different texts once with 106 ms each. Its largest physical memory was 1.58 GB. All steps run locally, so there are no fees.

## Limits

- The same language model wrote the law, the questions, the labels and the review state of the links. No person reviewed them.
- L3 uses the same rules that define its labels. A gain in the applicable version is therefore expected. The study shows that the steps work together, and not how often a real question needs them.
- The fictional law contains exceptions of exceptions on purpose. In the confirmed copy of the BGB, a second edge reaches a further unit for only 7 of 259 units with an exception.
- Exceptions without a reference in the text stay invisible for L4.
- The intervals describe the constructed groups only. With so few groups they are unreliable.
- All secondary comparisons are reported without a correction for their number.
- The law has 75 entries. The times cannot be transferred to a law with thousands of units.
- The comparison on real versions follows in [LX-02-10](../docs/planning/features/LX-02-10-ladder-on-real-versions.md).
