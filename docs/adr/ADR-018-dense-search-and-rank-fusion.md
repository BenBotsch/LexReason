# ADR-018 Dense search and rank fusion

Status: proposed

Date: 2027-01-01

## Context

[LX-02-02](../planning/features/LX-02-02-dense-and-rrf.md) adds the steps L1 and L2 of the retrieval ladder. L1 searches by meaning with an embedding model, and L2 fuses its ranking with the keyword search of L0. The guide names BGE-M3 or multilingual-e5, alternatively Qwen3 Embedding, and fixes k = 60 for the fusion. It does not choose a model and does not say how a run with a large model stays repeatable.

The model pages were read on 1 January 2027. The sizes are those of the unquantised weights.

| Model | Revision | Licence | Weights | Dimensions | Longest input | Official ONNX file | Input |
|---|---|---|---|---|---|---|---|
| [BGE-M3](https://huggingface.co/BAAI/bge-m3) | `5617a9f61b028005a4858fdac845db406aefb181` | MIT | 2.3 GB | 1024 | 8192 tokens | yes | unchanged text |
| [multilingual-e5-base](https://huggingface.co/intfloat/multilingual-e5-base) | `d128750597153bb5987e10b1c3493a34e5a4502a` | MIT | 1.1 GB | 768 | 512 tokens | yes | prefix `query: ` or `passage: ` |
| [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | `97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3` | Apache-2.0 | 1.2 GB | 1024 | 32K tokens, examples use 8192 | no | instruction for each question |

The units of the confirmed copies were counted with the tokenizer of each model. The heading and, for multilingual-e5, the prefix are included.

| Tokenizer | BGB, 4981 units, above 512 tokens | EGBGB, 831 units, above 512 tokens | Largest unit |
|---|---|---|---|
| BGE-M3 | 6 | 27 | 10149 |
| multilingual-e5-base | 6 | 27 | 10151 |
| Qwen3-Embedding-0.6B | 11 | 35 | 12647 |

The units above 512 tokens include §§ 308 and 309 BGB on prohibited standard terms, Art. 246a § 1 EGBGB and several annexes of the EGBGB. The largest unit is annex 6 of the EGBGB, and no other unit exceeds 8192 tokens with the tokenizer of BGE-M3. All units of the fictional laws `qgb` and `vgb` have at most 72 tokens with any of the three tokenizers.

The weights exceed what CI should load for every commit, and results of floating point calculations can differ between processors.

## Decision

1. **Model.** L1 uses BGE-M3 in the revision above. It is the only candidate that reads almost every unit without cutting it, needs no prefix or instruction and offers an official ONNX file. The choice rests on these properties and is made before any result exists. It is not changed because of a result of this feature.
2. **Pinning.** A manifest in `data/manifests/models/` names the repository, the revision, the licence and the SHA-256 digest and size of every loaded file. A file with another digest is refused before it is opened. Only the ONNX files and the tokenizer are loaded, so no code of the model repository is executed. The weights stay in the ignored folder `.sources/` and are never committed.
3. **Runtime.** The encoder runs on the CPU with `onnxruntime` and `tokenizers`. Both belong to a separate dependency group `embedding`, which neither the package nor CI needs. The free memory of the two local graphics cards depends on other programs, and a CPU suffices for the few short texts.
4. **Text.** The model reads the heading, a line break and the text of a unit, which are the same words that BM25 searches. A question is read unchanged. The vector of the first token is normalised, as the configuration of the model prescribes. A text above 8192 tokens is refused and never cut silently.
5. **Stored vectors.** `scripts/embed.py` writes the vectors of the fictional units and questions as 32-bit numbers together with the digest of each text and of the manifest. They are committed, which are 168 vectors with about 0.7 MB. The studies and CI read only these files, and a text without a matching digest makes the run fail. Running the script again with `--check` compares new vectors with the stored ones and allows a deviation of the cosine similarity of at most 0.0001.
6. **L1.** The search is exact and compares the question with every unit by cosine similarity. There is no approximate index and no threshold. The address decides a tie. The sparse and the multi-vector output of BGE-M3 are not used, because they would be further methods for [LX-02-07](../planning/features/LX-02-07-further-retrieval-methods.md).
7. **L2.** Reciprocal rank fusion adds 1 / (60 + rank) for the first 100 units of the ranking of L0 and of L1. A unit missing from a ranking gets nothing from it. Both rankings have the same weight, the address decides a tie, and neither value is tuned.
8. **Same conditions.** All three variants share the units, the budget, the neighbours and the token count of [ADR-016](ADR-016-keyword-baseline.md). L1 against L0 exchanges the ranking, and L2 against L1 adds only the keyword ranking and the fusion.
9. **Studies.** `lex-ret-003` runs L0, L1 and L2 on the 40 questions of the law `qgb` with version 1 of the protocol, because 12 of them avoid the words of their provision. `lex-ret-004` runs the same variants on the 24 questions of the law `vgb` with version 2 and adds the evidence spans. Data, labels and both protocols stay unchanged. The primary comparison is L1 against L0 in Recall@5 on `lex-ret-003`. L2 against L0 and L2 against L1 are secondary, and every difference is paired by group with an interval.
10. **Cost.** `scripts/embed.py` also records the time for loading, per unit and per question, the peak memory, the processor and the versions of the packages in a separate file. These values describe one run and are not compared by CI.

## Considered alternatives

- multilingual-e5-base has half the size and the same licence, but it would cut 33 units of the two laws, including §§ 308 and 309 BGB. Splitting them would change the unit of ADR-016.
- Qwen3-Embedding-0.6B reads long texts as well. It needs PyTorch or a conversion by a third party, and the wording of its instruction would be one more free choice.
- Choosing the best of the three models on the fictional questions would tune the model on the data that measure it. A comparison of models needs reviewed questions, which follow in [LX-02-09](../planning/features/LX-02-09-questions-on-the-current-bgb.md).
- `sentence-transformers` is convenient but brings PyTorch and `transformers` for one matrix product and one forward pass.
- Loading the model in CI would test the encoder on every commit, but it costs 2.3 GB per run and depends on an external service.
- Quantised weights are smaller, but they would add a second difference to the published model.

## Consequences

CI repeats the ranking, the fusion and all metrics, but it does not repeat the vectors. The step from the text to the vector is repeatable only on a computer with the model, and the report has to say so.

L1 gives every question a full ranking, so neither L1 nor L2 ever abstains. A threshold would need data for its calibration and is not invented here. With 71 and 33 units, the dense ranking covers the whole law, so the limit of 100 has no effect in these studies.

The number of returned units stays the same, so the span precision can rise only by finding more evidence. The questions were written by a language model, and L0 has already been measured on them. The result shows the mechanics and no legal quality.

## Open points

- Annex 6 of the EGBGB has 10149 tokens. How such a unit is searched is decided before the first index of the real laws.
- The model page names German neither as a strength nor as a weakness, and the training data were not examined. Whether the model has seen texts of German law is unknown.
- The time and the memory are unmeasured until the feature is implemented.

## Origin

The guide supplies the three models, the fusion with k = 60 and the equal budget. The choice of the model, the pinning, the runtime, the stored vectors, the depth of the fusion and the two studies are new assumptions, and the maintainer has not accepted them yet.
