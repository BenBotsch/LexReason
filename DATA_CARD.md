# Data card

The repository contains constructed cases only. They describe no real person and no real contract, and they contain no names. External sources are kept outside the repository, and only their digests are committed.

## Constructed cases

| Data | Content |
|---|---|
| `data/synthetic_examples/sale-017.json` | Single example of the case file from the guide. It is not part of the pilot. |
| `data/synthetic_examples/temporal/` | 20 base cases without a contract date, five for each norm change |
| `data/synthetic_examples/temporal_suite/` | Invented law `mgb` with 24 questions in 15 groups and their expected results, for the mechanics of the mini suite only |
| `data/synthetic_examples/robustness/` | Invented law `xgb` with twelve cases and their expected results, four each for contradictory statements, missing sources and instructions inside documents |
| `data/synthetic_examples/retrieval/` | Invented law `qgb` with 40 questions in 20 groups, their relevant units and three review points, for the mechanics of the keyword search only |
| `data/synthetic_examples/evidence_spans/` | Invented law `vgb` with 24 questions in 12 groups and literal quotes as evidence, for the mechanics of the span metrics only |
| `data/synthetic_examples/embeddings/` | Vectors of the units and questions of `qgb` and `vgb`, computed with the model of the [model card](MODEL_CARD.md) |
| `data/synthetic_examples/ladder/` | Invented law `tgb` with several versions, transitional rules and extracted links, and 60 questions in 30 groups with their expected results, for the mechanics of the retrieval ladder only. The review states of its versions, rules and links are part of the fiction. |
| `data/synthetic_examples/embeddings_ladder/` | Vectors of the units and questions of `tgb`, computed with the same model |
| `data/norm_changes.json` | Four transitional provisions with key date, source and day of retrieval |
| `data/transitional_rules.json` | Transitional rules for Art. 229 §§ 58 and 72 EGBGB, reviewed by the maintainer and not by a lawyer |
| `data/labels/gold-cases.json` | Expected result for `sale-017`, taken from the guide and not reviewed by a lawyer |
| `data/manifests/lex-temporal-pilot.json` | Manifest with digest, licence and permitted uses |
| `data/manifests/lex-robustness.json` | Manifest of the difficult cases with digest, licence and permitted uses |
| `data/manifests/models/bge-m3.json` | Revision, licence and digests of the encoder, without its weights |
| `protocols/temporal/v1/splits.json` | Split into development and test |

Each base case of the pilot has three variants, with a contract on the day before the key date, on the key date and on an unknown date. The 60 examples are therefore 20 groups and never 60 independent cases. A norm change is never spread over two partitions, and each partition contains two of them.

The texts are in German, because they are used to search German law. The cases were written by a language model on behalf of the maintainer and have not been reviewed by a lawyer. The case files state no expected result. They show whether a system handles dates correctly, and they do not prove legal quality. A label belongs to the scorer and must not be given to a system under test.

The identifier, the family, the file name and the norm change reveal how a case was built and must not be given to a system under test. [ADR-004](docs/adr/ADR-004-temporal-pilot.md) explains the selection.

The law `mgb` of the mini suite does not exist, and its file says so. Its provisions, transitional rules and labels were written by a language model on behalf of the maintainer. [ADR-010](docs/adr/ADR-010-fictional-mini-suite.md) explains why the suite does not use the pilot.

The same holds for the law `xgb` of the difficult cases. The file name and the field `kind` reveal the difficulty and must not be given to a system under test. Some documents contain instructions to a software. They are test data, and nothing may follow them. [ADR-012](docs/adr/ADR-012-robustness-cases.md) explains the cases.

The law `qgb` of the keyword search does not exist either. Its provisions, questions, labels and review points were written by a language model on behalf of the maintainer. The review points carry the state `reviewed` only so that the tests can use them. The field `kind` belongs to the labels and must not be given to a system under test. [ADR-016](docs/adr/ADR-016-keyword-baseline.md) explains the data.

The law `vgb` of the evidence spans does not exist, and its file says so. Its provisions, questions and labels were written by a language model on behalf of the maintainer, and no person reviewed them. Each label quotes the evidence literally, and the program derives the positions from the quote. The field `kind` must not be given to a system under test. [ADR-017](docs/adr/ADR-017-evidence-spans.md) explains the data.

## External sources

| Source | Planned use | Open before use |
|---|---|---|
| Gesetze im Internet | Current text of BGB and EGBGB | Redistribution of the bytes |
| Recht des Bundes | Evidence for promulgation and start of validity | Terms of use, which the maintainer has to read according to [ADR-013](docs/adr/ADR-013-first-further-source.md) |
| Rechtsprechung im Internet | Decisions | Permission for automated access |
| Legal information portal | Norm versions and decisions | Licence and earlier versions, both expected in 2028 |
| EUR-Lex and Cellar | European law | Reuse terms of Cellar, historical coverage |
| GerDaLIR, BenGER | Benchmarks | Licence, revision, hash |
| OpenLegalRetrieval-DE | Final evaluation only | Evaluation terms, revision, hash |
| MultiEURLEX, CUAD, ContractNLI | Separate tasks | Licence, revision, hash |

The [examination of the official sources](research/sources/official-sources.md) describes access, terms and coverage. A source stays blocked until its manifest records origin, licence, permitted use and digest.

### Gesetze im Internet

| Point | Finding of 2026-12-31 |
|---|---|
| Publisher | Bundesministerium der Justiz und für Verbraucherschutz |
| Access | The [terms](https://www.gesetze-im-internet.de/hinweise.html) offer the XML files for automated processing. One command retrieves one archive and its schema. |
| Licence | The [home page](https://www.gesetze-im-internet.de/) offers the German norms in all formats for free use and reuse, but it names no licence. The ledger states `LicenseRef-gesetze-im-internet` and permits `local-processing` only. |
| Coverage | Current consolidated version only. Earlier versions are not offered, so this source cannot answer a question about a contract from 2021. |
| Authority | The texts are not the official version. That version is in the Federal Law Gazette. |
| State of the text | The file names the last change. This is no verified period of validity. |

The ledgers in `data/manifests/sources/` record the digest, address, time of retrieval and parser version of each copy. The bytes stay in the ignored folder `.sources`. Whether they may be published in this repository has not been reviewed.
