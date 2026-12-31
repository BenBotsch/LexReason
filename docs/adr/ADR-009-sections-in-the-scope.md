# ADR-009 Sections in the scope of a transitional rule

Status: accepted

Date: 2026-12-31

## Context

[ADR-008](ADR-008-transitional-rules.md) limits the scope of a rule to whole laws. Art. 229 § 72 EGBGB submits contracts of sale concluded before 31 July 2026 to the whole EGBGB, but only to §§ 434 to 479 BGB, in the version in force up to and including 22 July 2026. A rule for the whole BGB would apply an earlier version to sections that the provision does not mention.

## Decision

This record supplements ADR-008, which stays in force.

1. **Ranges of sections.** `sections` names a law with the first and the last section, and both are included. A section with a letter follows its number. The range therefore contains §§ 445a and 475e, and it does not contain §§ 479a to 479g, which the confirmed copy of the BGB lists after § 479. A paragraph or a sentence belongs to its section.
2. **New schema.** The field exists in `transitional-rules@2` only. The records of the rule for § 58 received an empty list, and their meaning is unchanged.
3. **Rule for § 72.** It has the key date 31 July 2026, the reference day 22 July 2026 and a lower priority than § 58. Its checked period starts on 1 January 2022, because § 58 decides about earlier contracts. The committed record is a draft.

## Checked provisions

The confirmed copy of the EGBGB was searched for later provisions that could take precedence for contracts of sale from 1 January 2022. Art. 229 §§ 59 to 70 concern other sections or other subjects. Two points remain.

- **Financed purchases.** Art. 229 § 71 EGBGB concerns consumer credit and deliveries of goods linked to it, with the key date 20 November 2026. The case format does not state whether a purchase was financed. The rule must not be used for a financed purchase.
- **Repairability.** According to the second sentence of § 72, the new rule in § 434 (3) sentence 2 BGB applies to contracts between businesses only if they are concluded after 31 December 2027. This limits one sentence within the current version. The selection names versions only, so it does not notice this limit.

## Consequences

A question about §§ 434 to 479 BGB or about the EGBGB leads to `unreviewed_rule` for a contract from 2022 up to and including 30 July 2026, as long as the rule is a draft. After a review it leads to `missing_historical_source`, until an earlier version is documented. The variants of the pilot on the key date 1 January 2022 belong to these cases, which matters for their future reference labels.

## Origin

The provision is not part of the guide. It was found in the confirmed copy of the EGBGB, and the maintainer asked for a draft of the rule on 2026-12-31. The form of the range, the priority and the checked period were new assumptions, and the maintainer accepted them on 2026-12-31. The review of the rule itself is still open.
