---
id: LX-01-12
title: "Later start of repairability between businesses"
epic: LX-01
status: done
priority: p1
owner: unassigned
depends_on: [LX-01-11]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-12 Later start of repairability between businesses

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Prevent the current version of § 434 BGB from being selected without a warning for contracts between businesses to which one of its sentences does not fully apply yet.

## Scope

- Check before a version of § 434 BGB, its paragraph 3 or sentence 2 of this paragraph is returned
- Reasons `partly_applicable_version` and `unknown_status`
- Question for the status of the buyer or the seller

[ADR-015](../../adr/ADR-015-repairability-between-businesses.md) contains the details.

## Not in scope

- A selection of single sentences from different versions
- Provisions that only refer to § 434 BGB
- The assessment whether a party acted as a business
- A change of the case format or new cases in the pilot

The limits of the epic apply as well.

## Acceptance

- [x] A contract between businesses from 31 July 2026 up to and including 31 December 2027 leads to `partly_applicable_version` where a version of an affected address would otherwise be selected
- [x] A contract of 30 July 2026 and a contract of 1 January 2028 are selected as before
- [x] A contract with a party that is certainly a consumer is selected as before
- [x] An unknown or disputed status leads to `unknown_status` and a question if the answer matters
- [x] An unknown or disputed day of the contract leads to a question for this day if the answer matters
- [x] Other addresses in § 434 BGB are selected as before
- [x] The digest of the pilot, the gold label and both reports are unchanged

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `contract_between_businesses_abstains`
- `repairability_on_the_key_dates`
- `consumer_is_not_affected`
- `unknown_status_asks`
- `repairability_needs_the_day_of_the_contract`
- `other_parts_of_section_434`

## Expected artifacts

- `src/lexreason/versions.py`
- `research/temporal/limitations.md`

## Depends on

- [LX-01-11](LX-01-11-financed-purchases.md) Financed purchases in the case file

## Source

Art. 229 § 72 sentence 2 EGBGB and § 434 (3) sentence 2 BGB in the confirmed copies. The guide does not mention this provision.

## History

- 2026-12-31: Planned at the request of the maintainer after reading both provisions in the confirmed copies. The feature stays an idea until ADR-015 is accepted. No implementation and no measurement yet.
- 2026-12-31: The maintainer accepted ADR-015. Added the check and both reasons. A selection now names an open fact that is not a date in `open_fact`, and the question about the financing uses the same field.
- 2026-12-31: The tests named above pass, and the digest of the pilot, the gold label and both reports are unchanged. All versions in the tests are fictional. Nothing was measured, and no lawyer reviewed the check. The definition of done asks for no demo, model card or hardware here, because the feature adds no demo, model or measurement. The tests ran on Windows only, and the run on Linux follows in CI after a push.
