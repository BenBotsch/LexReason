---
id: LX-01
title: "Norm snapshots and key dates"
status: in_progress
priority: p0
depends_on: [RK-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01 Norm snapshots and key dates

## Goal

Select the version of a norm that applies to the case date, or abstain with a reason.

## Acceptance

Cases before, on and after the key date as well as an unknown date and a missing snapshot are covered.

## Not in scope

No legal advice, no real case files and no calculation of deadlines while the relevant event is unclear.

## Depends on

- [RK-02](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/epics/RK-02-offline-runner.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [LX-01-01](../features/LX-01-01-case-schema-and-fixtures.md) | Case schema and constructed cases | [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) |
| [LX-01-02](../features/LX-01-02-source-snapshot.md) | Unchanged source snapshots with quarantine | [LX-01-01](../features/LX-01-01-case-schema-and-fixtures.md) |
| [LX-01-03](../features/LX-01-03-applicable-snapshot-or-abstain.md) | Select the applicable source snapshot or abstain | [LX-01-02](../features/LX-01-02-source-snapshot.md), [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) |
| [LX-01-04](../features/LX-01-04-transitional-rules.md) | Transitional rules and the first gold case | [LX-01-03](../features/LX-01-03-applicable-snapshot-or-abstain.md) |
| [LX-01-05](../features/LX-01-05-temporal-mini-suite.md) | Offline mini suite and first report | [LX-01-04](../features/LX-01-04-transitional-rules.md) |
| [LX-01-06](../features/LX-01-06-separate-robustness-cases.md) | Separate cases for contradictions, missing sources and foreign instructions | [LX-01-04](../features/LX-01-04-transitional-rules.md) |
| [LX-01-07](../features/LX-01-07-further-source-connectors.md) | Connectors for decisions and further official sources | [LX-01-02](../features/LX-01-02-source-snapshot.md) |
| [LX-01-08](../features/LX-01-08-passage-links.md) | Links between definitions, exceptions and footnotes | [LX-01-02](../features/LX-01-02-source-snapshot.md) |
| [LX-01-09](../features/LX-01-09-rule-for-the-reform-of-2026.md) | Transitional rule for the reform of 2026 | [LX-01-04](../features/LX-01-04-transitional-rules.md) |
| [LX-01-10](../features/LX-01-10-federal-law-gazette.md) | Connector for the Federal Law Gazette | [LX-01-02](../features/LX-01-02-source-snapshot.md) |
| [LX-01-11](../features/LX-01-11-financed-purchases.md) | Financed purchases in the case file | [LX-01-09](../features/LX-01-09-rule-for-the-reform-of-2026.md) |
| [LX-01-12](../features/LX-01-12-repairability-between-businesses.md) | Later start of repairability between businesses | [LX-01-11](../features/LX-01-11-financed-purchases.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide.

The [LexReason guide](../../source/LexReason.md) confirms the goal and the acceptance and adds LX-01-06 to LX-01-08.
