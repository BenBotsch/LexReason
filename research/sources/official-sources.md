# Access, terms and coverage of official sources

State of 2026-12-31. This note prepares [LX-01-07](../../docs/planning/features/LX-01-07-further-source-connectors.md). Only pages about terms, access and documentation were read, and no decision or statute was retrieved from a new source. The findings are no legal advice.

## Result

No examined official source offers earlier consolidated versions of German federal law to software today. The new legal information portal announces them for early 2028. Until then, an earlier version can only be reconstructed from the promulgated amendments, and those are offered for automated retrieval from 2023 only.

All four norm changes of the [pilot](../../docs/adr/ADR-004-temporal-pilot.md) took effect between 2002 and 2022 and are therefore not covered. The reform of 2026 falls into the covered period.

## Sources

| Source | Automated access | Terms of reuse | Historical coverage |
|---|---|---|---|
| Gesetze im Internet | Offered as XML, no restriction in `robots.txt` | [Home page](https://www.gesetze-im-internet.de/): free use and reuse of the German norms in all formats. No named licence. | Current consolidated version only, not official |
| Recht des Bundes | [Described](https://www.recht.bund.de/de/service/webservice/webservice_node.html) with fixed addresses, PDF and ZIP. `robots.txt` asks for 30 seconds between requests. | [FAQ](https://www.recht.bund.de/de/informationen/faq/faq_node.html): private and commercial use. The separate terms of use have not been read. | Official gazette from 1 January 2023, mostly amending instructions and no consolidated text |
| Archive at bgbl.de | None found, the page needs JavaScript | Not found | Copies of the gazettes from 1949 to 2022, not the binding version |
| Rechtsprechung im Internet | `robots.txt` blocks everyone except the crawler of the European Union | [Home page](https://www.rechtsprechung-im-internet.de/): free use and reuse in all formats | Selected decisions of the federal courts from 2010, anonymised |
| Legal information portal, trial phase | Public interface with about 600 requests per minute and bulk files. `robots.txt` blocks crawlers on the whole host. | Intended as open data. The licence is expected by 2028. | Current laws only and incomplete. Earlier and future versions are expected in early 2028. |
| EUR-Lex | `robots.txt` asks for 10 seconds between requests and blocks several paths | [Legal notice](https://eur-lex.europa.eu/content/legal-notice/legal-notice.html): reuse of legal documents, CC BY 4.0 for consolidated texts, CC0 for metadata, with exceptions | Consolidated texts exist. Their dates were not examined. |
| Cellar | [Offered](https://op.europa.eu/en/web/cellar/cellar-data) through REST and SPARQL | The [notice](https://op.europa.eu/en/web/about-us/legal-notices/publications-office-of-the-european-union-copyright) refers to a contact address for the content of Cellar | Not examined |

[§ 5 UrhG](https://www.gesetze-im-internet.de/urhg/__5.html) excludes statutes and court decisions from copyright. It does not answer whether a database as a whole may be copied.

The statements on the portal come from its documentation at a [fixed revision](https://github.com/digitalservicebund/ris-search/tree/19f68d6bce0802a3cb17b28fee1bda9261da3b81/api-docs).

## What follows for each source

- **Recht des Bundes** can prove when an amendment was promulgated and when it takes effect. It does not supply the complete text of a version. That text needs a confirmed copy from Gesetze im Internet or a reviewed reconstruction.
- **The portal** is the best long-term source, because it will identify each version by its period of validity. A connector now would deliver no earlier version and would depend on an interface that may still change.
- **Rechtsprechung im Internet** permits reuse but blocks automated access. A connector needs a permission from the operator, or it uses the portal, which offers decisions as well.
- **EUR-Lex and Cellar** have the clearest terms, but they do not close the gap in German law.

The confirmed copies of BGB and EGBGB state their last change only. Each further confirmed copy documents the text of its day. Regular copies would therefore build a history from now on, but never for the past.

## Open points

- The terms of use of Recht des Bundes lie in an area that `robots.txt` closes to software. A person has to read them at <https://www.recht.bund.de/de/serviceseiten/nutzungshinweise/nutzungshinweise_node.html>.
- The gazette number of the law on the right to repair has not been verified.
- The notes of Rechtsprechung im Internet and the terms of the archive at bgbl.de have not been read.

## How the pages were read

The home pages of Rechtsprechung im Internet and of the portal and its documentation were retrieved once together with their `robots.txt`, before the restriction was known. Nothing further was retrieved from these hosts afterwards.
