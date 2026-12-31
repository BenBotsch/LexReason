---
id: LX-01-09
title: "Transitional rule for the reform of 2026"
epic: LX-01
status: done
priority: p0
owner: unassigned
depends_on: [LX-01-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-09 Transitional rule for the reform of 2026

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Prevent the current version of §§ 434 to 479 BGB from being applied to contracts of sale concluded before 31 July 2026.

## Scope

- Ranges of sections in the scope of a transitional rule
- Draft of a rule for Art. 229 § 72 EGBGB
- Order between this rule and the rule for Art. 229 § 58 EGBGB

## Not in scope

- Text of the version in force up to and including 22 July 2026
- Financed purchases under Art. 229 § 71 EGBGB
- The later start of § 434 (3) sentence 2 BGB for contracts between businesses

The limits of the epic apply as well.

## Acceptance

- [x] The rule covers §§ 434 to 479 BGB including the sections with letters between them, and it covers neither § 433 nor §§ 479a to 479g
- [x] A contract of 30 July 2026 falls under the rule, and a contract of 31 July 2026 does not
- [x] The rule for § 58 decides about a contract from 2021
- [x] The committed rule is a draft and leads to `unreviewed_rule`

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `range_of_sections`
- `reform_of_2026`
- `rule_of_2022_precedes_the_rule_of_2026`
- `invalid_ranges`

## Expected artifacts

- `data/transitional_rules.json`

## Depends on

- [LX-01-04](LX-01-04-transitional-rules.md) Transitional rules and the first gold case

## Source

[Art. 229 § 72 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__72.html) in the confirmed copy. The guide does not mention this provision.

## History

- 2026-12-31: Created at the request of the maintainer after the provision was found during LX-01-04.
- 2026-12-31: Added ranges of sections and the draft of the rule. [ADR-009](../../adr/ADR-009-sections-in-the-scope.md) records the assumptions.
- 2026-12-31: The maintainer accepted ADR-009. The review of the rule is still open, so the feature stays in review.
- 2026-12-31: Changed the ID from LX-01-07 to LX-01-09 before the first push, because another planned feature uses LX-01-07.
- 2026-12-31: The maintainer reviewed the rule against the wording of § 72 in the confirmed copy and declared it reviewed. No lawyer reviewed it. The review is a new record and the draft stays as its predecessor, so the last acceptance criterion describes the state before the review. `test_review_of_the_rule_of_2026` covers both states.
- 2026-12-31: A contract from 2022 up to and including 30 July 2026 now leads to `missing_historical_source`, because the earlier version is not documented. Financed purchases and the later start of the rule on repairability between businesses are still not noticed. The case file should state whether a purchase was financed before the first earlier version is reviewed. The feature is done.
