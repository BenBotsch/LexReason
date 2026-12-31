---
id: LX-01-08
title: "Links between definitions, exceptions and footnotes"
epic: LX-01
status: ready
priority: p1
owner: unassigned
depends_on: [LX-01-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-08 Links between definitions, exceptions and footnotes

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Find the definitions, exceptions and footnotes that belong to a passage.

## Scope

- Links from a passage to definitions, exceptions and footnotes with location and review status
- Stable addresses as source and target of a link

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Each link names its location in the snapshot
- [ ] A link to an unknown address is reported and never guessed
- [ ] An extracted link becomes binding only after review

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `link_has_location`
- `unknown_target_reported`
- `unreviewed_link_not_binding`

## Expected artifacts

- `src/lexreason/`

## Depends on

- [LX-01-02](LX-01-02-source-snapshot.md) Unchanged source snapshots with quarantine

## Source

Section 1 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the LexReason guide. No implementation and no measurement yet.
