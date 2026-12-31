# Keyword baseline, version 1

> **This report shows mechanics and no legal quality.** The law `qgb` and all questions are fictional. The values say nothing about the search in real law, and they are no reference value for later steps on other data.

`python -m studies.lex_ret_001.report` writes this file and [retrieval-v1.json](retrieval-v1.json), which contains all values. The tests repeat the run and compare both files.

## Question

Does the keyword search run from the question to the final context within the fixed budget, and do the metrics count what the protocol says? The variant `bm25` ranks paragraphs, or whole sections without paragraphs, with BM25. [ADR-016](../docs/adr/ADR-016-keyword-baseline.md) fixes the unit, the parameters and the budget.

## Budget

A ranking has at most 10 units. The first 5 may enter the context, which holds at most 1000 tokens. Neighbouring paragraphs are added only after the ranking and never count as a hit.

## Results

The study `lex-ret-001` has 40 questions in 20 groups. A group contains two wordings of the same question, and every group has the same weight. The intervals are 95 percent bootstrap intervals over groups with 2000 draws and seed 0.

| Metric | Groups weighted equally | Interval | Mean over all questions |
|---|---|---|---|
| Recall@5, primary | 0.750 | 0.575 to 0.900 | 0.750 |
| nDCG@10 | 0.724 | 0.554 to 0.883 | 0.724 |

The search answered 40 questions, abstained on 0 and failed on 0. An abstention or a failure counts as zero.

| Kind of question | Groups | Recall@5 | nDCG@10 |
|---|---|---|---|
| Uses words of the provision | 8 | 1.000 | 0.977 |
| Avoids the words of the provision | 6 | 0.333 | 0.208 |
| Needs several units | 6 | 0.833 | 0.901 |

## Effect of the token limit

Both metrics use the ranking before the token limit. Of 43 relevant units among the first 5 ranks, the limit removed 0, and it removed 0 units in total. The provisions of the fictional law are short, so this study cannot show the effect of the limit. The tests cover it with larger units.

## Limits

- The law, the questions and the labels were written by the same language model on behalf of the maintainer, and no person reviewed them. The labels were fixed before the first run and were not changed afterwards.
- A review after the first run found one label that is arguably incomplete. The question `retrieval-13-2` also concerns `qgb/par-28/abs-2`, but its label names only paragraph 1. The label stays as it is, because labels are not changed after a result is known.
- The kinds of questions were chosen on purpose. Their shares, and with them the overall values, do not describe the questions of real users.
- The search has no stemming, no splitting of compounds and no stop words. Frequent words such as articles can therefore produce hits without a relation to the question, so the search almost never abstains.
- The interval describes the 20 constructed groups only and does not extend to other data.
- The search is deterministic, so there is one run with seed 17, and the seed has no influence.
- The checklist is no part of this study. It has separate tests and does not change the ranking.
- Time, memory and hardware were not measured.
- Questions about real law need a review by a person and follow in [LX-02-09](../docs/planning/features/LX-02-09-questions-on-the-current-bgb.md).
