# ADR-008 Transitional rules before validity

Status: accepted

Date: 2026-12-31

## Context

[ADR-007](ADR-007-version-selection.md) compares the day of a fact with periods of validity and excludes transitional rules. It also leaves open how an earlier version is documented. Art. 229 § 58 EGBGB submits contracts of sale concluded before 1 January 2022 to the EGBGB and the BGB in the version in force up to and including 31 December 2021. This is a fixed day and not the day of the contract.

## Decision

`lexreason.transitions.TransitionalRule` describes one provision, and `data/transitional_rules.json` contains the records. `select_version` examines the rules before any period of validity.

| Part of a rule | Fields |
|---|---|
| Scope | `laws`, `jurisdiction` |
| Controlling event | `date_key` |
| Condition | The day of the event lies before `before` and not before `checked_from` |
| Target version | The version in force on `as_of` |
| Cited location | `provision` and `snapshot` |

1. **The rule names the controlling event.** If the caller names the delivery and a rule depends on the contract, the contract decides. If its date is unknown or disputed, the result is a question about the contract, even if a version matches the delivery.
2. **The highest priority decides.** Rules are examined in descending order of their number, and the first one whose key date lies after the day of the event decides. A rule with an earlier key date gets the higher number, because § 58 refers to an EGBGB that already contained the older transitional provisions. Two rules with the same number that both apply lead to `conflicting_rules`.
3. **Only a reviewed rule is binding.** A draft that would decide leads to `unreviewed_rule`. The selection does not fall back to the validity, because that would ignore a known doubt. Only the maintainer declares a rule reviewed. The review is a new record of the same rule and ends the `known_to` of the draft.
4. **A rule has a checked period.** For an event before `checked_from` the result is `unreviewed_rule` as well, because an older provision could take precedence. The rule for § 58 starts on 1 October 2021, the key date of Art. 229 § 60 EGBGB. Earlier contracts need rules of their own.
5. **A missing earlier text has its own reason.** If a rule leads to an earlier day and no known record covers it, or its text is not active, the result is `missing_historical_source`. Without a rule, the reasons of ADR-007 stay unchanged.
6. **An earlier version needs its own source.** It is documented by a reviewed record whose text is the active snapshot of a source for that earlier version. The ledgers of Gesetze im Internet offer the current text only and cannot supply it.

A selection states the rule that led to it.

## Consequences

The result for the [gold case](../../data/labels/gold-cases.json) with a contract of 29 December 2021 is `missing_historical_source` with the reviewed rule. At a time when the rule was a draft, it is `unreviewed_rule`. The current § 477 BGB is not selected in either case.

A rule for contracts of sale can be used only because the case format `legal-case@1` describes nothing else. A format with other types of contract needs a further field in the scope.

Each new activation of the EGBGB makes a rule unavailable with `missing_source`, until a person has checked the provision in the new copy.

**Art. 229 § 72 EGBGB is not covered.** The confirmed copy contains this newer provision. It submits contracts of sale concluded before 31 July 2026 to the EGBGB and §§ 434 to 479 BGB in the version in force up to and including 22 July 2026. The current § 477 BGB therefore does not apply automatically to a contract from 2022 to July 2026. No result is wrong today, because no real version is recorded. A rule for § 72 is needed before the current version of one of these sections is recorded and before the variants on the key date of 2022 receive reference labels.

## Origin

The provision, the gold case, the review and `missing_historical_source` come from [chapter 5](../source/05-lexreason.md) of the guide. The order of the rules, the checked period, `unreviewed_rule`, `conflicting_rules` and the abstention for a draft are new. The maintainer accepted them on 2026-12-31.
