# ADR-011 Links from explicit references only

Status: accepted

Date: 2026-12-31

## Context

[LX-01-08](../planning/features/LX-01-08-passage-links.md) links a passage with its definitions, exceptions and footnotes. German laws state many of these relations without a reference. A term is defined once and used in hundreds of sentences, and "Dies gilt nicht" names no rule. A program that fills such gaps would guess.

## Decision

1. **Explicit references.** A link needs a reference to an address in the text. An exception is "abweichend von" followed by a reference, or a reference followed by "gilt nicht", "ist nicht anzuwenden" or "findet keine Anwendung". A definition is "im Sinne des" followed by a reference, or a term with a reference to one section in brackets. A footnote names its passage at its start, and a footnote without a reference belongs to its provision.
2. **Direction.** The source is the passage that a reader starts with. The target is its definition, its exception or its footnote. The sentence that contains an exception is therefore the target, and the rule that it limits is the source.
3. **Location.** Each link names the snapshot, the address of the text that states it and the first and last character. The record contains no text of the law, because the redistribution of the texts has not been reviewed.
4. **No guess.** A reference counts only if it leads to exactly one address. If a law leaves out the sentence, as in "Absatz 2 Nummer 3", the number has to be unique in its paragraph. Everything else is reported with one of the reasons `unknown_address`, `ambiguous_address`, `other_law`, `other_version`, `unreadable_reference` and `implicit_reference`. If one reference of a list is unclear, the whole list is reported.
5. **Review.** The extraction creates drafts only. `binding_links` returns reviewed links of exactly the snapshot that they name, so a new snapshot needs a new review. A link of a paragraph also holds for its sentences.
6. **Footnotes.** They have addresses such as `bgb/par-204/fn-1`, numbered by their position. They are no part of the law. The texts and addresses that existed before are unchanged, so the parser version stays `gii-norm@1`, and the confirmed snapshots stay valid. This extends [ADR-006](ADR-006-source-snapshots.md), which left footnotes out.

## Consequences

Many real relations are missing, and the absence of a link never shows that a passage has no exception. "Es sei denn" and "mit Ausnahme" stand inside the sentence that they limit and lead to no link. A reference to another law, such as from the EGBGB to the BGB, is reported and not linked. If other words stand between a reference and "gilt nicht", such as the name of another law or "Halbsatz 2", the sentence is neither linked nor reported.

A draft can be wrong. "Ansprüche nach § 5 gelten nicht" has the form of an exception to § 5, and "im Sinne des" can refer to a rule that defines nothing. The share of wrong and missing links has not been measured.

## Origin

The guide asks for the links, their location and their review. The forms of a reference, the direction, the reasons and the addresses of footnotes were new assumptions, and the maintainer accepted them on 2026-12-31.
