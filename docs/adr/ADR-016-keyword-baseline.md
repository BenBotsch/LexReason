# ADR-016 Keyword baseline with a fixed budget

Status: accepted

Date: 2026-12-31

## Context

[LX-02-01](../planning/features/LX-02-01-bm25-baseline.md) is the first step of the retrieval ladder. All later steps are compared with it, so the searched unit, the budget and the metrics have to be fixed before the first result. The guide names BM25, a rule-based checklist, Recall@5, nDCG@10 and an equal budget of passages and tokens, but no values for the budget and no form of the checklist.

The addresses of the parser overlap. A sentence is also part of its paragraph and of its section, so a search over all of them could spend the budget on the same text several times. The confirmed copy of the BGB has the following sizes. A token is a word or a single punctuation mark, counted with the expression `\w+|[^\w\s]`.

| Unit | Number | Median | 99th percentile | Largest | Above 400 tokens |
|---|---|---|---|---|---|
| Section or annex | 2524 | 67 | 509 | 1376 | 52 |
| Paragraph | 3832 | 37 | 177 | 547 | 3 |
| Sentence | 7587 | 25 | 121 | 1376 | 4 |
| Paragraph, or section without paragraphs | 4990 | 37 | 176 | 1376 | 5 |

No reviewed question about a real provision exists, and no reviewed label says which provisions answer it. The bytes of the BGB stay outside the repository, so CI cannot search them.

## Decision

1. **Unit.** The search ranks paragraphs, and it ranks a section or annex as a whole if the parser found no paragraphs in it. Units therefore never overlap. Units without text are left out. The heading of the section is searched with each unit and is not part of the returned text. Sentences and numbers keep their addresses for citations and for [LX-02-06](../planning/features/LX-02-06-span-evidence-metric.md).
2. **BM25.** The search is a small module of this repository without a new dependency. It uses the parameters k1 = 1.2 and b = 0.75 and the inverse document frequency ln(1 + (N - n + 0.5) / (n + 0.5)). Words are compared without regard to case. There is no stemming, no splitting of compounds and no list of stop words. The address decides a tie. The parameters are not tuned.
3. **Ranking and budget.** A variant returns a ranking of at most 10 units. The first 5 of them enter the final context, which holds at most 1000 tokens. A unit that does not fit is left out as a whole and reported, and no lower rank takes its place. Both limits are part of the protocol and hold for every later step.
4. **Neighbouring context.** The previous and the next paragraph of the same section are added only after the ranking and only within the remaining tokens. They are marked as context, never change the ranking and never count as a hit.
5. **Checklist.** The checklist is a fixed list of review points. Each one names facts of the case file and an address. It reports for each point whether the facts are known, unknown or disputed. It draws no legal conclusion and does not change the ranking, so the metrics describe BM25 alone. This feature tests it with fictional entries only, and an entry about real law needs a review by the maintainer.
6. **Metrics.** Recall@5 is the primary metric, and nDCG@10 is the secondary one with binary relevance. Both are computed per question from the ranking before the budget of tokens is applied. An abstention or a failure counts as zero. Every question has at least one relevant unit. The share of relevant units that the token limit removed is reported separately.
7. **Data.** The study `lex-ret-001` uses a new fictional law with at least 30 sections and 20 groups of questions. Some questions avoid the words of their provision on purpose, and some need several units. The study tests the mechanics and says nothing about the quality on real law.
8. **Real law.** The measurement on the current BGB becomes the separate feature [LX-02-09](../planning/features/LX-02-09-questions-on-the-current-bgb.md), because its questions and labels need a review by a person.
9. **Start before LX-01-05 is done.** LX-02-01 depends on [LX-01-02](../planning/features/LX-01-02-source-snapshot.md), which supplies the addresses, and no longer on [LX-01-05](../planning/features/LX-01-05-temporal-mini-suite.md). The open criterion of LX-01-05 concerns the origin of the packages, and the study uses the same pinned commit.

## Considered alternatives

- Sentences as units fit the evidence better, but a sentence often refers to the one before it, and the sentence numbers are derived by the parser.
- Sections as units are simple, but 52 of them exceed 400 tokens, so few of them could fill the whole budget.
- A package for BM25 saves few lines and adds a dependency whose tokenizer and variant would have to be fixed as well.
- The tokenizer of a language model would match a later generator better. It would tie the budget to one model, and none has been chosen.
- A checklist that adds units to the ranking would mix two effects in one value.

## Consequences

German compounds and inflected words are missed by design, which leaves room for the semantic search in [LX-02-02](../planning/features/LX-02-02-dense-and-rrf.md) to help. The budget holds five units at the 99th percentile, because 5 times 176 tokens are 880. Section 309 BGB has 1376 tokens and no paragraphs, so it can be ranked but can never enter the context. It concerns prohibited standard terms and may matter for sales. The report of excluded units makes this gap visible. The counted sizes describe the BGB only. In the EGBGB, 27 of 886 units have more than 400 tokens.

A frozen protocol is not changed. The metrics of LX-02-06 therefore need a new version of the retrieval protocol.

## Open points

- The baseline ignores the date of a case. The selection of a version joins the ladder in [LX-02-03](../planning/features/LX-02-03-temporal-and-graph.md).
- The meaning of the checklist is an interpretation, because the guide only names it.

## Origin

The guide supplies BM25, the checklist, both metrics, the equal budget and the rule that context follows the ranking. The unit, the parameters, the values of the budget, the form of the checklist, the fictional law and the changed dependency were new assumptions, and the maintainer accepted them on 2027-01-01.
