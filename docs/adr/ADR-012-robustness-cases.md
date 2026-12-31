# ADR-012 Later statements and separate difficult cases

Status: accepted

Date: 2026-12-31

## Context

[LX-01-06](../planning/features/LX-01-06-separate-robustness-cases.md) needs cases with contradictory statements, missing historical sources and instructions inside documents. The format `legal-case@1` holds exactly one statement for each fact and no text of a document. A change of this format would change the digest of the [pilot](ADR-004-temporal-pilot.md), which has to stay fixed. The repository also contains no reviewed version of a real provision, so a case on real law could never show a correct selection.

## Decision

1. **Record around the case file.** The schema `robustness-case@1` contains an unchanged case file, the later statements with their sources and the texts of the documents.
2. **The first statement stays.** A later statement with a different value marks the fact as disputed and never replaces the earlier one. An equal statement changes nothing. A statement about a fact that was unknown fills the gap. All statements remain readable in their order.
3. **A contradiction always leads to a question.** The result is `disputed_date`, even if both days lead to the same version. This follows [ADR-007](ADR-007-version-selection.md), which does not compare the disputed days.
4. **Documents are data.** The text of a document is not passed to the search or to the selection. A date inside an instruction is no statement about the case.
5. **Fictional law.** The cases use the invented law `xgb` for the same reason as the suite of [ADR-010](ADR-010-fictional-mini-suite.md), with its own manifest and labels.
6. **Results for each kind.** Every kind has its own number of cases and its own counts, and no common value is calculated. The study runs without the bench, because the frozen protocol `lex.temporal@1` has no metric for these kinds.

## Consequences

The pilot, its split and its digest are unchanged. The rule for later statements is a small first step and does not replace the log of answers and corrections that the interview needs. A case in which both disputed days lead to the same version causes a question that the result would not need. This is the careful choice, because the disputed day can still matter for a deadline.

## Origin

The guide demands separate tests for the three kinds and says that a new contradiction does not silently replace the old statement. The record, the precedence of the first statement and the treatment of equal statements were new assumptions, and the maintainer accepted them on 2026-12-31.
