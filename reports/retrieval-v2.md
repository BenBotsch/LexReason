# Evidence spans of the keyword baseline

> **This report shows mechanics and no legal quality.** The law `vgb` and all questions are fictional. The values say nothing about the search in real law, and they are not comparable with [version 1](retrieval-v1.md), whose law and questions differ.

`python -m studies.lex_ret_002.report` writes this file and [retrieval-v2.json](retrieval-v2.json), which contains all values. The tests repeat the run and compare both files.

## Question

How much of the returned text is evidence, and how much of the evidence is returned? The search is the keyword baseline of [ADR-016](../docs/adr/ADR-016-keyword-baseline.md) with the same budget of 5 units and 1000 tokens. [ADR-017](../docs/adr/ADR-017-evidence-spans.md) defines the positions and the metrics.

## Results

The study `lex-ret-002` has 24 questions in 12 groups. A group contains two wordings of the same question, and every group has the same weight. The intervals are 95 percent bootstrap intervals over groups with 2000 draws and seed 0.

| Metric | Groups weighted equally | Interval | Mean over all questions | Undefined |
|---|---|---|---|---|
| Recall@5, primary | 0.833 | 0.708 to 0.958 | 0.833 | 0 |
| nDCG@10 | 0.837 | 0.724 to 0.939 | 0.837 | 0 |
| Span precision | 0.145 | 0.091 to 0.204 | 0.145 | 0 |
| Span recall | 0.838 | 0.713 to 0.958 | 0.838 | 0 |
| Span F1 | 0.234 | 0.159 to 0.315 | 0.234 | 0 |

The search answered 24 questions, abstained on 0 and failed on 0. Without returned text the recall and the F1 are zero and the precision is undefined. A mean precision covers only the questions with returned text and must not be compared without the number of undefined ones.

## Effect of the returned text

The last row describes no search. It shows the values of an output that consists of exactly the relevant units, so the rest up to 1 is the price of returning whole units.

| Returned text | Precision | Recall | F1 | Undefined precisions |
|---|---|---|---|---|
| Hits only, as in the protocol | 0.145 | 0.838 | 0.234 | 0 |
| Hits and neighbouring paragraphs | 0.106 | 0.875 | 0.182 | 0 |
| Exactly the relevant units | 0.636 | 1.000 | 0.750 | 0 |

## Kinds of evidence

| Evidence | Groups | Recall@5 | nDCG@10 | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| One sentence | 5 | 0.900 | 0.930 | 0.062 | 0.900 | 0.116 |
| Several sentences of one unit | 4 | 0.750 | 0.786 | 0.140 | 0.750 | 0.235 |
| Sentences of several units | 3 | 0.833 | 0.750 | 0.290 | 0.854 | 0.429 |

## Limits

- The law, the questions and the labels were written by the same language model on behalf of the maintainer, and no person reviewed them. The labels were fixed before the first run and were not changed afterwards.
- The search fills up to 5 ranks for every question and has no rule to return less. A low precision is therefore expected and is no defect of the metric.
- A person may mark a shorter or longer passage as evidence. How far two persons agree is unmeasured.
- The index contains one version of the law. Only the tests of the metric cover a hit in a wrong version.
- The interval describes the 12 constructed groups only and does not extend to other data. With so few groups it is unreliable.
- The search is deterministic, so there is one run with seed 17, and the seed has no influence.
- Time, memory and hardware were not measured.
- Questions about real law need a review by a person and follow in [LX-02-09](../docs/planning/features/LX-02-09-questions-on-the-current-bgb.md).
