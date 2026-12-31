# Architecture

LexReason is a modular monolith. The domain knows cases, norms, versions and elements. Search engines, language models and source formats are adapters. Shared contracts, the runner and the statistics come from ResearchKit. The rules of legal interpretation stay here.

## Case file

[sale-017.json](../../data/synthetic_examples/sale-017.json) shows the input format, and `lexreason.case` reads and checks it. The case file separates parties and roles, consumer and business status, new goods, conclusion of the contract, transfer of risk, appearance of the defect, communication, disputed points, goals, evidence and missing documents. A delivery date is not automatically a legally verified transfer of risk. No deadline is calculated while the relevant event is unclear.

Each fact has a source and one of the states `reported`, `verified` and `unknown`. All facts have to be listed, so a gap is visible in the file. `Case.verified_day` returns a date only if exactly this fact was verified, and it never falls back to another date. `lexreason.pilot` builds the date variants of the [temporal pilot](../adr/ADR-004-temporal-pilot.md) and checks its split.

## Source pipeline

1. **Import.** [Gesetze im Internet](https://www.gesetze-im-internet.de/), [Recht des Bundes](https://www.recht.bund.de/), [Rechtsprechung im Internet](https://www.rechtsprechung-im-internet.de/), the [legal information portal of DigitalService](https://digitalservice.bund.de/projekte/neues-rechtsinformationsportal), [EUR-Lex](https://eur-lex.europa.eu/) and [Cellar](https://op.europa.eu/en/web/cellar/cellar-data/metadata/knowledge-graph) are separate connectors. Permitted access, data licence and historical coverage are documented per source.
2. **Snapshot.** Unchanged bytes, URL, retrieval time, publisher, digest and parser version are stored. A changed schema leads to quarantine, and only confirmed snapshots become active. `lexreason.snapshots` contains the ledger and the store, and `lexreason.gii` is the first connector. [ADR-006](../adr/ADR-006-source-snapshots.md) describes the states.
3. **Segmentation.** Document, article or section, paragraph, sentence and number have stable addresses such as `bgb/par-477/abs-1/satz-1`. The sentence numbers are derived by the parser. Links between definitions, exceptions and footnotes are planned and do not exist yet. The surrounding context is added only after ranking.
4. **Time model.** Validity is a half-open interval `[valid_from, valid_to)` and system knowledge is `[known_from, known_to)`. `lexreason.versions` selects exactly one version or names a reason, as described in [ADR-007](../adr/ADR-007-version-selection.md). Transitional provisions are rules of their own with a priority in `lexreason.transitions`, and [ADR-008](../adr/ADR-008-transitional-rules.md) describes how they are applied. A judgment published later can be inadmissible for a historical backtest.
5. **Graph.** Node types are norm, version, element, exception, decision, claim and evidence. The edges `AMENDS`, `REQUIRES`, `EXCEPTS`, `CITES`, `SUPPORTS` and `CONTRADICTS` carry a location and a review status. Extracted relations become hard rules only after review.
6. **Rebuild.** Only affected chunks, embeddings and dependent edges are updated. All affected regression cases are replayed before the index is replaced, and the old snapshot remains available for a rollback.

## Reasoning

Each claim has a matrix with element, norm location, facts, supporting and opposing evidence and one of the states fulfilled, not fulfilled, open or disputed. Rules in Python or Datalog cover unambiguous requirements, and exceptions have a traceable priority. A language model extracts text and drafts the opinion. The existence of a location is checked deterministically. Whether it supports the statement is checked with annotated references and expert samples.

## Comparable cases and chances of success

Comparable cases are filtered by legal system, instance, time and subject before text and element similarity are combined. Each hit shows its three most important differences. Result passages and later reasons are removed from the inputs of any prediction model.

An outcome has to be defined exactly in advance, for example the documented result of one type of action in one cohort. If suitable data becomes available, logistic regression, CatBoost, a hierarchical Bayes model and calibrated ensembles are compared. The split follows time and case family, and publication bias and missing out-of-court settlements are disclosed. Without a representative population there is no individual percentage. The view then shows options, required evidence, possible objections, open facts and sensitive assumptions.
