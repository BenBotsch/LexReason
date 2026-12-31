---
id: LX-01-01
title: "Case schema and constructed cases"
epic: LX-01
status: done
priority: p0
owner: unassigned
depends_on: [RK-01-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-01 Case schema and constructed cases

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Describe a dispute with facts, their origin and their state.

## Scope

- Case file with parties, roles, consumer status, new goods, contract date, transfer of risk, defect, communication, goals, evidence and missing documents
- Pilot with 20 constructed base cases and three date variants each
- Split by base case with all variants and by family of norm changes

## Not in scope

The limits of the epic apply.

## Acceptance

- [x] Contract date and delivery date remain distinct fields
- [x] A delivery date is not treated as a verified transfer of risk
- [x] The 60 examples are declared as 20 groups
- [x] Variants of one family never appear in two partitions

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `dates_remain_distinct`
- `family_split`

## Expected artifacts

- `data/synthetic_examples/`
- `protocols/temporal/v1/splits.json`

## Depends on

- [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) Schema export with valid, invalid and older examples

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Implemented the package `lexreason` with the case file and the temporal pilot. `sale-017.json` now uses the complete form. Its field `documents` became `evidence`, `goal` became `goals`, and the disputed point `cause_of_damage` became the fact `defect_cause`. The tests `test_dates_remain_distinct` and `test_family_split` cover the named criteria, and `tests/test_case.py` replaces the former `tests/test_examples.py`.
- 2026-12-31: The guide names one norm change only. Three further ones were read on the official site, so that a split by norm change is possible. [ADR-004](../../adr/ADR-004-temporal-pilot.md) records the choice, and [ADR-005](../../adr/ADR-005-pinned-contracts.md) records the pinned contracts of ResearchKit. Both wait for the maintainer.
- 2026-12-31: Checked a clean copy with the built package on Windows with Python 3.12 and 3.13 and on Linux with Python 3.12. Ruff, mypy, 77 tests, the planning check and `scripts/build_pilot.py --check` passed on all three. `pip-audit` found no known vulnerability in the locked packages, but it does not cover the contracts from the Git commit. Of 19 defects inserted one at a time, the tests noticed all 19, and the unchanged control run passed. The changed CI workflow has not run on GitHub yet.
- 2026-12-31: Points of the definition of done that do not apply are the comparison with a baseline, the published result, cancellation, the memory limit, the model card and the rollback, because there is no system, run or earlier version yet. Nothing has been measured. Contradictory cases and documents with irrelevant instructions are not part of this feature, and no feature covers them yet. No lawyer has reviewed the cases.
- 2026-12-31: The maintainer accepted ADR-004 and ADR-005. The feature is done.
