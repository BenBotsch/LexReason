# Architecture

LexReason is a modular monolith. The domain knows cases, norms, versions and elements. Search engines, language models and source formats are adapters. Shared contracts, the runner and the statistics come from ResearchKit. The rules of legal interpretation stay here.

## Boundaries and modules

GraphRAGLab supplies methods for comparing retrieval, and ReviewGate supplies the pattern for approvals. The graph of norms stays in this repository. The domain does not depend on the user interface, databases, model providers or the network. Adapters implement the ports of the domain, and only a composition root creates concrete clients. The runner passes immutable predictions to a separate scorer after a run is finished, and the model process never has access to the hidden references.

The guide proposes four domain modules. Their names are planning decisions, and the interfaces do not exist yet.

| Module | Interface | First contract test | Current state |
|---|---|---|---|
| `case_intake` | `CaseIntake.next_question` | A missing key date leads to a specific question | `lexreason.case` contains the case file only |
| `statute_history` | `StatuteCatalog.versions` | A correction does not replace the historical view | `lexreason.versions`, `lexreason.transitions` and `lexreason.snapshots` |
| `subsumption` | `RuleEngine.evaluate` | An unknown fact stays open | planned in LX-03-02 |
| `citations` | `ClaimVerifier.check` | A wrong version is rejected despite a correct address | planned in LX-03-03 |

The proposed layout separates `domain`, `application`, `ports`, `adapters` and `bootstrap` below `src/lexreason/` and places the command line, the API and the web view in `apps/`. A folder is created by the feature that fills it. `studies/` contains the studies and connects the domain with the bench, and the package `lexreason` never imports it. Contracts, bench and testkit are the first shared packages, and evidence, interview, retrieval and uncertainty are optional for this repository. Shared packages, design patterns, data contracts and operations are described in [ResearchKit](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/README.md).

## Domain objects

| Object | Fields | Check |
|---|---|---|
| NormVersion | norm_id, version_id, valid_from, valid_to, known_from, known_to, xml_digest | No overlapping versions within the same state of the law |
| TransitionRule | scope, controlling_event, condition, target_version, cited_span | Confirmed by an expert before use |
| Proposition | text, issue_id, predicate, state, evidence_for, evidence_against | The dispute is preserved |
| Citation | document_id, version_id, start, end, quote_digest | UTF-8 byte positions in the unchanged snapshot, with a tested round trip to the text |
| Option | goal, prerequisites, missing_evidence, caveats, review | Each prerequisite can be traced to an element |

`lexreason.versions.Version` and `lexreason.transitions` implement the first two objects with other field names. The remaining objects are planned.

## Worked decision path

An interview first supplies only a delivery date in January 2022, and the search finds a current provision. This hit may be used only after the rules have determined the controlling event of the transitional provision. The question about the conclusion of the contract therefore comes before questions about further evidence of the purchase. If the user corrects the date, all assessments and approvals that depend on it become invalid.

```mermaid
flowchart TD
    F["Contract of sale"] --> T["Date of the contract"]
    F --> U["Date of the delivery"]
    T --> R["Art. 229 § 58 EGBGB"]
    R --> V["Selection of the version"]
    V --> N["Element"]
    U --> P["Separate check of the transfer of risk"]
    P --> N
    N --> B["Fact and opposing evidence"]
    B --> A["Preliminary result with location"]
```

## Case file

[sale-017.json](../../data/synthetic_examples/sale-017.json) shows the input format, and `lexreason.case` reads and checks it. The case file separates parties and roles, consumer and business status, new goods, conclusion of the contract, transfer of risk, appearance of the defect, communication, disputed points, goals, evidence and missing documents. A delivery date is not automatically a legally verified transfer of risk. No deadline is calculated while the relevant event is unclear.

Each fact has a source and one of the states `reported`, `verified` and `unknown`. All facts have to be listed, so a gap is visible in the file. `Case.verified_day` returns a date only if exactly this fact was verified, and it never falls back to another date. The format `legal-case@2` adds whether the purchase was financed, and [ADR-014](../adr/ADR-014-financed-purchases.md) describes how the selection uses this fact. `lexreason.pilot` builds the date variants of the [temporal pilot](../adr/ADR-004-temporal-pilot.md) and checks its split. `lexreason.checklist` reports for fixed review points which facts are known, unknown or disputed, without a legal conclusion.

