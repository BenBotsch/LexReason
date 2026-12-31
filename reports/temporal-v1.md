# Temporal mini suite, version 1

> **This report shows mechanics and no legal quality.** The law, its versions and all questions are fictional. Constructed cases do not prove that LexReason finds the right version of a real provision, and the values say nothing about hybrid search.

`python -m studies.lex_time_001.report` writes this file and [temporal-v1.json](temporal-v1.json), which contains all values. The tests repeat the run and compare both files.

## Question

Both variants use the same keyword search over the texts of the fictional law `mgb`. `keyword` answers with the version that was found, and the newest version wins a tie. `temporal` takes only the provision from this hit and selects its version with `lexreason.versions.select_version`. Both receive the same input, and `keyword` ignores the dates in it.

## Applicable version

The study `lex-time-001` measures `applicable_version_accuracy@1` on 17 cases in 8 groups with exactly one applicable version. A group contains all questions about one provision, and every group has the same weight.

| Value | `keyword` | `temporal` |
|---|---|---|
| Accuracy, groups weighted equally | 0.417 | 0.875 |
| Accuracy over all cases | 0.412 | 0.882 |
| Coverage | 1.000 | 1.000 |

The difference is 0.458, and the 95 percent bootstrap interval over groups reaches from 0.312 to 0.562 with 2000 draws and seed 0.

## Abstention on unsolvable cases

The second study `lex-time-001-abstention` contains 7 cases in 7 groups without an applicable version, one for each tested reason. The bench does not measure `correct_abstention_rate@1`, so the report counts it from the stored predictions. An abstention is correct only with the reason of the label, and a failure is never one.

| Outcome | `keyword` | `temporal` |
|---|---|---|
| Abstained with the correct reason | 0 | 7 |
| Abstained with another reason | 0 | 0 |
| Answered although no version applies | 7 | 0 |
| Failed | 0 | 0 |
| `correct_abstention_rate@1` | 0.000 | 1.000 |

`keyword` abstains only if no word matches, so its result follows from its design.

## Limits

- The data, the labels and the selection come from the same project, and the cases were built to exercise the rules. A high value of `temporal` is therefore expected and is no evidence for the hypothesis of the project.
- The questions of `suite-08` avoid the words of their provision on purpose. Both variants find another provision there, so a correct selection does not repair a wrong search.
- The interval describes the 8 constructed groups only. With so few groups it is unreliable, and it does not extend to other data.
- Both variants are deterministic, so there is one run with seed 17, and the seed has no influence.
- The suite does not use the pilot of 20 disputes, and the test partition of the pilot stays unused.
- Time, memory and hardware were not measured.
- The comparison of hybrid search on real, reviewed versions follows in [LX-02-03](../docs/planning/features/LX-02-03-temporal-and-graph.md).
