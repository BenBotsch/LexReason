---
id: LX-01-08
title: "Links between definitions, exceptions and footnotes"
epic: LX-01
status: done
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

- [x] Each link names its location in the snapshot
- [x] A link to an unknown address is reported and never guessed
- [x] An extracted link becomes binding only after review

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
- 2026-12-31: Implemented the extraction and the review state in `lexreason.links`, the footnotes in `lexreason.gii` and the command `links` in `scripts/sources.py`. The tests `test_link_has_location`, `test_unknown_target_reported` and `test_unreviewed_link_not_binding` cover the acceptance criteria. [ADR-011](../../adr/ADR-011-passage-links.md) records the forms of a reference and the addresses of footnotes and waits for the maintainer.
- 2026-12-31: Parsed the confirmed snapshots of BGB and EGBGB before and after the change. All former addresses, titles and texts are identical, so both snapshots stay valid without a new confirmation.
- 2026-12-31: A sample of the drafts from both laws was read. Terms in front of a list of sections, as in § 549 (2) BGB, were wrongly taken as definitions, "jenes Gesetzes" was not recognised as another law, and "des § 910 und des § 923" ended too early. All three were corrected. The sample was not annotated, so precision and recall are unmeasured.
- 2026-12-31: No link has been recorded or reviewed yet, and therefore none is binding. References without an address, references to other laws and letters in the long lists of §§ 308 and 309 BGB are reported and not linked.
- 2026-12-31: Points of the definition of done that do not apply are the comparison with a baseline, the published result, cancellation and the model card, because there is no system or run. The changed CI has not run on GitHub yet, and Linux was not checked.
- 2026-12-31: The maintainer accepted ADR-011. The feature is done. The unmeasured quality of the drafts and the sentences that are neither linked nor reported remain as known limits.