## Source pipeline

1. **Import.** [Gesetze im Internet](https://www.gesetze-im-internet.de/), [Recht des Bundes](https://www.recht.bund.de/), [Rechtsprechung im Internet](https://www.rechtsprechung-im-internet.de/), the [legal information portal of DigitalService](https://digitalservice.bund.de/projekte/neues-rechtsinformationsportal), [EUR-Lex](https://eur-lex.europa.eu/) and [Cellar](https://op.europa.eu/en/web/cellar/cellar-data/metadata/knowledge-graph) are separate connectors. Permitted access, data licence and historical coverage are documented per source.
2. **Snapshot.** Unchanged bytes, URL, retrieval time, publisher, digest and parser version are stored. A changed schema leads to quarantine, and only confirmed snapshots become active. `lexreason.snapshots` contains the ledger and the store, and `lexreason.gii` is the first connector. [ADR-006](../adr/ADR-006-source-snapshots.md) describes the states.
3. **Segmentation.** Document, article or section, paragraph, sentence and number have stable addresses such as `bgb/par-477/abs-1/satz-1`. The sentence numbers are derived by the parser. `lexreason.links` drafts links to definitions, exceptions and footnotes from explicit references, and [ADR-011](../adr/ADR-011-passage-links.md) describes which ones. No link has been reviewed yet. `lexreason.retrieval` ranks paragraphs or undivided sections by keywords and adds the surrounding context only after the ranking, as described in [ADR-016](../adr/ADR-016-keyword-baseline.md). `lexreason.dense` ranks the same units by stored vectors and fuses rankings, and only `scripts/embed.py` loads the model, as described in [ADR-018](../adr/ADR-018-dense-search-and-rank-fusion.md). `lexreason.ladder` keeps the selected versions of a ranking and adds the exceptions of each hit through reviewed links, as described in [ADR-019](../adr/ADR-019-temporal-selection-and-exceptions.md). `lexreason.spans` compares returned characters with literal quotes, as described in [ADR-017](../adr/ADR-017-evidence-spans.md).
4. **Time model.** Validity is a half-open interval `[valid_from, valid_to)` and system knowledge is `[known_from, known_to)`. `lexreason.versions` selects exactly one version or names a reason, as described in [ADR-007](../adr/ADR-007-version-selection.md). Transitional provisions are rules of their own with a priority in `lexreason.transitions`, and [ADR-008](../adr/ADR-008-transitional-rules.md) describes how they are applied. A judgment published later can be inadmissible for a historical backtest.
5. **Graph.** Node types are norm, version, element, exception, decision, claim and evidence. The edges `AMENDS`, `REQUIRES`, `EXCEPTS`, `CITES`, `SUPPORTS` and `CONTRADICTS` carry a location and a review status. Extracted relations become hard rules only after review.
6. **Rebuild.** Only affected chunks, embeddings and dependent edges are updated. All affected regression cases are replayed before the index is replaced, and the old snapshot remains available for a rollback.

## Reasoning

Each claim has a matrix with element, norm location, facts, supporting and opposing evidence and one of the states fulfilled, not fulfilled, open or disputed. Rules in Python or Datalog cover unambiguous requirements, and exceptions have a traceable priority. A language model extracts text and drafts the opinion. The existence of a location is checked deterministically. Whether it supports the statement is checked with annotated references and expert samples.

## Comparable cases and chances of success

Comparable cases are filtered by legal system, instance, time and subject before text and element similarity are combined. Each hit shows its three most important differences. Result passages and later reasons are removed from the inputs of any prediction model.

An outcome has to be defined exactly in advance, for example the documented result of one type of action in one cohort. If suitable data becomes available, logistic regression, CatBoost, a hierarchical Bayes model and calibrated ensembles are compared. The split follows time and case family, and publication bias and missing out-of-court settlements are disclosed. Without a representative population there is no individual percentage. The view then shows options, required evidence, possible objections, open facts and sensitive assumptions.
