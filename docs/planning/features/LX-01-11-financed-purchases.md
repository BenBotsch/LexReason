---
id: LX-01-11
title: "Financed purchases in the case file"
epic: LX-01
status: done
priority: p1
owner: unassigned
depends_on: [LX-01-09]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-11 Financed purchases in the case file

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Prevent a version from being selected for a financed purchase while Art. 229 § 71 EGBGB may lead to another one.

## Scope

- Fact `financed` in the new format `legal-case@2`, while `legal-case@1` stays readable
- Check before a version of the BGB or the EGBGB is returned
- Reasons `unknown_financing` and `financed_purchase`

[ADR-014](../../adr/ADR-014-financed-purchases.md) contains the details.

## Not in scope

- A transitional rule for Art. 229 § 71 EGBGB and its order with § 72
- The assessment whether a loan and a sale are linked
- New cases in the pilot

The limits of the epic apply as well.

## Acceptance

- [x] A financed purchase from before 20 November 2026 leads to `financed_purchase` where a version would otherwise be selected
- [x] An unknown or disputed answer leads to `unknown_financing` and to a question for the fact
- [x] A purchase that was not financed and a contract from 20 November 2026 are selected as before
- [x] A file in `legal-case@1` is read and written without a change
- [x] The digest of the pilot, the gold label and both reports are unchanged

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `financed_purchase_abstains`
- `unknown_financing_asks`
- `financing_before_and_on_the_key_date`
- `case_format_1_round_trip`

## Expected artifacts

- `src/lexreason/case.py`
- `src/lexreason/versions.py`
- `research/temporal/limitations.md`

## Depends on

- [LX-01-09](LX-01-09-rule-for-the-reform-of-2026.md) Transitional rule for the reform of 2026

## Source

Art. 229 §§ 71 and 72 EGBGB in the confirmed copy. The guide does not mention these provisions.

## History

- 2026-12-31: Planned at the request of the maintainer. The feature stays an idea until ADR-014 is accepted. No implementation and no measurement yet.
- 2026-12-31: The maintainer accepted ADR-014. Added the fact, the format `legal-case@2` and the check. A case is written in the format that follows from its facts, and a file whose format and facts differ is rejected. If the day of the contract is unknown or disputed and another date decides, the selection asks for the contract first, unless the purchase is known not to be financed. ADR-014 does not mention this case. `robustness-case@1` rejects a later statement about a fact that its case file lacks.
- 2026-12-31: The tests named above pass, and the digest of the pilot, the gold label and both reports are unchanged. All versions in the tests are fictional. Nothing was measured, and no lawyer reviewed the check. The definition of done asks for no demo, model card or hardware here, because the feature adds no demo, model or measurement.
