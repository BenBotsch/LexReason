"""Write the vectors of the fictional units and questions with the pinned model.

`fetch` downloads the files of the manifest into `.sources/models`, `write` computes and
stores the vectors with a record of the cost, and `check` compares new vectors with the
stored ones. Run it with `uv run --group embedding python scripts/embed.py COMMAND`. The
option `--target ladder` selects the law of the retrieval ladder, whose vectors lie in a
folder of their own.
"""

import argparse
import importlib.metadata
import json
import platform
import shutil
import sys
import time
import urllib.request
from collections.abc import Callable, Iterable, Sequence
from math import sqrt, sumprod
from pathlib import Path
from typing import Any, NamedTuple

from lexreason.dense import ModelManifest, Vectors, passage
from lexreason.retrieval import Unit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # For the studies, which are no part of the package.

from studies.lex_ret_001.strategy import load_units  # noqa: E402
from studies.lex_ret_002.strategy import load_law  # noqa: E402
from studies.lex_ret_005.strategy import Law  # noqa: E402

MANIFEST = ROOT / "data" / "manifests" / "models" / "bge-m3.json"
MODEL = ROOT / ".sources" / "models" / "bge-m3"
EXAMPLES = ROOT / "data" / "synthetic_examples"
TOLERANCE = 1e-4

type Encoder = Callable[[str], Sequence[float]]


def section_texts() -> tuple[list[str], list[str]]:
    """Return the passages and the questions of the laws `qgb` and `vgb`."""
    units: Iterable[Unit] = (
        *load_units(EXAMPLES / "retrieval" / "law.json"),
        *load_law(EXAMPLES / "evidence_spans" / "law.json")[1],
    )
    return [passage(unit) for unit in units], _questions("retrieval", "evidence_spans")


def ladder_texts() -> tuple[list[str], list[str]]:
    """Return the passages of all versions of the law `tgb` and its questions.

    A text that two versions share appears once.
    """
    entries = Law.load(EXAMPLES / "ladder" / "law.json").entries
    passages = (passage(Unit("", "", entry.heading, entry.text)) for entry in entries)
    return list(dict.fromkeys(passages)), _questions("ladder")


def _questions(*names: str) -> list[str]:
    return [
        case["question"]
        for name in names
        for case in json.loads((EXAMPLES / name / "cases.json").read_text(encoding="utf-8"))[
            "cases"
        ]
    ]


class Target(NamedTuple):
    """Texts with the folder of their vectors and the record of the cost."""

    texts: Callable[[], tuple[list[str], list[str]]]
    vectors: Path
    cost: Path
    command: str


TARGETS = {
    "sections": Target(
        section_texts,
        EXAMPLES / "embeddings",
        ROOT / "reports" / "encoder-bge-m3.json",
        "python scripts/embed.py write",
    ),
    "ladder": Target(
        ladder_texts,
        EXAMPLES / "embeddings_ladder",
        ROOT / "reports" / "encoder-bge-m3-ladder.json",
        "python scripts/embed.py write --target ladder",
    ),
}


def fetch(manifest: ModelManifest, folder: Path) -> None:
    """Download missing files in the pinned revision and compare all of them.

    Raises:
        OSError: If a file cannot be read.
        ValueError: If a file differs from the manifest.
    """
    for file in manifest.files:
        target = folder / file.path
        if target.is_file():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        address = (
            f"https://huggingface.co/{manifest.repository}/resolve/{manifest.revision}/{file.path}"
        )
        partial = target.with_name(target.name + ".part")
        with urllib.request.urlopen(address, timeout=60) as response, partial.open("wb") as stream:
            shutil.copyfileobj(response, stream, 1 << 20)
        partial.replace(target)
    manifest.verify(folder)


