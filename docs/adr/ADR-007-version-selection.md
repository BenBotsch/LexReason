# ADR-007 Selection of versions and its reasons for abstention

Status: accepted

Date: 2026-12-31

## Context

[ADR-001](ADR-001-half-open-validity.md) requires half-open intervals and abstention. It leaves open which date counts, who vouches for an interval, how a version relates to a [snapshot](ADR-006-source-snapshots.md) and what happens when several problems occur together.

## Decision

`lexreason.versions.select_version` names one version of one exact address, or one reason. The caller names the fact whose day decides, for example the contract or the delivery. There is no default and no fallback to another date.

A reported date is sufficient, because a constructed case file is a draft and contains no verified facts. The result states whether the date was reported or verified, and it is conditional on a reported one. A deadline still needs a verified date.

A version record names its period of validity, the time during which the record was in use, the snapshot with its text and the evidence for the interval. A person has to review the interval. Nothing is derived from the note of the source about the last change. A corrected record replaces an earlier one by ending its `known_to`, so an earlier state of knowledge can be repeated.

The checks run in this order, and the first one that applies gives the reason.

| Reason | Condition | Question to the user |
|---|---|---|
| `unknown_date` | The fact has no day | yes |
| `disputed_date` | The parties disagree about the day | yes |
| `missing_version` | No known record of this address contains the day | no |
| `unreviewed_version` | Only unreviewed records contain the day | no |
| `overlapping_versions` | More than one reviewed record contains the day | no |
| `missing_source` | The snapshot of the only record was not active at the time in question | no |

An unreviewed record next to a reviewed one is ignored. An unknown date leads to a question even if only one version is recorded, because a missing record would otherwise look like a certain result.

## Consequences

The current text never stands in for an earlier version. Each new activation of a source makes the versions that refer to its former snapshot unavailable, until a person has recorded them again for the new one. A site that offers only the current text can therefore never supply an earlier version, even if an old copy of it was confirmed once. This is strict, and [LX-01-04](../planning/features/LX-01-04-transitional-rules.md) has to decide how an earlier version is documented.

Transitional rules are not part of the selection. A provision whose applicable version depends on such a rule must not be selected by its validity alone.

## Origin

The inputs, the outputs and the abstention come from [chapter 5](../source/05-lexreason.md) and [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide. The use of reported dates, the review of intervals, the binding to active snapshots and the order of the reasons are new. The maintainer accepted them on 2026-12-31.
