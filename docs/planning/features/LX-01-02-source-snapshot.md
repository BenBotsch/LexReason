---
id: LX-01-02
title: "Unchanged source snapshots with quarantine"
epic: LX-01
status: planned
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

- [ ] Only confirmed snapshots are active
- [ ] A changed source schema leads to quarantine
- [ ] The previous snapshot stays available for a rollback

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
