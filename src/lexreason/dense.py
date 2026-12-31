"""Search by meaning over stored vectors and reciprocal rank fusion.

The module needs no model. `scripts/embed.py` writes the vectors once, and a text whose
content has changed since then is refused. ADR-018 explains the choices.
"""

import json
import struct
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from hashlib import file_digest, sha256
from math import isclose, sumprod
from pathlib import Path
from typing import Protocol

from lexreason.retrieval import Hit, Unit

RRF_K = 60
RRF_DEPTH = 100
_INDEX, _VALUES = "vectors.json", "vectors.bin"
_SCHEMA = "stored-vectors@1"


@dataclass(frozen=True, slots=True)
class ModelFile:
    """File of a model with its size in bytes and its SHA-256 digest."""

    path: str
    size: int
    sha256: str


@dataclass(frozen=True, slots=True)
class ModelManifest:
    """Pinned model.

    Attributes:
        repository: Name of the repository of the publisher.
        revision: Full commit of the repository.
        license_ref: SPDX identifier of the licence.
        dimensions: Length of a vector.
        max_tokens: Longest input that the model reads.
        files: All files that are loaded.
        digest: SHA-256 digest of the canonical manifest.
    """

    repository: str
    revision: str
    license_ref: str
    dimensions: int
    max_tokens: int
    files: tuple[ModelFile, ...]
    digest: str

    @classmethod
    def load(cls, path: Path) -> "ModelManifest":
        """Read a manifest.

        Raises:
            ValueError: If the revision is no full commit or no file is named.
        """
        data = json.loads(path.read_text(encoding="utf-8"))
        revision = data["revision"]
        if len(revision) != 40 or set(revision) - set("0123456789abcdef"):
            raise ValueError(f"{path.name}: the revision is not a full commit")
        if not data["files"]:
            raise ValueError(f"{path.name}: the manifest names no file")
        return cls(
            repository=data["repository"],
            revision=revision,
            license_ref=data["license_ref"],
            dimensions=data["dimensions"],
            max_tokens=data["max_tokens"],
            files=tuple(ModelFile(**item) for item in data["files"]),
            digest=text_digest(json.dumps(data, sort_keys=True, separators=(",", ":"))),
        )

    def verify(self, folder: Path) -> None:
        """Compare all files with the manifest before any of them is opened by a library.

        Raises:
            ValueError: If a file is missing or differs.
        """
        for file in self.files:
            path = folder / file.path
            if not path.is_file():
                raise ValueError(f"{file.path} is missing")
            with path.open("rb") as stream:
                if path.stat().st_size != file.size or (
                    file_digest(stream, "sha256").hexdigest() != file.sha256
                ):
                    raise ValueError(f"{file.path} differs from the manifest")


