---
id: LX-01-04
title: "Transitional rules and the first gold case"
epic: LX-01
status: planned
priority: p0
owner: unassigned
depends_on: [LX-01-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-04 Transitional rules and the first gold case

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Apply transitional law as an explicit rule with priority.

## Scope

- Rule for Art. 229 § 58 EGBGB, which refers contracts of sale concluded before 1 January 2022 to the earlier version
- Gold case on § 477 BGB
- Reason code `missing_historical_source`

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The current page of § 477 BGB never replaces the earlier version for a contract from 2021
- [ ] The result is `missing_historical_source` when the corpus lacks the documented earlier version
- [ ] A rule becomes binding only after review

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `transitional_rule_priority`
- `missing_historical_source`
- `unreviewed_rule_inactive`

## Expected artifacts

- `protocols/temporal/v1/protocol.yaml`

## Depends on

- [LX-01-03](LX-01-03-applicable-snapshot-or-abstain.md) Select the applicable source snapshot or abstain

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
