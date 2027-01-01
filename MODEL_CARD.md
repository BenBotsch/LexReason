# Model card

The repository uses one model and trains none. It contains no weights. Only the vectors of fictional texts are committed.

## BGE-M3 as the encoder of the dense search

| Point | Value |
|---|---|
| Publisher and name | [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) |
| Revision | `5617a9f61b028005a4858fdac845db406aefb181` |
| Licence | MIT, as stated on the model page on 2027-01-01 |
| Files | ONNX files and tokenizer of the publisher, 2.28 GB, with digests in the [manifest](data/manifests/models/bge-m3.json) |
| Output | Vector of the first token with 1024 dimensions, normalised |
| Longest input | 8192 tokens. A longer text is refused and never cut. |
| Runtime | `onnxruntime` on the CPU with 32-bit weights |

## Use

The model turns the units of a law and a question into vectors. The search ranks the units by cosine similarity, and a second variant fuses this ranking with the keyword search. [ADR-018](docs/adr/ADR-018-dense-search-and-rank-fusion.md) explains why this model was chosen without a comparison of models and why the choice does not change because of the results.

The model does not assess a case, select the version of a norm or write text. A similar text is no evidence that a provision applies.

## Results

The model was measured on three fictional laws only. On `qgb` with 40 questions, the dense search reached a Recall@5 of 0.967 against 0.750 of the keyword search, and the fusion reached 0.867. The [report](reports/dense-and-rrf-v1.md) contains all values with their intervals. The [report of the ladder](reports/retrieval-ladder-v1.md) contains the values on `tgb`, a law with several versions. They show the mechanics and no legal quality. The quality on real German law is unmeasured.

The [record of the cost](reports/encoder-bge-m3.json) comes from one run on one computer. A unit took 0.21 seconds, a question 0.15 seconds, and the largest physical memory was 1.58 GB. The vectors of `tgb` have a [record](reports/encoder-bge-m3-ladder.json) of their own.

## Known limits

- The dense search always returns something, even if no unit fits. It has no threshold.
- The training data were not examined. Whether they contain texts of German law is unknown.
- Social bias and the behaviour with spelling mistakes or other languages were not tested.
- Annex 6 of the EGBGB has 10149 tokens and cannot be encoded as one unit.

## Repeating the vectors

The first command downloads 2.28 GB into the ignored folder `.sources`, and the other ones compare new vectors with the committed ones. The studies and the tests need neither the model nor these packages.

```sh
uv run --group embedding python scripts/embed.py fetch
uv run --group embedding python scripts/embed.py check
uv run --group embedding python scripts/embed.py check --target ladder
```