def load_encoder(manifest: ModelManifest, folder: Path) -> Encoder:
    """Verify the files and load the model on the CPU.

    Raises:
        ValueError: If a file differs from the manifest.
    """
    manifest.verify(folder)
    # Only this function needs the group `embedding`.
    from onnxruntime import InferenceSession  # noqa: PLC0415
    from tokenizers import Tokenizer  # noqa: PLC0415

    tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
    tokenizer.no_truncation()
    tokenizer.no_padding()
    session = InferenceSession(
        str(folder / "onnx" / "model.onnx"), providers=["CPUExecutionProvider"]
    )

    def infer(ids: list[int]) -> Sequence[float]:
        inputs = {"input_ids": [ids], "attention_mask": [[1] * len(ids)]}
        output: Any = session.run(["token_embeddings"], inputs)[0]
        first: Sequence[float] = output[0][0].tolist()
        return first

    return lambda text: encode(text, lambda item: tokenizer.encode(item).ids, infer, manifest)


def encode(
    text: str,
    tokenize: Callable[[str], list[int]],
    infer: Callable[[list[int]], Sequence[float]],
    manifest: ModelManifest,
) -> Sequence[float]:
    """Return the normalised vector of the first token.

    Raises:
        ValueError: If the text is longer than the limit of the model. It is never cut.
    """
    ids = tokenize(text)
    if len(ids) > manifest.max_tokens:
        raise ValueError(f"the text has {len(ids)} tokens, the model reads {manifest.max_tokens}")
    vector = infer(ids)
    length = sqrt(sumprod(vector, vector))
    return [value / length for value in vector]


def deviation(stored: Vectors, new: Vectors, items: Iterable[str]) -> float:
    """Return the largest distance of the cosine similarity from 1."""
    return max(abs(1 - sumprod(stored[text], new[text])) for text in items)


def peak_memory() -> int:
    """Return the largest physical memory of this process in bytes."""
    if sys.platform == "win32":
        import ctypes  # noqa: PLC0415
        from ctypes import wintypes  # noqa: PLC0415

        class Counters(ctypes.Structure):
            _fields_ = (
                ("cb", wintypes.DWORD),
                ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("others", ctypes.c_size_t * 7),
            )

        counters = Counters(cb=ctypes.sizeof(Counters))
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        read = kernel.K32GetProcessMemoryInfo
        read.argtypes = (wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD)
        if not read(kernel.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
            raise ctypes.WinError(ctypes.get_last_error())
        return int(counters.PeakWorkingSetSize)
    import resource  # noqa: PLC0415

    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024


def main() -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("fetch", "write", "check"))
    parser.add_argument("--target", choices=TARGETS, default="sections")
    parser.add_argument("--processor", help="name of the processor for the record of the cost")
    args = parser.parse_args()
    target = TARGETS[args.target]
    manifest = ModelManifest.load(MANIFEST)
    if args.command == "fetch":
        fetch(manifest, MODEL)
        print("all files match the manifest")
        return 0
    start = time.perf_counter()
    encoder = load_encoder(manifest, MODEL)
    seconds = {"load_and_verify": time.perf_counter() - start}
    passages, questions = target.texts()
    values: dict[str, Sequence[float]] = {}
    for name, items in (("per_unit", passages), ("per_question", questions)):
        start = time.perf_counter()
        values |= {text: encoder(text) for text in items}
        seconds[name] = (time.perf_counter() - start) / len(items)
    new = Vectors.of(manifest, values)
    if args.command == "check":
        largest = deviation(Vectors.load(target.vectors, manifest), new, values)
        print(f"largest deviation of the cosine similarity: {largest:.2e}")
        return int(largest > TOLERANCE)
    new.save(target.vectors)
    record = {
        "schema": "encoder-cost@1",
        "command": target.command,
        "model": manifest.digest,
        "units": len(passages),
        "questions": len(questions),
        "seconds": {name: round(value, 4) for name, value in seconds.items()},
        "peak_memory_bytes": peak_memory(),
        "processor": args.processor or platform.processor(),
        "system": platform.platform(),
        "versions": {
            "python": platform.python_version(),
            **{name: importlib.metadata.version(name) for name in ("onnxruntime", "tokenizers")},
        },
    }
    target.cost.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {len(values)} vectors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
