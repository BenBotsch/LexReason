# Dense search and rank fusion, version 1

> **This report shows mechanics and no legal quality.** The laws `qgb` and `vgb` and all questions are fictional. The values say nothing about the search in real law and give no reason to prefer a model.

`python -m studies.lex_ret_003.report` writes this file and [dense-and-rrf-v1.json](dense-and-rrf-v1.json), which contains all values. The tests repeat the run and compare both files. The run reads stored vectors, so neither the tests nor CI repeat the step from the text to the vector.

## Question

What does a search by meaning add to the keyword search, and what does the fusion of both add? L0 is the baseline of [ADR-016](../docs/adr/ADR-016-keyword-baseline.md). L1 ranks by the cosine similarity of [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) in the revision `5617a9f61b028005a4858fdac845db406aefb181`. L2 fuses both rankings with k = 60. [ADR-018](../docs/adr/ADR-018-dense-search-and-rank-fusion.md) fixed the model, all parameters and the comparisons before the first run. All variants share the units, the budget and the questions.

## Primary comparison

On `lex-ret-003`, L1 changes Recall@5 against L0 by +0.217. The 95 percent bootstrap interval reaches from +0.058 to +0.400. The interval lies above zero.

## Results on the law `qgb`

The study `lex-ret-003` has 40 questions in 20 groups. Every group has the same weight. The intervals come from 2000 draws over groups with seed 0.

| Metric | L0, keywords | L1, dense | L2, fusion |
| --- | --- | --- | --- |
| Recall@5 | 0.750 (0.575 to 0.900) | 0.967 (0.908 to 1.000) | 0.867 (0.717 to 0.992) |
| nDCG@10 | 0.724 (0.554 to 0.883) | 0.933 (0.888 to 0.974) | 0.817 (0.663 to 0.944) |

| Difference | L1 against L0 | L2 against L0 | L2 against L1 |
| --- | --- | --- | --- |
| Recall@5 | +0.217 (+0.058 to +0.400) | +0.117 (+0.008 to +0.250) | -0.100 (-0.267 to +0.025) |
| nDCG@10 | +0.209 (+0.072 to +0.355) | +0.094 (+0.032 to +0.161) | -0.115 (-0.254 to -0.006) |

| Recall@5 by kind | Groups | L0, keywords | L1, dense | L2, fusion |
| --- | --- | --- | --- | --- |
| Uses words of the provision | 8 | 1.000 | 1.000 | 1.000 |
| Avoids the words of the provision | 6 | 0.333 | 1.000 | 0.583 |
| Needs several units | 6 | 0.833 | 0.889 | 0.972 |

## Results on the law `vgb`

The study `lex-ret-004` has 24 questions in 12 groups and adds the evidence spans of [ADR-017](../docs/adr/ADR-017-evidence-spans.md). The bench does not grade the precision, so it has no difference in the second table. The number of undefined precisions is 0 for L0, 0 for L1, 0 for L2.

| Metric | L0, keywords | L1, dense | L2, fusion |
| --- | --- | --- | --- |
| Recall@5 | 0.833 (0.708 to 0.958) | 0.938 (0.833 to 1.000) | 0.979 (0.938 to 1.000) |
| nDCG@10 | 0.837 (0.724 to 0.939) | 0.957 (0.893 to 1.000) | 0.917 (0.849 to 0.974) |
| Span precision | 0.145 (0.091 to 0.204) | 0.159 (0.108 to 0.214) | 0.165 (0.115 to 0.220) |
| Span recall | 0.838 (0.713 to 0.958) | 0.943 (0.854 to 1.000) | 0.984 (0.953 to 1.000) |
| Span F1 | 0.234 (0.159 to 0.315) | 0.261 (0.187 to 0.339) | 0.270 (0.198 to 0.348) |

| Difference | L1 against L0 | L2 against L0 | L2 against L1 |
| --- | --- | --- | --- |
| Recall@5 | +0.104 (+0.000 to +0.208) | +0.146 (+0.042 to +0.271) | +0.042 (+0.000 to +0.125) |
| nDCG@10 | +0.120 (+0.028 to +0.226) | +0.080 (+0.026 to +0.142) | -0.040 (-0.101 to +0.007) |
| Span recall | +0.104 (+0.000 to +0.209) | +0.146 (+0.042 to +0.271) | +0.042 (+0.000 to +0.125) |
| Span F1 | +0.027 (-0.007 to +0.067) | +0.036 (+0.003 to +0.074) | +0.009 (-0.004 to +0.024) |

| Span recall by kind | Groups | L0, keywords | L1, dense | L2, fusion |
| --- | --- | --- | --- | --- |
| One sentence | 5 | 0.900 | 0.900 | 1.000 |
| Several sentences of one unit | 4 | 0.750 | 1.000 | 1.000 |
| Sentences of several units | 3 | 0.854 | 0.938 | 0.938 |

## Cost of the encoder

`scripts/embed.py` computed the vectors of 104 units and 64 questions once. The record is in [encoder-bge-m3.json](encoder-bge-m3.json). It describes a single run without repetition and without control over other programs on the computer.

| Value | Result |
|---|---|
| Size of the files | 2.28 GB |
| Check of the files and loading | 12.6 s |
| Time per unit | 212 ms |
| Time per question | 149 ms |
| Largest physical memory | 1.58 GB |
| Processor | Intel Core i5-10600K |

The keyword search needs no model. Its time was not measured.

## Limits

- The laws, the questions and the labels were written by the same language model on behalf of the maintainer, and no person reviewed them. L0 had been measured on them before L1 and L2 were planned. The data and the labels were not changed since then.
- A question that avoids the words of its provision was written for this purpose. The share of such questions does not describe real users, so the size of a difference cannot be transferred.
- The dense search ranks every unit for every question. L1 and L2 therefore never abstain, even if no unit fits. The three variants had 0 abstentions and failures in total.
- Both laws are so small that the limit of 100 ranks in the fusion has no effect.
- All secondary comparisons are reported without a correction for their number.
- Whether the model has seen similar texts in its training is unknown.
- The intervals describe the constructed groups only. With so few groups they are unreliable.
- Questions about real law need a review by a person and follow in [LX-02-09](../docs/planning/features/LX-02-09-questions-on-the-current-bgb.md).
