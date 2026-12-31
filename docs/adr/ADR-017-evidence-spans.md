# ADR-017 Evidence spans in the second version of the retrieval protocol

Status: accepted

Date: 2027-01-01

## Context

[LX-02-06](../planning/features/LX-02-06-span-evidence-metric.md) measures whether the search returns the exact passage. The guide defines precision, recall and F1 over the union of all marked character intervals per version of a document. It leaves open which text the positions refer to, which part of the output counts as returned and how the undefined precision enters a mean. [ADR-016](ADR-016-keyword-baseline.md) froze version 1 of the protocol, so the metrics need version 2.

Three findings limit the choice.

- In the confirmed copies, the text of every sentence occurs exactly once in its unit. This holds for all 7587 sentences of the BGB and all 1293 of the EGBGB. The text of seven numbers and letters in the BGB occurs several times.
- All 71 paragraphs of the fictional law `qgb` consist of one sentence, so the reference would usually be the whole unit. The new metrics would then show little more than the number of returned units.
- The bench takes the mean only if every planned question has a value. A precision without an output has none.

## Decision

1. **Position.** A position consists of the version of the document, the address of the unit and the index of a character in the text of the unit. A character is a Unicode code point, and spaces count. Units never overlap, so no character has two positions. The same place in another version is another position.
2. **Reference.** A label names the version, the address of the unit and a literal quote. The program derives the interval and rejects a quote that does not occur exactly once. Intervals of the same unit are united before counting.
3. **Returned positions.** The returned text consists of the hits in the final context, after the limit of tokens. The values with the neighbouring paragraphs are reported separately, because neighbours are no hits but still reach a later step.
4. **Metrics.** Version 2 of `lex.retrieval` contains both metrics of version 1 without a change and adds `span_precision@1`, `span_recall@1` and `span_f1@1`. All values are computed per question and then averaged. Recall@5 stays the primary metric, because the guide calls the new measurement an additional one. The budget stays the same.
5. **Missing output.** An abstention, a failure and an empty context give a recall and an F1 of zero. The precision is undefined in these cases. The report states its mean over the questions with an output together with the number of undefined ones. The bench does not grade it, and it is never compared between variants without this number.
6. **Cases.** Only a question with a reference enters the metrics, and the calculation refuses an empty reference. Questions that need no evidence would need their own partition, and this feature creates none.
7. **Data.** The study `lex-ret-002` uses a new fictional law with at least 20 sections, whose paragraphs have two to four sentences, and 12 groups with two questions each. The evidence is one sentence, several sentences of one unit or sentences of several units. The labels are fixed before the first run. The relevant units for Recall@5 are derived from the quotes, so both cannot contradict each other.
8. **Best possible value.** The report also states the values of an output that consists of exactly the relevant units. This shows how much precision the choice of the unit costs, regardless of the search.

## Considered alternatives

- UTF-8 bytes in the unchanged file are planned for citations in [LX-03-03](../planning/features/LX-03-03-citation-validation.md). They would count markup and give umlauts twice the weight, and the guide defines this metric over characters.
- Addresses of sentences as a reference are shorter than quotes. The parser derives their numbers, so a new version of the parser could move a reference without notice.
- A precision of zero for a missing output would allow a simple mean, but it contradicts the guide.
- More labels for the law `qgb` would change a published dataset and would hardly test the metrics, because its paragraphs are too short.
- Counting neighbours as returned text would describe the full context better, but it would contradict the decision that a neighbour is no hit.

## Consequences

The keyword baseline fills up to five ranks for every question, so its precision will be low even if it finds the right unit. If one of five equally long units is relevant, the precision is at most 20 percent. The metric makes this visible and gives a later step a reason to return less.

The report and the data of version 1 stay as they are. Values from both studies are not comparable, because their laws and questions differ. The questions on real law in [LX-02-09](../planning/features/LX-02-09-questions-on-the-current-bgb.md) can use the same form of label.

## Open points

- The index of the baseline contains one version of each unit. A wrong version is therefore covered by a test of the metric only, until [LX-02-03](../planning/features/LX-02-03-temporal-and-graph.md) searches several versions.
- A person may mark a shorter or longer passage as evidence. How far two persons agree is unmeasured.
- The label of `retrieval-13-2` in version 1 is arguably incomplete and stays unchanged.

## Origin

The guide supplies the formulas, the union per version, the treatment of a missing output and the example with 300 and 60 characters. The form of a position, the quote as reference, the returned positions, the role of the metrics, the best possible value and the new fictional law were new assumptions, and the maintainer accepted them on 2027-01-01.
