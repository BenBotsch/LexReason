# ADR-014 Financed purchases in the case file

Status: accepted

Date: 2026-12-31

## Context

[Art. 229 § 71 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__71.html) concerns consumer credit and deliveries of goods linked to it. If such a relationship existed before 20 November 2026, the BGB and the EGBGB continue to apply in the version in force before that day. [Art. 229 § 72 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__72.html) submits contracts of sale concluded before 31 July 2026 to §§ 434 to 479 BGB in the version in force up to and including 22 July 2026.

For a linked sale from before 31 July 2026, both provisions therefore name a version of the same sections, and their days differ. The wording does not say which one takes precedence. For a linked sale between 31 July and 19 November 2026, only § 71 leads to an earlier version. The case format `legal-case@1` does not show whether a purchase was financed, so the selection cannot notice either case.

No wrong version can be selected today, because no version of a real provision is documented. The gap matters as soon as the first one is reviewed.

## Decision

1. **New fact.** `financed` states whether the price is paid wholly or partly with a loan or in instalments. It is `true`, `false` or unknown. Whether the contracts are linked under § 358 (3) BGB is a legal assessment, and the code never derives it from this fact.
2. **Second format.** `legal-case@2` contains the fact. Files in `legal-case@1` stay readable and are written without a change, and the fact counts as unknown there. The pilot, its split and its digest stay fixed.
3. **Check at the end.** The check concerns the BGB and the EGBGB for contracts concluded before 20 November 2026. It runs only when a version would otherwise be selected. An unknown or disputed answer leads to the reason `unknown_financing` and a question. A financed purchase leads to the reason `financed_purchase`. Existing reasons for an abstention stay the same, and so do the reference labels.
4. **No rule for § 71.** The order of §§ 71 and 72 is not decided here. It needs a review by a lawyer first.

## Considered alternatives

- Adding the fact to `legal-case@1` would change the digest of the pilot and invalidate its split.
- A transitional rule for § 71 with a higher or lower priority would decide the open legal question in code.
- A general warning in the documentation exists already, but nothing enforces it.

## Consequences

A financed purchase from before the key date never receives a version, even if both provisions lead to the same text. The user is asked one more question, but only when the answer matters. Purchases in instalments without interest may be asked about and rejected although § 71 does not cover them.

## Open points

- § 71 asks whether the relationship existed before the key date, and it does not name the day of the sale. A loan that was concluded later than the sale is not covered by this decision.
- The later start of § 434 (3) sentence 2 BGB between businesses stays open.

## Origin

[ADR-009](ADR-009-sections-in-the-scope.md) names the gap. The fact, the second format and the order of the check were new assumptions, and the maintainer accepted them on 2026-12-31.
