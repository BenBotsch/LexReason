# Experiments

## Hypothesis

Temporal selection with transitional rules lowers the share of wrong norm versions compared with the same hybrid search without it. The primary metric is the correct version per uniquely solvable case.

## Variants

| ID | Variant | Controlled question |
|---|---|---|
| L0 | BM25 and a rule-based checklist | What does a simple keyword search achieve? |
| L1 | BGE-M3 or multilingual-e5, alternatively Qwen3 Embedding | Do semantics help with lay descriptions? |
| L2 | BM25 and dense search with reciprocal rank fusion | What does the combination improve? |
| L3 | L2 with temporal selection and transitional rules | Does the share of wrong versions fall? |
| L4 | L3 with typed references, at most two edges | Are exceptions found that are spread over several norms? |
| L5 | L4 with cross-encoder and a separately tested search for counterarguments | How do completeness and cost change? |

With reciprocal rank fusion, document $d$ gets the value $\sum_{r:d\in r}1/(k+rank_r(d))$. The starting value $k=60$ is fixed in advance. All strategies get the same final budget of passages and tokens, which [ADR-016](../adr/ADR-016-keyword-baseline.md) fixes for L0 and all later steps. The [first report](../../reports/retrieval-v1.md) of L0 shows its mechanics on a fictional law. [ADR-018](../adr/ADR-018-dense-search-and-rank-fusion.md) fixes BGE-M3 for L1 without a comparison of models, and a [report](../../reports/dense-and-rrf-v1.md) compares L0, L1 and L2 on two fictional laws. [ADR-019](../adr/ADR-019-temporal-selection-and-exceptions.md) fixes L3 and L4, and a [report](../../reports/retrieval-ladder-v1.md) compares all five steps on a fictional law with several versions. SPLADE, ColBERT, MMR, query decomposition, HyDE, iterative search, RAPTOR, Self-RAG, Corrective RAG, LightRAG and [HippoRAG](https://arxiv.org/abs/2405.14831) are later candidates and are compared one at a time. A generated hypothetical passage is never evidence.

## First gold case

[Art. 229 § 58 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__58.html) refers contracts of sale concluded before 1 January 2022 to the earlier version of the law. The current page of [§ 477 BGB](https://www.gesetze-im-internet.de/bgb/__477.html) must therefore not replace the historical state without a check. If the corpus lacks the documented earlier version, the correct result is `missing_historical_source`. A matching search hit is not enough.

## Data and metrics

The pilot has 20 constructed base cases with three date variants each. These 60 examples are 20 groups. The variants lie immediately before the key date, on or after it and without a known date. Contradictions, missing historical sources and irrelevant instructions inside documents are tested separately, and the [first report](../../reports/robustness-v1.md) covers their mechanics on a fictional law.

Secondary metrics are Recall@5, nDCG@10, completeness of the elements, supported statements, false citations, number of questions and correct abstention on unsolvable cases. A public release fails on any invented source in the binding suite.

## Evidence spans

[LegalBench-RAG](https://arxiv.org/abs/2408.10343) motivates an additional measurement of short passages. The exact location is assessed even if the title of the document is correct. All marked character intervals are united per document version. For the returned positions $R$ and the reference $G$, the following holds.

$$
P=\frac{|R\cap G|}{|R|},\qquad R_{span}=\frac{|R\cap G|}{|G|},\qquad F_1=\frac{2|R\cap G|}{|R|+|G|}
$$

Only cases that require evidence and have a non-empty $G$ enter the metric. Without an output, F1 and recall are zero and precision is undefined. As a worked example and not as a measurement, a hit of 300 characters that contains the whole reference of 60 characters has 20% precision, 100% recall and 33.3% F1. Returning a complete law therefore does not count as a precise search. [ADR-017](../adr/ADR-017-evidence-spans.md) defines the positions and the treatment of undefined values, and a [report](../../reports/retrieval-v2.md) shows the mechanics on a fictional law.

## Diagnosis with reference passages

The same generator receives reference passages, retrieved passages and deliberately irrelevant passages. If it already fails with the reference passages, the check of the elements has to improve first. If the gap between reference and search is large, the retriever has to improve first. This experiment is an isolated diagnosis and runs only after the configuration is frozen.

## Proposed study plan

The LexReason guide contains a template for the first study. Its symbolic names have to be resolved to real versions, rights and digests before a run. The fixtures only test the mechanics, so meaningful measurements need frozen development and test manifests. The [extraction](../planning/guide-extraction.md#differences-from-the-guide) lists where the template differs from the current planning.

| Field | Value |
|---|---|
| Study | `lx-pilot-001`, schema version 1.0 |
| Protocol | `lex.temporal@1` |
| Dataset and split | `lexreason-fixtures@1`, `case_family@1`, grouped by `case_family` |
| Variants | `hybrid` revision 1 and `temporal` revision 1 |
| Primary metric | `applicable_version_accuracy@1`, higher is better |
| Seeds | 17, 29 and 43 |
| Fixed settings | `top_k` 5, language `de`, at most six questions, network disabled |

The intervals come from a bootstrap over families. The stress tests are a change of the law and an incomplete date.

## External benchmarks

[GerDaLIR](https://aclanthology.org/2021.nllp-1.13/) covers German retrieval, [BenGER](https://arxiv.org/abs/2605.28183) subsumption and [Asking For An Old Friend](https://arxiv.org/abs/2605.23497) temporal errors. [OpenLegalRetrieval-DE](https://huggingface.co/datasets/VAGOsolutions/openlegalretrieval-de/blob/main/README.md) with 23,620 queries is used strictly by its evaluation terms and never for model selection or prompt optimisation. [MultiEURLEX](https://arxiv.org/abs/2109.00904) for classification, [CUAD](https://www.atticusprojectai.org/cuad) and [ContractNLI](https://stanfordnlp.github.io/contract-nli/) for contracts and [Legal RAG Bench](https://arxiv.org/abs/2603.01710) as a template for end-to-end measurement are separate tasks. Results from other legal systems prove nothing about quality in German law.
