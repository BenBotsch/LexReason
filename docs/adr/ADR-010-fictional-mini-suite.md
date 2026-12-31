# ADR-010 Mini suite on a fictional law and packages from one commit

Status: accepted

Date: 2026-12-31

## Context

[LX-01-05](../planning/features/LX-01-05-temporal-mini-suite.md) is the first study of this repository. It asks for a comparison of hybrid search with and without temporal selection on published wheels. Three facts prevent this form.

- The repository contains no reviewed version of a real provision, so the selection abstains for every dated case of the [pilot](ADR-004-temporal-pilot.md).
- Hybrid search is planned in [LX-02-02](../planning/features/LX-02-02-dense-and-rrf.md) and does not exist yet.
- The packages of ResearchKit are not on PyPI, and the version pinned in [ADR-005](ADR-005-pinned-contracts.md) does not contain the bench.

## Decision

1. **Fictional law.** The suite uses the invented law `mgb` with its own questions and labels in `data/synthetic_examples/temporal_suite/`. It tests the mechanics and makes no statement about legal quality. The pilot and its test partition are not used.
2. **Keyword search.** Both variants share one simple keyword search and differ only in the temporal selection. The comparison of hybrid search on reviewed real versions belongs to [LX-02-03](../planning/features/LX-02-03-temporal-and-graph.md).
3. **Two partitions.** `applicable_version_accuracy@1` counts cases with an applicable version, and `correct_abstention_rate@1` counts cases without one. The bench takes the mean over a whole partition, so each kind has its own partition and its own study.
4. **Correct abstention.** An abstention is correct only with the reason of the label. An answer, another reason and a failure are misses. `protocols/temporal/v1/metrics.yaml` records this reading, and the frozen protocol is unchanged.
5. **One commit for three packages.** Contracts, bench and testkit come from the commit `03fd9ef3f23b1a433a46b0edb95c9024e8cbba84` of ResearchKit. This replaces the pin of ADR-005 and keeps its reasoning. Bench and testkit are development dependencies, so the package `lexreason` requires the contracts only.

## Findings about the bench

These points concern ResearchKit 0.2.0.dev0 and matter for LX-02-03.

- A metric cannot exclude cases of its partition, although the protocol defines a population for each metric.
- A grader sees neither the reason of an abstention nor whether the strategy abstained or failed. The report therefore counts correct abstentions from the stored predictions.
- The bench expects the digest of the data files as the digest of a dataset. The manifest of the pilot uses another digest, so the bench cannot use this manifest unchanged.

## Consequences

The suite runs offline in each pull request, and a change of the data, the strategies or the packages shows up as a difference to the committed report. The commit is a development state without a release. LX-01-05 stays in review until the packages are published as wheels.

## Origin

The guide proposes the dataset name `lexreason-fixtures@1` and says that the fixtures only test the mechanics. The maintainer chose the fictional law, the keyword search and the pinned commit on 2026-12-31. The two partitions and the reading of a correct abstention were new assumptions, and the maintainer accepted them on 2026-12-31.
