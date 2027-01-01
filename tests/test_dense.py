"""Tests of the dense search, the rank fusion and the script for the vectors."""

import importlib.util
import json
import re
import subprocess
import sys
from hashlib import sha256
from math import sqrt
from pathlib import Path

import pytest

from lexreason.dense import (
    DenseSearch,
    FusedSearch,
    ModelManifest,
    Vectors,
    fuse,
    passage,
)
from lexreason.retrieval import Hit, Unit

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "manifests" / "models" / "bge-m3.json"
CONTENT = b"weights"
UNITS = tuple(
    Unit(address, address, heading, "Text")
    for address, heading in (("b", "Kauf"), ("a", "Miete"), ("c", "Leihe"))
)


def load_script():
    spec = importlib.util.spec_from_file_location("embed", ROOT / "scripts" / "embed.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


embed = load_script()


def write_manifest(folder: Path, **changes: object) -> ModelManifest:
    data = {
        "repository": "example/model",
        "revision": "0" * 40,
        "license_ref": "MIT",
        "dimensions": 2,
        "max_tokens": 3,
        "files": [
            {
                "path": "model.bin",
                "size": len(CONTENT),
                "sha256": sha256(CONTENT).hexdigest(),
            }
        ],
    }
    path = folder / "manifest.json"
    path.write_text(json.dumps(data | changes), encoding="utf-8")
    return ModelManifest.load(path)


def example(manifest: ModelManifest) -> Vectors:
    kauf, miete, leihe = (passage(unit) for unit in UNITS)
    return Vectors.of(
        manifest, {kauf: (0.6, 0.8), miete: (0.6, 0.8), leihe: (0, 1), "Frage": (1, 0)}
    )


def test_rrf_formula() -> None:
    hits = fuse([["a", "b", "c"], ["b", "a", "d"]], 10)
    assert hits == (
        Hit("a", pytest.approx(1 / 61 + 1 / 62)),
        Hit("b", pytest.approx(1 / 62 + 1 / 61)),
        Hit("c", pytest.approx(1 / 63)),
        Hit("d", pytest.approx(1 / 63)),
    )


def test_rrf_tie_and_missing_rank() -> None:
    # "z" has the first rank in one ranking only and loses against two second ranks.
    assert [hit.address for hit in fuse([["z", "m"], ["b", "m"]], 10)] == ["m", "b", "z"]
    assert [hit.address for hit in fuse([["z"], []], 10)] == ["z"]
    assert fuse([[], []], 10) == ()
    assert len(fuse([["a", "b", "c"]], 2)) == 2
    with pytest.raises(ValueError, match="twice"):
        fuse([["a", "a"]], 10)
    with pytest.raises(ValueError, match="limit"):
        fuse([["a"]], 0)


def test_fusion_reads_a_fixed_depth() -> None:
    class Recorder:
        limits: list[int] = []  # noqa: RUF012

        def search(self, question: str, limit: int) -> tuple[Hit, ...]:
            self.limits.append(limit)
            return (Hit("a", 1.0),)

    assert FusedSearch(Recorder(), Recorder()).search("Frage", 5)[0].address == "a"
    assert Recorder.limits == [100, 100]


def test_dense_ranking_by_hand(tmp_path: Path) -> None:
    hits = DenseSearch(UNITS, example(write_manifest(tmp_path))).search("Frage", 10)
    assert hits == (
        Hit("a", pytest.approx(0.6)),
        Hit("b", pytest.approx(0.6)),
        Hit("c", pytest.approx(0)),
    )


def test_dense_search_refuses_bad_units(tmp_path: Path) -> None:
    vectors = example(write_manifest(tmp_path))
    with pytest.raises(ValueError, match="twice"):
        DenseSearch([UNITS[0], UNITS[0]], vectors)
    with pytest.raises(ValueError, match="nothing to search"):
        DenseSearch([], vectors)


def test_embedding_revision_pinned(tmp_path: Path) -> None:
    manifest = ModelManifest.load(MANIFEST)
    assert re.fullmatch(r"[0-9a-f]{40}", manifest.revision)
    assert manifest.license_ref == "MIT"
    assert manifest.files
    assert all(re.fullmatch(r"[0-9a-f]{64}", file.sha256) for file in manifest.files)
    for revision in ("main", "5617a9f"):
        with pytest.raises(ValueError, match="full commit"):
            write_manifest(tmp_path, revision=revision)
    with pytest.raises(ValueError, match="names no file"):
        write_manifest(tmp_path, files=[])


def test_changed_model_file_is_refused(tmp_path: Path) -> None:
    manifest = write_manifest(tmp_path)
    with pytest.raises(ValueError, match="missing"):
        manifest.verify(tmp_path)
    (tmp_path / "model.bin").write_bytes(CONTENT)
    manifest.verify(tmp_path)
    for changed in (CONTENT.upper(), CONTENT + b"x"):
        (tmp_path / "model.bin").write_bytes(changed)
        with pytest.raises(ValueError, match="differs"):
            manifest.verify(tmp_path)
        # The check comes before any library reads a file, so the group is not needed here.
        with pytest.raises(ValueError, match="differs"):
            embed.load_encoder(manifest, tmp_path)


def test_stale_vector_is_refused(tmp_path: Path) -> None:
    manifest = write_manifest(tmp_path)
    vectors = example(manifest)
    with pytest.raises(ValueError, match="no stored vector"):
        DenseSearch([Unit("a", "a", "Miete", "Text.")], vectors)
    with pytest.raises(ValueError, match="no stored vector"):
        DenseSearch(UNITS, vectors).search("Frage?", 10)
    vectors.save(tmp_path)
    other = write_manifest(tmp_path, revision="1" * 40)
    with pytest.raises(ValueError, match="another model"):
        Vectors.load(tmp_path, other)


def test_vectors_survive_a_round_trip(tmp_path: Path) -> None:
    manifest = write_manifest(tmp_path)
    example(manifest).save(tmp_path)
    loaded = Vectors.load(tmp_path, manifest)
    assert loaded["Frage"] == (1, 0)
    assert loaded[passage(UNITS[0])] == pytest.approx((0.6, 0.8))
    content = (tmp_path / "vectors.bin").read_bytes()
    (tmp_path / "vectors.bin").write_bytes(content[:-4])
    with pytest.raises(ValueError, match="do not match"):
        Vectors.load(tmp_path, manifest)


@pytest.mark.parametrize(
    ("vector", "message"), [((1.0,), "wrong length"), ((1.0, 1.0), "not normalised")]
)
def test_invalid_vector_is_refused(tmp_path: Path, vector: tuple[float, ...], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        Vectors.of(write_manifest(tmp_path), {"Frage": vector})


def test_long_text_is_refused(tmp_path: Path) -> None:
    manifest = write_manifest(tmp_path)

    def tokenize(text: str) -> list[int]:
        return [len(word) for word in text.split()]

    def infer(ids: list[int]) -> list[float]:
        return [float(ids[0]), 4.0]

    assert embed.encode("abc a a", tokenize, infer, manifest) == pytest.approx((0.6, 0.8))
    with pytest.raises(ValueError, match="4 tokens"):
        embed.encode("abc a a a", tokenize, infer, manifest)


def test_deviation_finds_another_vector(tmp_path: Path) -> None:
    manifest = write_manifest(tmp_path)
    stored = example(manifest)
    assert embed.deviation(stored, stored, ["Frage"]) == 0
    moved = Vectors.of(manifest, {"Frage": (sqrt(1 - 0.02**2), 0.02)})
    assert embed.deviation(stored, moved, ["Frage"]) > embed.TOLERANCE


@pytest.mark.parametrize("name", embed.TARGETS)
def test_stored_vectors_cover_exactly_the_texts(name: str) -> None:
    manifest, target = ModelManifest.load(MANIFEST), embed.TARGETS[name]
    vectors = Vectors.load(target.vectors, manifest)
    expected = {text for items in target.texts() for text in items}
    assert all(len(vectors[text]) == manifest.dimensions for text in expected)
    index = json.loads((target.vectors / "vectors.json").read_text(encoding="utf-8"))
    assert len(index["texts"]) == len(expected)
    assert json.loads(target.cost.read_text(encoding="utf-8"))["model"] == manifest.digest


def test_package_needs_no_model_library() -> None:
    code = (
        "import sys, lexreason.dense, studies.lex_ret_004.lab, studies.lex_ret_007.lab;"
        "sys.exit(bool({'onnxruntime', 'tokenizers', 'numpy'} & set(sys.modules)))"
    )
    subprocess.run([sys.executable, "-c", code], cwd=ROOT, check=True)
