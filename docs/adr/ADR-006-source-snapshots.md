# ADR-006 Confirmed snapshots of external sources

Status: accepted

Date: 2026-12-31

## Context

A statement about a norm is worth nothing if the text behind it can change unnoticed. The site Gesetze im Internet replaces its files without keeping earlier versions, and it can change their form at any time. The guide asks for unchanged bytes, quarantine after a changed schema, confirmed snapshots only and a possible rollback. It leaves open who confirms, where the bytes are stored and how sentences are counted.

## Decision

Each source has a ledger in `data/manifests/sources/`. It lists every copy with its digest, address, time of retrieval and parser version, and every activation with its time. Entries are only added. The bytes are stored under their digest in the local folder `.sources`, which is not committed.

A retrieved copy is `pending` or `quarantined`. It is quarantined when the digest of the published schema differs from the examined one, when an element or a text stands where this schema does not permit it, or when a provision has an unknown label or an ambiguous address. The bytes are kept in both cases. A copy becomes `confirmed` when a person activates it, and an agent does not do this without an explicit instruction. Quarantine cannot be lifted by a confirmation. It needs a new version of the parser, which examines the stored bytes again.

The last activation names the active copy. A rollback adds an activation of a copy that was confirmed before. A new version of the parser requires a new confirmation, because it can change addresses.

An address consists of the law, the article or section, the paragraph, the sentence and the number, for example `bgb/par-434/abs-2/satz-1/nr-3`. A section with a single unnumbered paragraph has no paragraph in its address. The source does not mark sentences, so the parser derives them from full stops, abbreviations and references. A list belongs to the sentence in which it starts. Annexes have one address for the whole text.

## Consequences

A changed file never reaches a statement without a decision by a person. A harmless change of the schema stops the update as well, which is intended. A fresh clone contains the ledgers but no bytes, so the real files have to be retrieved, and a copy that the site has replaced cannot be retrieved again. The offline suite of [LX-01-05](../planning/features/LX-01-05-temporal-mini-suite.md) needs a decision whether the required excerpts may be committed.

A derived sentence number can differ from the official count. A sentence inside a number has no address of its own, and references to footnotes are not linked. The ledger records no name of the person who confirms, because the Git history already shows who committed the change.

The source states the last change of a law and no period of validity. The time model of [LX-01-03](../planning/features/LX-01-03-applicable-snapshot-or-abstain.md) must not derive an interval from it.

## Origin

[Chapter 5](../source/05-lexreason.md) of the guide requires the snapshots, the quarantine and the rollback. The rules for the confirmation, the storage and the sentences are new. The maintainer accepted them on 2026-12-31.
