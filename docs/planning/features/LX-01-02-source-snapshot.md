---
id: LX-01-02
title: "Unchanged source snapshots with quarantine"
epic: LX-01
status: done
priority: p0
owner: unassigned
depends_on: [LX-01-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-02 Unchanged source snapshots with quarantine

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Keep the exact bytes that a statement relies on.

## Scope

- Bytes, URL, retrieval time, publisher, digest and parser version
- One connector per source with documented access terms and historical coverage
- Quarantine when the source schema changes
- Stable addresses for article, paragraph, sentence and number

## Not in scope

The limits of the epic apply.

## Acceptance

- [x] Only confirmed snapshots are active
- [x] A changed source schema leads to quarantine
- [x] The previous snapshot stays available for a rollback

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `schema_change_quarantined`
- `unconfirmed_not_active`
- `rollback_snapshot`

## Expected artifacts

- `data/manifests/`

## Depends on

- [LX-01-01](LX-01-01-case-schema-and-fixtures.md) Case schema and constructed cases

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Implemented the ledger and the store in `lexreason.snapshots`, the connector for Gesetze im Internet in `lexreason.gii` and the command line `scripts/sources.py`. The tests `test_schema_change_quarantined`, `test_unconfirmed_not_active` and `test_rollback_snapshot` cover the acceptance criteria. [ADR-006](../../adr/ADR-006-source-snapshots.md) records the states, the storage and the addresses and waits for the maintainer.
- 2026-12-31: Retrieved the current files of BGB and EGBGB. The parser accepted both and found 2,524 and 482 provisions. Section 477 BGB and Art. 229 § 58 EGBGB can be read below their addresses. Both snapshots are `pending`, because only the maintainer confirms them. The bytes are not committed.
- 2026-12-31: The first version of the sentence rule did not finish on the EGBGB, because a regular expression searched back exponentially. It was replaced by a check of the last words, and both files are now parsed in less than one second. A test covers long enumerations.
- 2026-12-31: Checked clean copies with the built package on Windows with Python 3.12 and 3.13 and on Linux with Python 3.12. Ruff, mypy, all tests, the planning check and the check of the pilot passed on all three. The tests noticed 25 of 26 defects that were inserted one at a time. The missed one concerned editorial notes in the full text of a provision. The test was extended and now notices it.
- 2026-12-31: The scope is covered for one site only. The other sources in the data card have no connector and stay blocked. Sentence numbers are derived and were not compared with an official count. The links between definitions, exceptions and footnotes, which the architecture mentions, are not part of this feature. The connector offers no historical versions, so the earlier version of § 477 BGB is still missing.
- 2026-12-31: Points of the definition of done that do not apply are the comparison with a baseline, the published result, cancellation and the model card, because there is no system or run yet. The memory limit is covered by the maximum size of a file only. The changed CI has not run on GitHub yet.
- 2026-12-31: The maintainer accepted ADR-006 and had both snapshots confirmed, BGB with revision 20261222215511 and EGBGB with revision 20261119215516. The feature is done.
