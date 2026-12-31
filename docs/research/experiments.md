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

With reciprocal rank fusion, document $d$ gets the value $\sum_{r:d\in r}1/(k+rank_r(d))$. The starting value $k=60$ is fixed in advance. All strategies get the same final budget of passages and tokens. SPLADE, ColBERT, MMR, query decomposition, HyDE, iterative search, RAPTOR, Self-RAG, Corrective RAG, LightRAG and [HippoRAG](https://arxiv.org/abs/2405.14831) are later candidates and are compared one at a time. A generated hypothetical passage is never evidence.

## First gold case

[Art. 229 § 58 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__58.html) refers contracts of sale concluded before 1 January 2022 to the earlier version of the law. The current page of [§ 477 BGB](https://www.gesetze-im-internet.de/bgb/__477.html) must therefore not replace the historical state without a check. If the corpus lacks the documented earlier version, the correct result is `missing_historical_source`. A matching search hit is not enough.

## Data and metrics

The pilot has 20 constructed base cases with three date variants each. These 60 examples are 20 groups. The variants lie immediately before the key date, on or after it and without a known date. Contradictions, missing historical sources and irrelevant instructions inside documents are tested separately.

Secondary metrics are Recall@5, nDCG@10, completeness of the elements, supported statements, false citations, number of questions and correct abstention on unsolvable cases. A public release fails on any invented source in the binding suite.

## External benchmarks

[GerDaLIR](https://aclanthology.org/2021.nllp-1.13/) covers German retrieval, [BenGER](https://arxiv.org/abs/2605.28183) subsumption and [Asking For An Old Friend](https://arxiv.org/abs/2605.23497) temporal errors. [OpenLegalRetrieval-DE](https://huggingface.co/datasets/VAGOsolutions/openlegalretrieval-de/blob/main/README.md) with 23,620 queries is used strictly by its evaluation terms and never for model selection or prompt optimisation. [MultiEURLEX](https://arxiv.org/abs/2109.00904) for classification, [CUAD](https://www.atticusprojectai.org/cuad) and [ContractNLI](https://stanfordnlp.github.io/contract-nli/) for contracts and [Legal RAG Bench](https://arxiv.org/abs/2603.01710) as a template for end-to-end measurement are separate tasks. Results from other legal systems prove nothing about quality in German law.
