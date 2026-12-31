# Data card

The repository contains constructed cases only. They describe no real person and no real contract, and they contain no names. No external dataset has been downloaded.

## Constructed cases

| Data | Content |
|---|---|
| `data/synthetic_examples/sale-017.json` | Single example of the case file from the guide. It is not part of the pilot. |
| `data/synthetic_examples/temporal/` | 20 base cases without a contract date, five for each norm change |
| `data/norm_changes.json` | Four transitional provisions with key date, source and day of retrieval |
| `data/manifests/lex-temporal-pilot.json` | Manifest with digest, licence and permitted uses |
| `protocols/temporal/v1/splits.json` | Split into development and test |

Each base case has three variants, with a contract on the day before the key date, on the key date and on an unknown date. The 60 examples are therefore 20 groups and never 60 independent cases. A norm change is never spread over two partitions, and each partition contains two of them.

The texts are in German, because they are used to search German law. The cases were written by a language model on behalf of the maintainer and have not been reviewed by a lawyer. They state no expected result. They show whether a system handles dates correctly, and they do not prove legal quality.

The identifier, the family, the file name and the norm change reveal how a case was built and must not be given to a system under test. [ADR-004](docs/adr/ADR-004-temporal-pilot.md) explains the selection.

## External sources

| Source | Planned use | Open before use |
|---|---|---|
| Gesetze im Internet, Recht des Bundes | Norm versions | Permitted access, historical coverage |
| Rechtsprechung im Internet | Decisions | Permitted access, licence, anonymisation |
| EUR-Lex and Cellar | European law | Permitted access, reuse terms |
| GerDaLIR, BenGER | Benchmarks | Licence, revision, hash |
| OpenLegalRetrieval-DE | Final evaluation only | Evaluation terms, revision, hash |
| MultiEURLEX, CUAD, ContractNLI | Separate tasks | Licence, revision, hash |

A source stays blocked until its manifest records origin, licence, permitted use and digest.
