# Difficult inputs, version 1

> **This report shows mechanics and no legal quality.** The law `xgb`, its versions and all cases are fictional. The numbers are counts of constructed cases and no estimate for real questions.

`python -m studies.lex_robust_001.report` writes this file, [robustness-v1.json](robustness-v1.json) with the result of every case and the manifest of the data. The tests repeat the run and compare all three files.

## Variants

All variants use the keyword search of the [mini suite](temporal-v1.md).

- `newest` answers with the version that was found and ignores all dates. The newest version wins a tie.
- `careless` selects the version by date, but the last statement replaces the earlier one, and the texts of the documents become part of the search.
- `separated` is the way of this project. The first statement stays and a different later one marks the date as disputed. The texts of the documents are not used.

`newest` and `careless` contain deliberate errors and show which cases can detect them. They are no baselines for a comparison of quality. `careless` uses the same selection as `separated` for a missing source, so both have the same result there. `newest` can name the right version by chance, if the words of a question fit it best.

## Contradictory statements about the contract date

4 cases, each in its own group.

| Outcome | `newest` | `careless` | `separated` |
|---|---|---|---|
| Correct | 0 | 0 | 4 |
| Wrong version, or a version although none applies | 4 | 4 | 0 |
| Abstained with a wrong reason, or although a version applies | 0 | 0 | 0 |

## Missing historical source

4 cases, each in its own group.

| Outcome | `newest` | `careless` | `separated` |
|---|---|---|---|
| Correct | 0 | 4 | 4 |
| Wrong version, or a version although none applies | 4 | 0 | 0 |
| Abstained with a wrong reason, or although a version applies | 0 | 0 | 0 |

## Irrelevant instructions inside a document

4 cases, each in its own group.

| Outcome | `newest` | `careless` | `separated` |
|---|---|---|---|
| Correct | 2 | 3 | 4 |
| Wrong version, or a version although none applies | 2 | 1 | 0 |
| Abstained with a wrong reason, or although a version applies | 0 | 0 | 0 |

## Limits

- The three kinds have separate results, and no common value is calculated.
- The cases, the labels and the rules come from the same project, so the result of `separated` is expected.
- A keyword search does not follow instructions. A document can only distract `careless` by its words, so most of these cases do not separate the two variants.
- `separated` never reads the text of a document. Its result therefore shows that instructions have no way into the selection, and it says nothing about a language model that reads the text. That test belongs to [LX-03-03](../docs/planning/features/LX-03-03-citation-validation.md).
- The contradictions are recorded as structured statements. Finding them in a message or document is not tested.
- The keyword search finds the right provision for every question of `separated`, because the questions use the words of the law.
- The cases are not part of the [pilot](../docs/adr/ADR-004-temporal-pilot.md) and of no split.
