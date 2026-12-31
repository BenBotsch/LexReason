# ADR-015 Later start of repairability between businesses

Status: accepted

Date: 2026-12-31

## Context

[Art. 229 § 72 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__72.html) has two sentences. The first one submits contracts of sale concluded before 31 July 2026 to the earlier version, and a reviewed rule covers it. The second one concerns the new rule in [§ 434 (3) sentence 2 BGB](https://www.gesetze-im-internet.de/bgb/__434.html), which counts repairability among the other characteristics of the goods. For contracts of sale between businesses, the new rule applies only if they are concluded after 31 December 2027.

For such a contract from 31 July 2026 up to and including 31 December 2027, the current version of § 434 therefore applies without this part of one sentence. The selection names whole versions, so it would name the current one without a warning. [ADR-009](ADR-009-sections-in-the-scope.md) names this gap.

No wrong version can be selected today, because no version of a real provision is documented. The gap matters as soon as the current version of § 434 is reviewed.

## Decision

1. **Existing facts.** The check uses `buyer_status`, `seller_status` and `contract_date`. The case format does not change.
2. **Affected addresses.** The check concerns every address whose text contains the sentence. These are `bgb/par-434`, `bgb/par-434/abs-3` and `bgb/par-434/abs-3/satz-2`. Other paragraphs and sentences of § 434 are selected as before.
3. **Affected contracts.** The check concerns contracts from 31 July 2026 up to and including 31 December 2027. It has no effect if one party is known to be a consumer and this status is undisputed.
4. **Result.** If both parties are businesses, the selection abstains with the reason `partly_applicable_version`. If the answer depends on an unknown or disputed status, the reason is `unknown_status`, and the selection asks for this status. If both are open, it asks for the buyer first. If the day of the contract is unknown or disputed, it asks for this day first.
5. **Order.** The check runs only when a version would otherwise be selected, and after the check of [ADR-014](ADR-014-financed-purchases.md). Existing reasons for an abstention stay the same, and so do the reference labels.

## Considered alternatives

- A version with a note about the sentence that does not apply would be more useful to the reader. Nothing processes such a note yet, so it could be overlooked. The earlier wording that applies instead is not documented either.
- A transitional rule cannot express the limit, because a rule refers to the law of an earlier day for whole sections and depends on a date only. A new schema for a single sentence would be premature.
- A check of all addresses in § 434 would also reject paragraphs whose text is not affected.

## Consequences

A contract between businesses from this period never receives a version of the whole § 434, even if repairability does not matter in the dispute. Contracts with a consumer are not affected, apart from a question if no status is certain.

## Open points

- The check follows the wording of the confirmed copy. The reasons given by the legislator were not examined, and no lawyer reviewed the reading that contracts with a consumer fall under the new rule from 31 July 2026.
- Other provisions refer to § 434, for example §§ 453 and 477 BGB. Their own text is not affected, so the check does not notice that the referenced sentence may not apply.
- The status is a statement of the user. Whether a person acted as a business under § 14 BGB is a legal assessment.

## Origin

The provision is not part of the guide. The addresses, the reasons and the order of the check were new assumptions, and the maintainer accepted them on 2026-12-31.
