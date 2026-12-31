# LexReason · Forschungs- und Implementierungsleitfaden

**Wie oft findet die Suche die richtige Norm, aber die falsche Fassung?**

GitHub-Portfolio von Ben Botsch · Stand 31. Dezember 2026 · Technischer Entwurf für ein eigenständiges Repository

Die Python-Beispiele in Lesereihenfolge in eine gemeinsame Datei `demo.py` übernehmen und mit `python demo.py` unter Python 3.12 ausführen. Die Assertions prüfen kleine konstruierte Fälle. Die vollständige Anwendung und die wissenschaftlichen Vergleiche sind geplant. Messwerte in Rechenbeispielen sind keine Projektergebnisse. Quellen und Paper sind bei den jeweiligen Methoden verlinkt.

1. [Ziel und Fachverfahren](#1-ziel-und-fachverfahren)
2. [Vertiefung und Referenztests](#2-vertiefung-und-referenztests)
3. [Architektur und Module](#3-architektur-und-module)
4. [Datenverträge und API](#4-datenverträge-und-api)
5. [Benchmark und Aktualisierung](#5-benchmark-und-aktualisierung)
6. [Betrieb und Sicherheit](#6-betrieb-und-sicherheit)
7. [Umsetzungsplan und Abnahme](#7-umsetzungsplan-und-abnahme)

## 1. Ziel und Fachverfahren

**GitHub-Beschreibung** — Evidence-grounded legal reasoning with adaptive interviews, versioned statutes and reproducible case-level evaluation.

**Erste Demo.** Zwei fast identische fiktive Laptopkäufe unterscheiden sich im Vertragsschluss. Im ersten Durchlauf fehlt das Datum. Der Besucher sieht, warum das System danach fragt, welche Normfassung es anschließend heranzieht und welche Punkte weiterhin offen sind. Ein Schalter zeigt denselben Fall mit und ohne Zeitfilter.

### Fallaufnahme und Rechtsstand

```mermaid
flowchart TD
    A["Fall und gewünschtes Ergebnis"] --> B["Tatsachen mit Herkunft"]
    B --> C{"Entscheidende Lücke?"}
    C -->|Ja| Q["Gezielte Rückfrage"]
    Q --> B
    C -->|Nein| D["Normfassung und Übergang prüfen"]
    D --> E["Normen und Entscheidungen suchen"]
    E --> F["Merkmale und Gegenargumente prüfen"]
    F --> G["Belege je Aussage validieren"]
    G --> R["Prüfbericht oder offene Punkte"]
```

```json
{
  "case_id": "sale-017",
  "family": "laptop-08",
  "jurisdiction": "DE",
  "goal": "repair",
  "facts": [
    {"key": "contract_date", "value": "2021-12-29", "state": "reported", "source": "answer-1"},
    {"key": "delivery_date", "value": "2022-01-05", "state": "reported", "source": "answer-2"},
    {"key": "defect_cause", "value": null, "state": "unknown", "source": "answer-3"}
  ],
  "disputed": ["cause_of_damage"],
  "documents": [],
  "review": "draft"
}
```

Die vollständige Fallakte trennt Beteiligte und Rollen, Verbraucher- und Unternehmerstatus, Neuware, Vertragsschluss, Gefahrübergang, Auftreten des Mangels, Kommunikation, Streitpunkte, Ziele, Nachweise und noch fehlende Dokumente. Ein Zustellungsdatum ist nicht automatisch ein rechtlich geprüfter Gefahrübergang. Keine Frist berechnen, wenn das maßgebliche Ereignis ungeklärt ist.

**Erster Goldfall.** [Art. 229 § 58 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__58.html) verweist für vor dem 1. Januar 2022 geschlossene Kaufverträge auf die frühere Fassung. Bei diesem Fall darf die aktuelle Seite von [§ 477 BGB](https://www.gesetze-im-internet.de/bgb/__477.html) nicht unbesehen den historischen Stand ersetzen. Fehlt im Korpus die belegte frühere Fassung, lautet das korrekte Ergebnis `missing_historical_source`. Ein fachlich passender Suchtreffer genügt nicht.

### Quellenpipeline

1. **Import.** [Gesetze im Internet](https://www.gesetze-im-internet.de/), [Recht des Bundes](https://www.recht.bund.de/), [Rechtsprechung im Internet](https://www.rechtsprechung-im-internet.de/), [DigitalService zum Rechtsinformationsportal](https://digitalservice.bund.de/projekte/neues-rechtsinformationsportal), [EUR-Lex](https://eur-lex.europa.eu/) und [Cellar](https://op.europa.eu/en/web/cellar/cellar-data/metadata/knowledge-graph) als getrennte Connectoren behandeln. Erlaubte Abrufverfahren, Datenlizenzen und historische Abdeckung je Quelle dokumentieren.
2. **Snapshot.** Unveränderte Bytes, URL, Abrufzeit, Herausgeber, Digest und Parser-Version sichern. Bei verändertem Schema in Quarantäne stellen. Nur bestätigte Snapshots aktivieren.
3. **Zerlegung.** Dokument, Artikel oder Paragraph, Absatz, Satz und Nummer stabil adressieren. Definitionen, Ausnahmen und Fußnoten verlinken. Vorherigen und folgenden Kontext erst nach dem Ranking ergänzen.
4. **Zeitmodell.** Fachliche Gültigkeit als halboffenes Intervall `[valid_from, valid_to)`, Systemkenntnis als `[known_from, known_to)` erfassen. Übergangsvorschriften als eigene Regeln mit Priorität modellieren. Auch ein später veröffentlichtes Urteil kann für ein historisches Backtesting unzulässig sein.
5. **Graph.** Knotentypen Norm, Fassung, Merkmal, Ausnahme, Entscheidung, Behauptung, Beleg. Kanten `AMENDS`, `REQUIRES`, `EXCEPTS`, `CITES`, `SUPPORTS`, `CONTRADICTS` mit Fundstelle und Reviewstatus. Maschinell extrahierte Beziehungen erst nach Prüfung in harte Regeln überführen.
6. **Neubau.** Nur betroffene Chunks, Embeddings und abhängige Kanten aktualisieren. Vor dem Austausch des Index alle betroffenen Regressionsfälle wiedergeben. Alten Snapshot für einen Rollback erhalten.

### Verfahren und Experimente

| ID | Variante | Kontrollierte Frage |
|---|---|---|
| L0 | BM25 und regelbasierte Checkliste | Was erreicht eine einfache Stichwortsuche? |
| L1 | BGE-M3 oder multilingual-e5, alternativ Qwen3 Embedding | Hilft Semantik bei laienhaften Beschreibungen? |
| L2 | BM25 und Dense mit Reciprocal Rank Fusion | Was verbessert die Kombination? |
| L3 | L2 plus zeitliche Auswahl und Übergangsregeln | Sinkt der Anteil falscher Fassungen? |
| L4 | L3 plus typisierte Verweise, maximal zwei Kanten | Werden über mehrere Normen verteilte Ausnahmen gefunden? |
| L5 | L4 plus Cross-Encoder und getrennt getestete Gegenargument-Suche | Wie verändern sich Vollständigkeit und Kosten? |

Für RRF erhält Dokument $d$ den Wert $\sum_{r:d\in r}1/(k+rank_r(d))$. Startwert $k=60$ vorab festhalten. Alle Strategien bekommen dasselbe finale Passage- und Tokenbudget. Vergleiche zusätzlich SPLADE, ColBERT, MMR zur Diversifikation, Query Decomposition, HyDE, iterative Suche, RAPTOR, Self-RAG, Corrective RAG, LightRAG und [HippoRAG](https://arxiv.org/abs/2405.14831) jeweils einzeln. Eine erzeugte hypothetische Passage ist niemals ein Beleg.

**Subsumtion.** Zu jeder Anspruchsgrundlage eine Matrix mit Merkmal, Normfundstelle, Sachverhalt, Pro- und Kontrabeleg und Status erfüllt, nicht erfüllt, offen oder strittig erzeugen. Regeln in Python oder Datalog für eindeutige Voraussetzungen. Ausnahmen mit nachvollziehbarer Priorität. LLM für sprachliche Extraktion und Entwurf im Gutachtenstil. Die Existenz einer Fundstelle deterministisch prüfen, ihre inhaltliche Tragfähigkeit mit annotierten Referenzen und fachlicher Stichprobe.

**Vergleichsfälle.** Rechtsordnung, Instanz, Zeit und Streitgegenstand filtern. Danach Text- und Merkmalsähnlichkeit kombinieren. Die drei wichtigsten Unterschiede je Treffer anzeigen. Ergebnispassagen und spätere Entscheidungsgründe aus den Eingabemerkmalen eines Prognosemodells entfernen.

**Erfolgschancen.** Outcome vorab exakt festlegen, etwa dokumentierter Ausgang einer bestimmten Klageart in einer definierten Kohorte. Bei später verfügbarer geeigneter Datenbasis logistische Regression, CatBoost, hierarchisches Bayes-Modell und kalibrierte Ensembles vergleichen. Nach Zeit und Fallfamilie trennen, Vergleichsfälle, Publikationsbias und fehlende außergerichtliche Einigungen offenlegen. Ohne repräsentative Grundgesamtheit kein individueller Prozentwert. Stattdessen Optionen, erforderliche Belege, mögliche Einwände, ungeklärte Tatsachen und sensible Annahmen anzeigen.

### Abnahme und Forschung

- Pilot mit 20 konstruierten Grundfällen und je drei Datumsvarianten. Diese 60 Beispiele sind 20 Gruppen. Varianten unmittelbar vor und ab Stichtag sowie unbekannt. Separat Widersprüche, fehlende historische Quellen und irrelevante Dokumentenanweisungen testen.
- Primär korrekte Fassung pro eindeutig lösbarem Fall. Zusätzlich Recall@5, nDCG@10, Vollständigkeit der Merkmale, belegte Aussagen, falsche Zitate, Fragezahl und korrekte Enthaltung bei unlösbaren Fällen.
- Öffentlicher Release scheitert an erfundenen Quellen in der verbindlichen Testsuite. Modellgenerierte Normen nicht als neue Quellen importieren.
- [GerDaLIR](https://aclanthology.org/2021.nllp-1.13/) für deutsche Suche, [BenGER](https://arxiv.org/abs/2605.28183) für Subsumtion, [Asking For An Old Friend](https://arxiv.org/abs/2605.23497) für Zeitfehler. [OpenLegalRetrieval-DE](https://huggingface.co/datasets/VAGOsolutions/openlegalretrieval-de/blob/main/README.md) mit 23.620 Abfragen ausschließlich gemäß Evaluationsvorgaben verwenden, auch nicht zur Modellauswahl oder Promptoptimierung.
- Weitere Aufgaben getrennt führen. [MultiEURLEX](https://arxiv.org/abs/2109.00904) für Klassifikation, [CUAD](https://www.atticusprojectai.org/cuad) und [ContractNLI](https://stanfordnlp.github.io/contract-nli/) für Verträge, [Legal RAG Bench](https://arxiv.org/abs/2603.01710) als Vorlage für End-to-End-Messung. Andere Rechtsordnungen sind kein Nachweis deutscher Rechtsqualität.

**Grenze des öffentlichen Produkts.** Nur vorgegebene fiktive Akten, kein Upload realer Mandate oder automatischer Versand. Vor realer Einzelfallberatung insbesondere [§ 2 RDG](https://www.gesetze-im-internet.de/rdg/__2.html) und [§ 3 RDG](https://www.gesetze-im-internet.de/rdg/__3.html) fachlich prüfen. Ein Haftungshinweis allein klärt die Zulässigkeit nicht.

## 2. Vertiefung und Referenztests

### Durchgerechneter Entscheidungsweg

Ein konstruiertes Interview liefert zunächst nur ein Übergabedatum im Januar 2022. Der Wissensgraph findet einen heutigen Paragraphen. Die Regeln dürfen diesen Treffer erst verwenden, nachdem sie das maßgebliche Ereignis der Übergangsvorschrift bestimmt haben. Die Frage nach dem Vertragsschluss hat daher Vorrang vor der Frage nach weiteren Kaufbelegen. Korrigiert der Nutzer das Datum, werden alle darauf beruhenden Beurteilungen und Freigaben ungültig.

```mermaid
flowchart TD
    F["Kaufvertrag"] --> T["Datum des Vertragsschlusses"]
    F --> U["Datum der Übergabe"]
    T --> R["Art. 229 § 58 EGBGB"]
    R --> V["Auswahl der Fassung"]
    V --> N["Tatbestandsmerkmal"]
    U --> P["Gesonderte Prüfung des Gefahrübergangs"]
    P --> N
    N --> B["Tatsache und Gegenbeleg"]
    B --> A["Vorläufiges Ergebnis mit Fundstelle"]
```

| Objekt | Fachfelder | Prüfung |
|---|---|---|
| NormVersion | norm_id, version_id, valid_from, valid_to, known_from, known_to, xml_digest | keine überlappende Eindeutigkeit innerhalb desselben Rechtsstands |
| TransitionRule | scope, controlling_event, condition, target_version, cited_span | vor Anwendung fachlich bestätigt |
| Proposition | text, issue_id, predicate, state, evidence_for, evidence_against | Streitstand bleibt erhalten |
| Citation | document_id, version_id, start, end, quote_digest | festgelegte UTF-8-Byteposition im unveränderten Snapshot, Rundreise zum Text testen |
| Option | goal, prerequisites, missing_evidence, caveats, review | jede Voraussetzung auf Merkmal rückführbar |

### Fundstellen präzise bewerten

[LegalBench-RAG](https://arxiv.org/abs/2408.10343) motiviert eine zusätzliche Messung auf Ebene kurzer Belegstellen. Den genauen Fundort auch bei einem richtigen Dokumenttitel bewerten. Alle markierten Zeichenintervalle je Dokumentversion vereinigen. Für die Vereinigungsmengen der zurückgegebenen Positionen $R$ und der Referenz $G$ gelten

$$
P=\frac{|R\cap G|}{|R|},\qquad R_{span}=\frac{|R\cap G|}{|G|},\qquad F_1=\frac{2|R\cap G|}{|R|+|G|}.
$$

Nur belegpflichtige Fälle mit nichtleerem $G$ in diese Metrik aufnehmen. Bei fehlender Ausgabe F1 und Recall null, Precision undefiniert. Ein Treffer über 300 Zeichen, der den gesamten 60-Zeichen-Goldbeleg einschließt, ergibt 20 % Präzision, 100 % Recall und 33,3 % F1. Diese Zusatzmetrik verhindert, dass die Rückgabe des gesamten Gesetzes als präzise Suche gilt.

**Gegenprobe.** Vergleiche bei demselben Generator Goldpassagen, gefundene Passagen und absichtlich irrelevante Passagen. Scheitert das Modell bereits mit Goldpassagen, ist die nächste Investition eine bessere Merkmalsprüfung. Bei großem Abstand zwischen Gold und Suche zuerst den Retriever verbessern. Das Goldexperiment nur als isolierte Diagnose nach dem Einfrieren ausführen.

### Minimaler Test der Zeitlogik

Der Test verwendet künstliche Fassungen und zeigt zwei unabhängige Zeitachsen. Die Auswahl des juristisch maßgeblichen Stichtags liegt vor diesem Code.

```python
from dataclasses import dataclass
from datetime import date

@dataclass(frozen=True)
class Version:
    key: str
    valid: date
    until: date | None
    known: date
    retired: date | None = None

def select(versions, effective, as_of):
    if effective is None:
        return "clarify_date"
    found = [v for v in versions
             if v.valid <= effective and (v.until is None or effective < v.until)
             and v.known <= as_of and (v.retired is None or as_of < v.retired)]
    if not found:
        return "missing_historical_source"
    return found[0].key if len(found) == 1 else "review_overlap"

cut = date(2022, 1, 1)
old = date(2021, 1, 1)
later = date(2022, 1, 3)
rows = [Version("a", old, cut, old), Version("b", cut, None, later)]
assert select(rows, old, later) == "a"
assert select(rows, cut, cut) == "missing_historical_source"
assert select(rows, cut, later) == "b"
assert select(rows + [rows[1]], cut, later) == "review_overlap"
assert select(rows, None, later) == "clarify_date"
```

**Erstes Release.** Zu jedem Fall eine kompakte Akte mit Begehren, relevanten Ereignissen, anwendbarer Fassung, Prüfmatrix, Gegenargumenten und offenen Unterlagen exportieren. Der Bericht unterscheidet rechtliches Ergebnis, Datenqualität und Prognosefähigkeit. Drei unabhängige Kennzahlen dürfen nicht zu einer scheinbaren Gewinnchance gemittelt werden.

## 3. Architektur und Module

### Grenzen des Repositories

GraphRAGLab liefert die Vergleichsverfahren für Suche, ReviewGate das Freigabemuster. Der Normgraph bleibt im Fachprojekt. Die Anwendung startet als modularer Monolith. Die Domäne bleibt unabhängig von UI, Datenbanken, Modellanbietern und Netzwerk. ResearchKit ist das im Portfolio vorgeschlagene gemeinsame Repository. Die Namen der Pakete und Schnittstellen sind Planungsentscheidungen.

```mermaid
flowchart TD
    UI["React oder CLI"] --> UC["Anwendungsfälle"]
    UC --> DOM["LexReason Fachlogik"]
    UC --> PORT["Fachliche Ports"]
    IMP["Adapter und Strategien"] --> PORT
    BOOT["Composition Root"] --> IMP
    BOOT --> UC
    UC --> RK["ResearchKit Verträge"]
    RUN["Benchmark Runner"] --> UC
    RUN --> SC["Separater Scorer mit Referenzen"]
```

Die Pfeile zeigen Abhängigkeiten. Konkrete Adapter implementieren die Ports. Der Runner übergibt dem Scorer erst nach dem Abschluss unveränderliche Vorhersagen. Der Modellprozess erhält keinen Zugriff auf die versteckten Referenzen.

```text
LexReason/
  apps/{cli/,api/,web/}
  src/lexreason/
    domain/{case_intake/,statute_history/,subsumption/,citations/}
    application/{run_case.py,compare.py,export_report.py}
    ports/
    adapters/{xml_import/,postgres/,pgvector/,local_llm/}
    bootstrap/
  protocols/lex.temporal/v1/{protocol.yaml,metrics.yaml,splits.json}
  data/{manifests/,fixtures/}
  research/{papers/,hypotheses/,ablations/,findings/}
  tests/{unit/,contracts/,integration/,regression/,e2e/}
  reports/{figures/,tables/,limitations.md}
  docs/{architecture/,adr/,examples/,backlog/}
  .github/workflows/{ci.yml,benchmark.yml,release.yml}
  pyproject.toml · uv.lock · README.md · AGENTS.md
  MODEL_CARD.md · DATA_CARD.md · CITATION.cff · SECURITY.md · LICENSE
```

| Fachmodul | Schnittstelle | Erster Vertragstest |
|---|---|---|
| `case_intake` | `CaseIntake.next_question` | Stichtag fehlt, gezielte Rückfrage auslösen |
| `statute_history` | `StatuteCatalog.versions` | Korrektur ersetzt keine historische Sicht |
| `subsumption` | `RuleEngine.evaluate` | Unbekannt bleibt offen |
| `citations` | `ClaimVerifier.check` | Falsche Fassung trotz korrekter URL ablehnen |

**UI.** Stichtag, Fassung und strittige Tatsachen nebeneinander anzeigen. Die Auswahl einer Belegstelle springt zum eingefrorenen Absatz.

**ResearchKit.** Zuerst `bb-research-contracts`, `bb-research-bench` und `bb-research-testkit` als schmale Pakete. Optionale Bausteine für dieses Projekt sind evidence, interview, retrieval, uncertainty. Eigene Lockdatei im Fachrepo, veröffentlichte Wheels statt relativer Pfade. Gemeinsame Schnittstellen als Protocols mit typisierten Eingaben und Ergebnissen. Eine neue Strategie bekommt einen freigegebenen [Entry Point](https://packaging.python.org/en/latest/specifications/entry-points/), eine unveränderliche ID, eine Version und einen Vertragstest. Keine Imports aus beliebigem Nutzertext. Änderungen vor Freigabe mit einem Mini-Lauf in jedem betroffenen Consumer testen. Der gemeinsame [uv-Workspace](https://docs.astral.sh/uv/concepts/workspaces/) bleibt auf die zentralen Pakete beschränkt.

### Design Patterns als konkrete Entscheidungen

| Problem | Muster | Umsetzung und Abnahmetest |
|---|---|---|
| Modell oder Datenbank wechseln | Ports & Adapters, Dependency Inversion | Domäne importiert keine Anbieter-SDKs. Derselbe Test läuft mit Fake und echtem Adapter |
| Algorithmen vergleichen | Strategy | Konfiguration wählt registrierte Strategie, gleiche Eingaben für alle |
| Objekte zusammensetzen | Composition Root und Factory | Nur `bootstrap/` erzeugt konkrete Clients. Keine global editierbare Registry |
| Teure Schritte wiederholen | Pipeline mit unveränderlichen Zwischenprodukten | Nach Parserwechsel werden nur abhängige Indizes und Ausgaben neu berechnet |
| Fachliche Fallzustände | State Machine | Ungültiger Übergang von Entwurf zu Veröffentlichung schlägt fehl |
| Lange Jobs | Command und idempotente Verarbeitung | Doppelte Jobzustellung erzeugt genau eine gültige Publikation |
| Seiteneffekte bei DB-Schreibvorgängen | Transactional Outbox bei asynchronem Betrieb | Status und Ereignis in gleicher Transaktion, Consumer dedupliziert |
| Externe Formate ändern sich | Anti-Corruption Layer | FHIR, DICOM, Gesetzes-XML und Simulatorformate an der Grenze übersetzen |
| Metriken und Limits | Decorator | Zeit und Speicher messen, ohne Modellcode zu ändern |
| Neue Algorithmen erproben | Shadow Mode und Feature Flag | Kandidat schreibt eigenen Ergebnissatz, keine Auswirkung auf Referenzentscheidungen |

Für lokale Experimente reicht ein Prozess mit CLI. Erst GPU-Auslastung, fehleranfällige Decoder oder besondere Datenrechte rechtfertigen getrennte Worker. Bei nicht vertrauenswürdigen Medien ist Prozessisolation von Beginn an einzuplanen.

## 4. Datenverträge und API

### Gemeinsames Datenmodell

```mermaid
erDiagram
    DATASET ||--o{ SPLIT : defines
    SPLIT ||--o{ RUN : supplies
    PROTOCOL ||--o{ RUN : governs
    COMPONENT ||--o{ RUN : implements
    RUN ||--o{ PREDICTION : produces
    RUN ||--o{ ARTIFACT : writes
    PREDICTION ||--o{ EVIDENCE : cites
    RUN ||--o{ SCORE : measures
    SCORE }o--|| METRIC : uses
    RUN ||--o{ REVIEW : receives
```

Das Diagramm zeigt die primäre Komponente eines Runs. Weitere Modelle, Promptversionen, Indizes und Simulatoren werden in einer Zuordnung `run_components(run_id, role, component_id, digest)` gespeichert. Eine Prediction kann mehrere Belege referenzieren. Den Katalog gemeinsam genutzter Belege über eine Zuordnungstabelle anbinden.

| Objekt | Pflichtfelder und Typen | Invarianten |
|---|---|---|
| DatasetManifest | id, revision, sha256, source_uri, license_ref, allowed_uses[], sensitivity, group_key, schema_rev | Herkunft und erlaubte Nutzung müssen geklärt sein |
| SplitManifest | id, dataset_digest, method, seed, partitions, exclusions, digest | Keine Gruppe in verschiedenen Partitionen |
| ComponentSpec | id, version, kind, entrypoint, digest, params, capabilities[], license_ref | Aufgelöste Konfiguration archivieren |
| Protocol | id, version, task, input_schema, label_schema, metric_specs[], budget, stop_rules | Keine nachträgliche Änderung beim Ergebnisvergleich |
| RunSpec | id, study_id, protocol_ref, components[], seed, split_ref, environment_ref, config_digest | ID für Ausführung, Fingerprint für Inhalt |
| Prediction | run_id, case_id, status, value, confidence, evidence_ids[], reason_code | Abstention hat leeren Wert und Grund, Erfolg hat wohldefinierten Wert |
| Evidence | id, source_snapshot, locator, extracted_at, valid_from, valid_to, relation | Locator verweist auf konkrete Passage, Region oder Zeitspanne |
| MetricSpec | name, version, unit, direction, population, aggregation, missing_policy | Grenzfälle und Nenner dokumentieren |
| Score | run_id, metric_ref, stratum, estimate, n, lower, upper, method | Fehlender Wert mit Grund, keine stillen Nullen |
| Artifact | id, uri, media_type, size_bytes, digest, access_class, retention | Vertraulichkeit des Ausgangsmaterials vererben |
| Review | artifact_digest, reviewer_role, decision, rationale, reviewed_at | Änderung am Dokument hebt Freigabe auf |

UTC-Zeitstempel in RFC 3339, lokale Rechtsdaten als Kalendertag mit Zuständigkeitsbereich, physikalische Größen immer mit Einheit. Konfidenz nur als Wahrscheinlichkeit kennzeichnen, wenn Ereignis, Referenzpopulation und Kalibrierung definiert sind. Geld in Minor Units oder Decimal, kein gerundeter Displaywert als Recheneingabe. Rohdaten, abgeleitete Tabellen und veröffentlichbare Zusammenfassungen getrennt speichern.

### Studienplan für dieses Repository

```json
{
  "schema_version": "1.0",
  "study_id": "lx-pilot-001",
  "protocol": "lex.temporal@1",
  "dataset": "lexreason-fixtures@1",
  "split": "case_family@1",
  "group_key": "case_family",
  "variants": [
    {
      "id": "hybrid",
      "revision": "1"
    },
    {
      "id": "temporal",
      "revision": "1"
    }
  ],
  "primary": "applicable_version_accuracy@1",
  "direction": "max",
  "seeds": [
    17,
    29,
    43
  ],
  "network": "disabled",
  "fixed": {
    "top_k": 5,
    "language": "de",
    "max_questions": 6
  }
}
```

Das Beispiel ist eine Konfigurationsvorlage. Vor Ausführung alle symbolischen IDs auf reale Versionen, Rechte und Hashes auflösen. Fixtures prüfen die Mechanik. Für aussagekräftige Messungen eigene Entwicklungs- und Testmanifeste einfrieren.

### Maschinenlesbares Minimalformat für Metriken

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "additionalProperties": false,
  "required": ["run_id", "metric", "n", "estimate", "status"],
  "properties": {
    "run_id": {"type": "string", "minLength": 1},
    "metric": {"type": "string", "pattern": "^[a-z_]+@[1-9][0-9]*$"},
    "n": {"type": "integer", "minimum": 0},
    "estimate": {"type": ["number", "null"]},
    "status": {"enum": ["ok", "undefined", "failed"]}
  },
  "if": {"properties": {"status": {"const": "ok"}}},
  "then": {"properties": {"estimate": {"type": "number"}, "n": {"minimum": 1}}},
  "else": {"properties": {"estimate": {"type": "null"}}}
}
```

Die vollständige Schemafamilie braucht zusätzlich Wertebereiche je Metrik, Strata, Intervallmethode und Fehlergründe. Zwischen `undefined` etwa bei fehlenden Positivfällen und einem technischen Fehler unterscheiden. Ein Importer validiert erst das Schema, dann Fremdschlüssel und domänenübergreifende Invarianten.

### Schnitte für API, CLI und MCP

| Operation | Schnittstelle | Semantik |
|---|---|---|
| Studie prüfen | `POST /v1/studies/validate` | Verweist auf bekannte Ressourcen, keine Trainingsausführung |
| Run starten | `POST /v1/runs` | Idempotency-Key pro Benutzer und Inhalt, 202 und Run-ID |
| Fortschritt | `GET /v1/runs/{id}/events` | SSE mit monotoner Sequenznummer und Resume |
| Unterbrechen | `POST /v1/runs/{id}/cancel` | Kooperativer Abbruch, keine Veröffentlichung halber Artefakte |
| Vergleichen | `POST /v1/comparisons` | Bei unpassenden Protokollen 409 mit Differenzliste |
| Freigeben | `POST /v1/reviews` | Digest, Rollenprüfung, Begründung und erwartete Revision |
| Bericht | `GET /v1/reports/{id}` | Nur autorisierte redigierte Ansicht, keine freien Dateipfade |

Die CLI ruft lokal dieselben Use Cases auf. Vorschlag für spätere Befehle ist `research validate study.json`, `research run study.json --offline` und `research compare A B`. MCP zunächst auf `list_protocols`, `get_run_summary` und `compare_runs` beschränken. Keine beliebigen Shell-Befehle, Datenbankabfragen oder Übergabe freier Server-URLs.

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Validated
    Validated --> Queued
    Queued --> Running
    Running --> Scored
    Running --> Failed
    Running --> Cancelled
    Scored --> Reviewed
    Reviewed --> Published
    Reviewed --> Rejected
    Failed --> [*]
    Cancelled --> [*]
    Published --> [*]
    Rejected --> [*]
```

Ein Retry ist ein neuer Versuch mit `parent_run_id`. Pro Versuch gelten eigene Artefaktpfade. Beim Wiederaufnehmen müssen Eingaben, Checkpointversion und Zustände der Zufallsgeneratoren passen. Für teure Jobs einen Lease mit Ablaufzeit und Heartbeat nutzen.

### Adaptive Interviews als gemeinsames Modul

Beide Anwendungen führen ein unveränderliches Protokoll aus Frage, Antwort, Zeitpunkt, Herkunft und Korrekturen. Ein neuer Widerspruch ersetzt die alte Angabe nicht stillschweigend. Der aktuelle Stand entsteht durch eine versionierte Projektion. Antworten sind mehrwertig, beispielsweise angegeben, verneint, unbekannt, abgelehnt, nicht erhoben oder widersprüchlich.

Für vorhandene Evidenz $E$, Zielvariable $Y$, Frage $q$ und Antworten $a$ gilt

$$
IG(q)=H(Y\mid E)-\sum_a P(a\mid E,q)H(Y\mid E,q,a).
$$

Normalisierte Informationsgewinne, Relevanz, Aufwand und Sensibilität ergeben die optionale Rangfolge

$$
U(q)=\alpha IG(q)+\beta R(q)-\gamma C(q)-\delta S(q).
$$

1. Fachregeln prüfen Abbruch, Eskalation und obligatorische Fragen vor jeder Optimierung.
2. Bereits beantwortete, verweigerte oder nicht zulässige Fragen entfernen. Widersprüche dürfen eine explizite Klärungsfrage auslösen.
3. Antwortverteilungen aus Trainingsfällen oder einem dokumentierten Simulator schätzen. Fehlen diese, mit einer fachlichen Prioritätenliste beginnen.
4. Eine Frage mit Grund, auswählbaren Antworten und „unbekannt“ anzeigen. Freitext wird als Vorschlag zur Bestätigung strukturiert.
5. Bei Budgetende ungeklärte Pflichtmerkmale sichtbar ausgeben. Das System kann sich enthalten.
6. Im Benchmark alle Strategien dieselben verdeckten Fakten abfragen lassen. Der Antwortsimulator sieht das Goldlabel nur, wenn für die Simulation zwingend erforderlich. Das interviewende Modell sieht es nie.

Beispiel mit fiktiven Werten. Zwei Fragen erzielen 0,40 und 0,34 normierte Information. Bei Aufwand 0,8 und 0,1 sowie Gewicht 0,2 und sonst gleichen Werten erhält die zweite Frage 0,32 statt 0,24. Eine verpflichtende Sicherheitsfrage hat unabhängig davon Vorrang.

### Datenbankkern für ein lokales Experiment

```sql
CREATE TABLE runs (
  run_id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL,
  protocol_digest TEXT NOT NULL,
  split_digest TEXT NOT NULL,
  component_digest TEXT NOT NULL,
  seed INTEGER NOT NULL,
  attempt INTEGER NOT NULL CHECK (attempt > 0),
  state TEXT NOT NULL,
  UNIQUE(study_id, protocol_digest, split_digest, component_digest, seed, attempt)
);
CREATE TABLE predictions (
  run_id TEXT NOT NULL REFERENCES runs(run_id),
  case_id TEXT NOT NULL,
  group_id TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('ok','abstain','failed')),
  value_json TEXT,
  reason_code TEXT,
  PRIMARY KEY(run_id, case_id),
  CHECK ((status = 'ok' AND value_json IS NOT NULL)
      OR (status <> 'ok' AND value_json IS NULL AND reason_code IS NOT NULL))
);
```

Für diesen Ausschnitt umfasst `component_digest` die aufgelöste Strategie einschließlich Konfiguration und Umgebung. Bei SQLite Fremdschlüssel pro Verbindung aktivieren. Vor Freigabe mit dem Splitmanifest abgleichen, ob alle erwarteten Fälle genau einmal vorliegen. Das SQL erzwingt keine gültige JSON-Struktur. Diese Prüfung übernimmt die Vertragsschicht.

## 5. Benchmark und Aktualisierung

### Was ein fairer Vergleich verlangt

Vor dem ersten Ergebnis die Hypothese, den Anwendungsbereich, Ausschlüsse, Mindestverbesserung, Primärmetrik und maximal akzeptablen Schaden festlegen. Protokolländerungen im Git-Verlauf begründen. Es gibt keinen fachübergreifenden Gesamtscore, der juristische Fehler gegen niedrigere GPU-Kosten verrechnet.

```mermaid
flowchart TD
    H["Hypothese und Budget einfrieren"] --> D["Datenrechte und Gruppen prüfen"]
    D --> V["Train und Entwicklung"]
    V --> K["Kandidat und Schwelle fixieren"]
    K --> T["Versiegelter Test mit Baseline"]
    T --> P["Paarweiser Vergleich und Fehleranalyse"]
    P --> G{"Kriterien erfüllt?"}
    G -->|Ja| R["Review und versionierter Bericht"]
    G -->|Nein| N["Negatives Ergebnis dokumentieren"]
    N --> H
```

| Suite | Zweck | Daten | Ausführung |
|---|---|---|---|
| smoke | Installation und Vertragsprüfung | kleine künstliche Grenzfälle | jeder PR, CPU, offline |
| regression | bekannte Fehler reproduzieren | öffentliche versionierte Fixtures | PR mit betroffenen Komponenten |
| development | Modellwahl und Ablationen | train/dev, beliebig oft, Tests protokolliert | manuell oder geplant |
| release | finale Aussage | zuvor unberührter Holdout | kontrollierter Releasejob |
| external | Übertragbarkeit | andere Quelle, Zeit, Einrichtung, Generator oder Klima | vor weitergehenden Aussagen |

Ein öffentlicher Test mit veröffentlichten Labels ist eine Regressionssuite. Für neue wissenschaftliche Aussagen jeweils frische oder extern verwaltete Testfälle vorsehen. Nach Sichtung fehlerhafter Testfälle betroffene Fälle ins Entwicklungsset der nächsten Generation überführen und die historische Auswertung erhalten.

### Einheit des Vergleichs

| Labor | Trenneinheit beim Split | Auswertung | Belastungstest |
|---|---|---|---|
| LexReason | Grundfall samt Varianten, Normänderungsfamilie | Familien-Bootstrap | Rechtsänderung, unvollständiges Datum |

Fälle mit mehreren Gruppenbezügen über verbundene Komponenten zusammenführen. Wenn eine Komponente fast den gesamten Datensatz umfasst, Aufgabe oder Datengrundlage ändern und die Einschränkung dokumentieren. Eine höhere Zahl an Einzelbildern ersetzt keine unabhängigen Ursprünge.

### Statistische Auswertung

Für gepaarte Scores $s$ pro unabhängiger Einheit $i$:

$$
\Delta=\frac{1}{n}\sum_{i=1}^{n}(s_{B,i}-s_{A,i}).
$$

Bei Kostenmetriken die gewünschte Richtung im Bericht ausdrücklich markieren. Beim Bootstrap dieselben gezogenen Gruppen für A und B verwenden. Nichtadditive Metriken wie PR-AUC auf den gezogenen Rohvorhersagen jeweils vollständig neu berechnen. Für zeitliche Abhängigkeiten Block-Bootstrap, für gepaarte binäre Ergebnisse bei unabhängigen Paaren McNemar, für viele bestätigende Vergleiche beispielsweise Holm-Korrektur verwenden. Konfidenzintervalle, Effektgröße und Fallanzahl ausweisen. Bei wenigen Gruppen Einzelergebnisse und Unsicherheit offenlegen.

- **Fehlerquoten.** Geplante Fälle bleiben im Nenner. Technische Abbrüche, fachliche Enthaltung und falsche Antworten getrennt ausweisen. Bedingte Qualität immer neben Coverage berichten.
- **Kalibrierung.** Brier Score als Mittel von $(p_i-y_i)^2$, Reliability Diagram und ECE mit vorab definierten Bin-Grenzen. Kalibrator auf separater Validierungsmenge fitten. Temperature Scaling, Platt Scaling und Isotonic Regression gegeneinander prüfen.
- **Unsicherheit.** Ensembles, MC Dropout und konforme Vorhersagemengen als optionale Strategien. Garantien konformer Verfahren hängen u. a. von der Austauschbarkeit der Daten ab. Bei Verteilungswechsel Abdeckung erneut messen.
- **Leistung.** Kaltstart separat, Warm-up fest, gleiche Parallelität und Batchgröße, GPU vor Zeitmessung synchronisieren. p50/p95, Durchsatz, Peak RAM/VRAM, Token, Modellgröße und Kosten pro erfolgreichem Fall berichten.
- **Stochastik.** Pilot mit mehreren Seeds, danach Stichprobenumfang nach beobachteter Streuung und kleinster relevanter Differenz planen. Bei RL zusätzlich Interquartilsmittel und Leistungsprofile nach [Agarwal et al.](https://arxiv.org/abs/2108.13264) prüfen.

### Beispiel einer Entscheidung über ein Update

Fiktive Regel für LexReason auf einem Entwicklungsbenchmark. Mindestgewinn zwei Prozentpunkte, untere Grenze des gepaarten 95-%-Intervalls über null, keine Regression auf obligatorischen Grenzfällen, p95 maximal 20 % langsamer. A erzielt 80 %, B erzielt 83 %, das Intervall der Differenz liegt bei −1 bis +7 Prozentpunkten. **B bleibt Kandidat.** Die Verbesserung im Punktschätzer reicht nach der vorab festgelegten Regel nicht. Bei einer Studie, die mindestens zwei Punkte mit statistischer Absicherung zeigen soll, muss die untere Grenze selbst über zwei Punkten liegen.

### Ein neues Verfahren hinzufügen

1. Paper, Lizenz, behauptete Verbesserung, erwartete Fehler und Rechenbudget in `research/papers/` erfassen.
2. Eigenen Adapter mit stabiler ID schreiben. Trainingszugriff über separaten Fit-Port, Inferenz ohne Zugriff auf Labels.
3. Testfälle für leere Eingabe, falsche Version, Timeout, beschädigtes Artefakt und reproduzierbare Ausgabe ergänzen.
4. Identische Daten und Einstellungen auf der Entwicklungssuite wiedergeben. Erst nur eine Komponente wechseln.
5. Zwei Modi unterscheiden. Gleiche Ressourcen beantworten die Effizienzfrage. Gleiches Tuningbudget je Modell beantwortet die Frage nach bestmöglicher Leistung.
6. Schwellenwerte vor dem finalen Test sperren. Baseline und Kandidat im selben Laufkontext ausführen.
7. Ergebnis, Negativbefunde, Kosten, bekannte Grenzen und Migration dokumentieren. Erst nach fachlichem Review in die Referenzkonfiguration übernehmen.
8. Alte Gewichte, Container-Digests und Konfigurationen weiter referenzierbar halten, soweit die Lizenz es zulässt.

Bei einem Versionswechsel von Daten und Modell ein 2×2-Experiment mit altem und neuem Modell auf altem und neuem Korpus durchführen, sofern alle Kombinationen zulässig sind. Damit wird sichtbar, ob das Ergebnis auf bessere Daten oder einen Modellwechsel zurückgeht.

### Aktualisierung ohne Verlust historischer Vergleichbarkeit

Monatlich neue Arbeiten aus arXiv, ACL Anthology, OpenReview, Fachzeitschriften, Modellkarten und offiziellen Projektreleases sichten. Geänderte Gesetzesquellen bei einem späteren Aktualitätsversprechen häufiger auf erlaubtem Weg prüfen. Jeder Bericht nennt den letzten erfolgreich verifizierten Quellenstand. Eine fehlgeschlagene Synchronisation sichtbar markieren. Kein automatisches Umschalten auf einen neuen Stand.

| Registerfeld | Beispiel oder Regel |
|---|---|
| paper_id, revision, URL | stabile DOI oder arXiv-ID samt tatsächlich geprüfter Version |
| status | Preprint, begutachtete Veröffentlichung, offizielle Dokumentation, eigener Versuch |
| claim und task | konkrete widerlegbare Aussage für genau eine Aufgabe |
| code, weights, data | getrennte Verfügbarkeit, Herkunft, Lizenz, Zugang und Hash |
| protocol_match | gleiche Population, Splits, Informationslage, Metrik und Budget? |
| reproduction | ausstehend, teilweise, reproduziert, widersprüchlich oder blockiert |
| decision | übernehmen, als Alternative behalten, erneut prüfen oder verwerfen |
| revisit | Auslöser wie neue Gewichte, neuer Datensatz, Fehlerkorrektur oder Lizenzänderung |

Die in den Fachkapiteln verlinkten arXiv-Einträge sind Forschungsbeiträge. Veröffentlichungsstatus und Reproduzierbarkeit einzeln bewerten. Eine Publikation allein garantiert weder offene Gewichte noch weiterverteilbare Daten. Alle Links sind Rechercheeinstiege. Vor einer automatisierten Pipeline Zugänglichkeit, aktuelle Nutzungsrechte und konkrete Revision je Quelle fixieren.

## 6. Betrieb und Sicherheit

### Betriebsprofile

| Profil | Bestandteile | Zweck |
|---|---|---|
| CPU lokal | Python 3.12, uv, JSONL oder SQLite, kleine Fixtures, pytest | Jede Demo ohne externe Dienste |
| Einzelne GPU | PyTorch, optional llama.cpp oder Ollama, Modellcache, lokale Messung | Forschung auf der vorhandenen 8-GB-Karte |
| Team | FastAPI, PostgreSQL, Artefaktspeicher, MLflow, OpenTelemetry, React | parallele Studien mit Rollen |
| Skalierung bei Bedarf | isolierte Worker, Queue, Object Storage, Prometheus/Grafana, später Kubernetes | unabhängige Rechen- oder Vertrauensgrenzen |

Die vorhandene Quadro RTX 4000 und RTX 3050 einzeln profilieren. VRAM nicht als automatisch gemeinsamen Speicher planen. Mit CPU-Baselines, kleinen Embeddings, 4B-Quantisierung, kurzem Kontext und Batchgröße eins beginnen. Gewichte, KV-Cache, Aktivierungen und Treiber benötigen gemeinsam Platz. Keine generelle Zusicherung, dass eine bestimmte Variante auf 8 GB läuft. Kleine 2D-Datensätze, eingefrorene Encoder, LoRA/QLoRA und Gradient Accumulation priorisieren. Größere Diffusions- und Videoläufe optional. Ein OOM bleibt im Ergebnis als Ressourcenfehler sichtbar.

**Windows und Linux.** Plattformneutrale Pfade mit pathlib, UTF-8, UTC, reproduzierbare Pfadauflösung über Konfiguration. WSL2-Daten im Linux-Dateisystem halten, wenn viele kleine Dateien gelesen werden. CPU-Vertragstests unter Windows und Ubuntu. GPU-Performance nur innerhalb einer festen Rechnerklasse vergleichen. C++20, CMake, Conan und ONNX nur bei nachweisbarem Inferenzbedarf. Bei nativer Portierung Vorverarbeitung, Eingabe- und Ausgabetensoren mit dokumentierter Toleranz vergleichen.

### Datenfluss und Bedrohungsmodell

| Risiko | Kontrolle | Nachweis |
|---|---|---|
| Datenabfluss über Traces | Positivliste für Felder, keine Rohprompts, personenbezogenen Objekte oder Medien in Telemetrie | künstliche Marker dürfen in Logs und Reports nicht auftauchen |
| Anweisungen in Quellen | Quellen als Daten, getrennte Systemregeln, keine Werkzeugrechte im Extraktor | Dokument mit fremder Handlungsanweisung ändert keine Berechtigung |
| Unsichere Modellartefakte | versionierte erlaubte Quellen, Hash und Herkunft prüfen, bevorzugt Safetensors, keine unkontrollierte Codeausführung | beschädigter Download beendet Import vor Modellstart |
| Paketverwechslung | eindeutige Paketquelle, Lockfile, freigegebene Wheels, Abhängigkeitsprüfung | unbekannter Paketlieferant wird abgelehnt |
| Fremde Medien und Archive | isolierter Decoder, keine Netzrechte, Limits für Größe, Pfade, Auflösung und Rechenzeit | defekte Datei führt zu kontrolliertem Fehler |
| Zugriff auf fremde Fälle | objektbezogene Autorisierung je Abruf, getrennte Stores, minimale Rechte | zweite Testidentität kann Fall und Artefakt nicht lesen |
| Doppelte Ausführung | eindeutiger Schlüssel, atomisches Commit, idempotenter Consumer | wiederholte Zustellung hinterlässt ein finales Ergebnis |
| Vergifteter Cache | Schlüssel enthält Schema, Daten, Rechtebereich, Modell, Code und Parameter | Rollenwechsel oder neues Modell erzwingt getrennten Eintrag |
| Testdaten im Training | isoliertes Testvolume, Hash- und Gruppenprüfung, Zugriff nur im Scorer | absichtlich überlappende ID blockiert Run |
| Fehlerhafte Freigabe | Review mit Artefaktdigest, Audit-Ereignis, unveränderliches Release | nach Änderung ist neue Freigabe nötig |

Datenklassen `public`, `synthetic-reviewed`, `restricted` und `sensitive` explizit setzen. Unbekannte Herkunft bleibt gesperrt. Sensible Verarbeitung standardmäßig deaktiviert. Für eventuelle reale Anwendungen Datenminimierung, Rechtsgrundlage, Löschkonzept, Berechtigungen, Aufbewahrung, Backup-Löschung und ggf. Datenschutz-Folgenabschätzung vorab klären. Ein pseudonymisierter Datensatz kann weiterhin personenbezogen sein. Löschbare Inhalte von unveränderlichen technischen Ereignissen trennen. Keine identifizierenden Werte in einem dauerhaften Audit-Log.

### CI/CD mit geringem Minutenverbrauch

1. **Pull Request.** Nur betroffene Pakete und deren abhängige Consumer-Suites wählen. Erst Formatting, Lint, Typen, Schema- und Importgrenzen. Dann Unit- und Property-Tests. Für gemeinsame Verträge immer alle fünf Mini-Suiten. Keine GPU, keine echten Fälle, keine externen Modellabfragen.
2. **Merge.** Wheels bauen, in frischer Umgebung installieren, CLI und API testen, Docker-Image falls relevant bauen, SBOM erzeugen und Abhängigkeiten prüfen. Ein gesonderter Job testet, dass kein lokaler Workspace-Import ein fehlendes Wheel verdeckt.
3. **Geplanter Dev-Lauf.** Auf kontrolliertem Runner bei neuen Eingaben oder Komponenten Benchmarks mit freigegebenen Entwicklungsdaten starten. Unveränderte teure Features über validierte Caches wiederverwenden. Keine unüberprüften externen Pull Requests auf privaten Runnern.
4. **Release.** Expliziter manueller Start für geschützte Holdouts, Ergebnisreview, Artefakt-Attestierung, Changelog, reproduzierbare Berichtsgenerierung. Kein automatischer Push vertraulicher Dateien. Kosten- und Laufzeitlimit setzen.
5. **Nach Release.** Rollback auf vorherige Artefaktversion testen. Geänderte Quellen und Softwarestände als neue Kandidaten behandeln. Ein geplanter Aktualisierungslauf öffnet bei Bedarf einen überprüfbaren Änderungsvorschlag.

[GitHub empfiehlt das Fixieren von Actions auf vollständige Commit-SHAs](https://docs.github.com/en/actions/reference/security/secure-use). Standardberechtigung `contents: read`, Schreib- und OIDC-Rechte nur in benötigten Releasejobs. Reusable Workflows ebenfalls unveränderlich referenzieren. Keine lang lebenden Veröffentlichungstoken in den Repos. [MLflow Dataset Tracking](https://mlflow.org/docs/latest/dataset) für Datensatzbezug nutzen, die kanonischen Manifeste dennoch im portablen Format behalten.

### Beobachtbarkeit und Wiederherstellung

Ein Trace spannt `resolve → load → preprocess → infer → score → publish` auf. Attribute sind Run-ID, Komponenten-ID, Dauer, Größenklasse und Fehlercode. Keine Falltexte in Span-Namen. Prometheus-Metriken für Queue-Länge, Versuche, Fehlerquoten, Ressourcen und Latenz, keine Fall-IDs als Labels. Im UI zwischen Datenfehler, Modellfehler, Richtlinienabbruch und Infrastrukturfehler unterscheiden.

Nur vorübergehende Netzwerkfehler mit begrenztem Backoff und Jitter erneut versuchen. Fehlerhafte Eingaben und unzulässige Operationen sofort beenden. Ist ein Modell nicht verfügbar, keinen stillen Ersatz im laufenden Benchmark verwenden. Ein expliziter Fallback ist eine eigene Variante. Wiederherstellung monatlich mit Mini-Studie aus Datenmanifest und Artefaktarchiv testen.

## 7. Umsetzungsplan und Abnahme

### Aufbau der ersten vier Epics

RK-01 bezeichnet das gemeinsame Manifest und die Ergebnisverträge. RK-02 ist der Offline-Runner mit gepaarter Auswertung. RK-04 ist die gemeinsame Interviewlogik mit fachlichen Policies. Diese Bausteine sind geplant. Bis zu ihrem Release die Verträge mit lokalen Testdoubles erproben und die Schnittstellen für beide Implementierungen prüfen.

| Epic | Voraussetzung | Liefergegenstand | Abnahme |
|---|---|---|---|
| LX-01 | RK-02 | Normsnapshot und Stichtage | vor, am und nach Stichtag sowie unbekannt und fehlender Snapshot abgedeckt |
| LX-02 | LX-01 | BM25, RRF, Zeitfilter und Graph | L0 bis L4 auf identischen Familien, Mehrkosten sichtbar |
| LX-03 | LX-02, RK-04 | Fallinterview, Prüfmatrix und Gegenargumente | jede Schlussfolgerung belegt oder ausdrücklich offen |
| LX-04 | LX-03 | Vergleichsfälle und Outcome-Prüfung | unzureichende Kohorte sperrt Prozentangabe |

### Erster Issue-Vorschlag

```yaml
id: LX-01-01
title: "Resolve historical statute versions with explicit abstention"
labels: [type:feature, scope:lexreason, priority:high]
module: case_intake
tests:
  - missing_date
  - before_boundary
  - overlapping_versions
evidence: [test_report, fixture_manifest, limitations]
```

**Arbeitsanweisung für Coding-Agenten.** Zuerst die Fachverträge, das jeweilige Epic und die lokalen Projektregeln lesen. Einen fehlschlagenden Grenzfall schreiben, dann den kleinsten betroffenen Adapter oder Use Case ändern. Keine Referenzlabels oder Entscheidungsschwellen zur Verbesserung eines Testresultats bearbeiten. Geänderte Dateien, ausgeführte Tests, verbleibende Grenzen und Auswirkungen auf ResearchKit im Pull Request festhalten. Fachliche Annahmen als Architecture Decision Record versionieren.

### Definition of Done

- [ ] Frischer Clone startet eine dokumentierte CPU-Demo ohne privaten Schlüssel.
- [ ] Code, Modell, Daten, Split, Umgebung und Konfiguration sind versioniert.
- [ ] Baseline und Kandidat verwenden gleiche zulässige Informationen.
- [ ] Negativfälle, Abbruch, Speichergrenze und Versionsfehler sind getestet.
- [ ] Ergebnis mit Fallzahl, Streuung, Ausfällen, Hardware und Grenzen veröffentlicht oder als noch ungemessen markiert.
- [ ] Quellrechte, Modellbedingungen, Datenschutz und Freigabe der Beispieldaten dokumentiert.
- [ ] CI installiert das gebaute Paket und prüft Windows und Linux entsprechend der Unterstützungsmatrix.
- [ ] Migration und Rückfall auf die letzte funktionierende Version nachvollziehbar.
- [ ] Englisches README, Architekturdiagramm, kurze Demo, Datenkarte, Modellkarte und CITATION.cff aktuell.

### Releasebericht als Vorlage

| Variante | Protokoll und Split | n Gruppen | Primärwert und 95-%-Intervall | Δ zur Referenz | Abdeckung | p95 und VRAM | Entscheidung |
|---|---|---:|---|---|---|---|---|
| Referenz | einzutragen | – | ungemessen | – | – | – | offen |
| Kandidat | einzutragen | – | ungemessen | – | – | – | offen |

Keine erfundenen Beispielwerte als Projektergebnisse übernehmen. Für jedes veröffentlichte Ergebnis einen reproduzierbaren Aufruf und eine Ergebnisdatei verlinken.
