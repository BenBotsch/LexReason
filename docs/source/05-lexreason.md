## 5. LexReason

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

