---
id: LX-01-07
title: "Connectors for decisions and further official sources"
epic: LX-01
status: idea
priority: p2
owner: unassigned
depends_on: [LX-01-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# LX-01-07 Connectors for decisions and further official sources

Epic [LX-01](../epics/LX-01-applicable-version.md) Norm snapshots and key dates

## Goal

Make court decisions and further official texts available under the same rules as the statutes.

## Scope

- Separate connectors for Rechtsprechung im Internet, the legal information portal of DigitalService, EUR-Lex and Cellar
- Permitted access, data licence and historical coverage per source
- Decision when each source follows after the Federal Law Gazette, which [LX-01-10](LX-01-10-federal-law-gazette.md) covers

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] No source is retrieved before its terms are documented
- [ ] Each connector uses the ledger, the quarantine and the confirmation of [ADR-006](../../adr/ADR-006-source-snapshots.md)
- [ ] The date of publication of a decision is stored, so that a historical backtest can exclude it

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `connector_schema_change_quarantined`
- `decision_publication_date`

## Expected artifacts

- `src/lexreason/`
- `data/manifests/sources/`
- `DATA_CARD.md`

## Depends on

- [LX-01-02](LX-01-02-source-snapshot.md) Unchanged source snapshots with quarantine

## Source

Section 1 of the [LexReason guide](../../source/LexReason.md).

## History

- 2026-12-31: Created from the LexReason guide. No implementation and no measurement yet.
- 2026-12-31: Examined access, terms and coverage of the [official sources](../../../research/sources/official-sources.md) without retrieving legal data. Negative finding: no examined source offers earlier consolidated versions of German federal law to software before 2028. [ADR-013](../../adr/ADR-013-first-further-source.md) proposes the Federal Law Gazette as the first source. The feature stays an idea until the maintainer decides.
- 2026-12-31: The maintainer accepted ADR-013. The Federal Law Gazette moved to [LX-01-10](LX-01-10-federal-law-gazette.md), so that it does not wait for the other sources. This feature stays an idea, because the portal expects its licence and earlier versions in 2028 only and Rechtsprechung im Internet blocks automated access.
