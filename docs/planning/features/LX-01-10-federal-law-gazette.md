---
id: LX-01-10
title: "Connector for the Federal Law Gazette"
epic: LX-01
status: blocked
priority: p1
owner: unassigned
depends_on: [LX-01-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-10 Connector for the Federal Law Gazette

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Prove with an official source when an amendment was promulgated and when it takes effect.

## Scope

- Connector for named issues of the Federal Law Gazette from 2023, under the rules of [ADR-006](../../adr/ADR-006-source-snapshots.md) and [ADR-013](../../adr/ADR-013-first-further-source.md)
- First issue: the law on the right to repair of 2026
- Record of the promulgation and of the provision on the start of validity with its location in the issue

## Not in scope

- Reconstruction of a consolidated version from amending instructions
- Issues from before 2023
- Retrieval of all issues

The limits of the epic apply as well.

## Acceptance

- [ ] The maintainer has read the terms of use, and their result is documented before the first retrieval
- [ ] The number of the first issue is verified against the gazette
- [ ] Two requests are at least 30 seconds apart
- [ ] An unexpected file type or a changed structure leads to quarantine
- [ ] An issue alone never becomes a version that the selection can use

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `gazette_schema_change_quarantined`
- `gazette_waits_between_requests`
- `gazette_is_no_version`

## Expected artifacts

- `src/lexreason/`
- `data/manifests/sources/`
- `DATA_CARD.md`

## Depends on

- [LX-01-02](LX-01-02-source-snapshot.md) Unchanged source snapshots with quarantine

## Source

[Examination of the official sources](../../../research/sources/official-sources.md) and section 1 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Split from [LX-01-07](LX-01-07-further-source-connectors.md) after the maintainer accepted ADR-013. The feature is blocked until the maintainer has read the [terms of use](https://www.recht.bund.de/de/serviceseiten/nutzungshinweise/nutzungshinweise_node.html), because `robots.txt` closes that page to software.
