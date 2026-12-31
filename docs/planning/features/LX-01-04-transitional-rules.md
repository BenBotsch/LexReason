---
id: LX-01-04
title: "Transitional rules and the first gold case"
epic: LX-01
status: done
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
- Rule with the fields scope, controlling event, condition, target version and cited span
- Gold case on § 477 BGB
- Reason code `missing_historical_source`

## Not in scope

The limits of the epic apply.

## Acceptance

- [x] The current page of § 477 BGB never replaces the earlier version for a contract from 2021
- [x] The result is `missing_historical_source` when the corpus lacks the documented earlier version
- [x] A rule becomes binding only after review
- [x] A current search hit is used only after the rule has determined the controlling event

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `transitional_rule_priority`
- `missing_historical_source`
- `unreviewed_rule_inactive`
- `controlling_event_first`

## Expected artifacts

- `protocols/temporal/v1/protocol.yaml`

## Depends on

- [LX-01-03](LX-01-03-applicable-snapshot-or-abstain.md) Select the applicable source snapshot or abstain

## Source

[Chapter 5](../../source/05-lexreason.md) of the guide and section 2 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Added the fields of a rule and the priority of the controlling event from the LexReason guide. The reason codes of its reference test differ from ADR-007, see the [extraction](../guide-extraction.md#differences-from-the-guide).
- 2026-12-31: `lexreason.transitions` reads transitional rules, and `select_version` examines them before the validity. The rule names scope, controlling event, condition, target version and location. The contract date is asked for even if only the delivery is known, which `controlling_event_first` tests. The order of this question among further questions of the interview belongs to [LX-03-01](LX-03-01-legal-question-policy.md). [ADR-008](../../adr/ADR-008-transitional-rules.md) records the new assumptions and waits for the maintainer.
- 2026-12-31: The rule for Art. 229 § 58 EGBGB is a draft, so the gold case currently leads to `unreviewed_rule`. The test with a reviewed copy of the rule leads to `missing_historical_source`, with an empty corpus and with the current version only. The reason codes of ADR-007 were kept.
- 2026-12-31: The confirmed copy of the EGBGB contains Art. 229 § 72, which concerns contracts of sale before 31 July 2026. This rule is outside the scope of the feature and is described as a gap in ADR-008.
- 2026-12-31: `protocol.yaml` is written in JSON syntax, which is valid YAML and needs no further dependency. The class `Protocol` in the current state of ResearchKit read it without an error. This check is not part of the test suite, because version 0.1.0 of the contracts lacks the class. The metric for correct abstention is new and unmeasured, as is the accuracy.
- 2026-12-31: Ruff, mypy, 174 tests, the planning check and the check of the pilot passed with the built package on clean copies under Windows with Python 3.12 and 3.13 and under Linux with Python 3.12. The tests noticed all 31 inserted defects, and the control run without a defect passed.
- 2026-12-31: The maintainer accepted ADR-008, reviewed the rule for contracts from 1 October 2021 to 31 December 2021 and closed the feature. The committed rule now leads to `missing_historical_source` in the gold case. The review is a second record, so the state before it can be repeated.