class Vectors:
    """Normalised vectors by the digest of their text."""

    def __init__(self, model: str, dimensions: int, values: Mapping[str, Sequence[float]]) -> None:
        """Keep the vectors.

        Args:
            model: Digest of the manifest of the model.
            dimensions: Length of a vector.
            values: Vector for each digest of a text.

        Raises:
            ValueError: If a vector has another length or is not normalised.
        """
        for vector in values.values():
            if len(vector) != dimensions:
                raise ValueError("a vector has the wrong length")
            if not isclose(sumprod(vector, vector), 1, abs_tol=1e-4):
                raise ValueError("a vector is not normalised")
        self.model = model
        self.dimensions = dimensions
        self._values = dict(values)

    def __getitem__(self, text: str) -> Sequence[float]:
        """Return the vector of a text.

        Raises:
            ValueError: If there is none, for example because the text was changed.
        """
        try:
            return self._values[text_digest(text)]
        except KeyError:
            raise ValueError(f"no stored vector for the text {text[:40]!r}") from None

    @classmethod
    def of(cls, manifest: ModelManifest, values: Mapping[str, Sequence[float]]) -> "Vectors":
        """Keep new vectors by their text."""
        digests = {text_digest(text): vector for text, vector in values.items()}
        return cls(manifest.digest, manifest.dimensions, digests)

    @classmethod
    def load(cls, folder: Path, manifest: ModelManifest) -> "Vectors":
        """Read stored vectors.

        Raises:
            ValueError: If they belong to another model or the files do not fit together.
        """
        index = json.loads((folder / _INDEX).read_text(encoding="utf-8"))
        if index["schema"] != _SCHEMA or index["model"] != manifest.digest:
            raise ValueError("the vectors belong to another model or format")
        content = (folder / _VALUES).read_bytes()
        size, digests = manifest.dimensions, index["texts"]
        if len(content) != 4 * size * len(digests) or len(set(digests)) != len(digests):
            raise ValueError("the vectors do not match their index")
        rows = struct.iter_unpack(f"<{size}f", content)
        return cls(manifest.digest, size, dict(zip(digests, rows, strict=True)))

    def save(self, folder: Path) -> None:
        """Write the vectors as 32-bit numbers, sorted by the digest of the text."""
        folder.mkdir(parents=True, exist_ok=True)
        digests = sorted(self._values)
        index = {
            "schema": _SCHEMA,
            "notice": "Written by scripts/embed.py from fictional texts only.",
            "model": self.model,
            "dimensions": self.dimensions,
            "texts": digests,
        }
        text = json.dumps(index, indent=2) + "\n"
        (folder / _INDEX).write_text(text, encoding="utf-8", newline="\n")
        layout = f"<{self.dimensions}f"
        (folder / _VALUES).write_bytes(
            b"".join(struct.pack(layout, *self._values[digest]) for digest in digests)
        )


class Search(Protocol):
    """Search that ranks units for a question."""

    def search(self, question: str, limit: int) -> tuple[Hit, ...]:
        """Return at most `limit` hits, the best one first."""
        ...


class DenseSearch:
    """Exact search by cosine similarity. It has no threshold and always finds something."""

    def __init__(self, entries: Iterable[Unit], vectors: Vectors) -> None:
        """Look up the vectors of all units.

        Raises:
            ValueError: If there are no units, an address appears twice or a vector is missing.
        """
        self._vectors = vectors
        self._units: dict[str, Sequence[float]] = {}
        for unit in entries:
            if unit.address in self._units:
                raise ValueError(f"{unit.address} appears twice")
            self._units[unit.address] = vectors[passage(unit)]
        if not self._units:
            raise ValueError("there is nothing to search")

    def search(self, question: str, limit: int) -> tuple[Hit, ...]:
        """Return the most similar units. The address decides a tie."""
        vector = self._vectors[question]
        scores = {address: sumprod(vector, other) for address, other in self._units.items()}
        return _best(scores, limit)


class FusedSearch:
    """Reciprocal rank fusion of several searches with equal weight."""

    def __init__(self, *searches: Search) -> None:
        """Keep the searches."""
        self._searches = searches

    def search(self, question: str, limit: int) -> tuple[Hit, ...]:
        """Fuse the first ranks of all searches."""
        rankings = [
            [hit.address for hit in search.search(question, RRF_DEPTH)] for search in self._searches
        ]
        return fuse(rankings, limit)


def fuse(rankings: Iterable[Sequence[str]], limit: int, *, k: int = RRF_K) -> tuple[Hit, ...]:
    """Add 1 / (k + rank) over all rankings. A missing unit gets nothing from a ranking.

    Raises:
        ValueError: If a ranking names a unit twice.
    """
    scores: dict[str, float] = defaultdict(float)
    for ranking in rankings:
        if len(set(ranking)) != len(ranking):
            raise ValueError("a ranking names a unit twice")
        for rank, address in enumerate(ranking, start=1):
            scores[address] += 1 / (k + rank)
    return _best(scores, limit)


def passage(unit: Unit) -> str:
    """Return the text that the model reads for a unit, which has the words of BM25."""
    return f"{unit.heading}\n{unit.text}"


def text_digest(text: str) -> str:
    """Return the SHA-256 digest of a text in UTF-8."""
    return sha256(text.encode()).hexdigest()


def _best(scores: Mapping[str, float], limit: int) -> tuple[Hit, ...]:
    if limit < 1:
        raise ValueError("the limit is not positive")
    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    return tuple(Hit(address, score) for address, score in ranked[:limit])
