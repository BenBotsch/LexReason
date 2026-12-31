"""Unchanged copies of external sources and the decision which copy may be used.

The bytes are stored under their digest. A ledger lists every copy that was ever retrieved
and every activation. Nothing is removed or rewritten, so a former copy can be activated
again.
"""

import hashlib
import json
import os
import re
import tempfile
from collections.abc import Callable
from dataclasses import dataclass, replace
from enum import StrEnum
from pathlib import Path
from typing import Self

from bb_contracts import Digest, Reference, Timestamp, digest_of

from lexreason.case import _fields, _list, _match, read_json

SCHEMA = "source-ledger@1"

_ID = re.compile(r"(?=.{1,64}$)[a-z0-9]+(?:-[a-z0-9]+)*")
_LINE = re.compile(r"(?=.{1,500}$)\S(?:.*\S)?")
_URI = re.compile(r"https://[a-z0-9.-]+/[!-~]{0,500}")


def sha256(content: bytes) -> Digest:
    """Return the digest of unchanged bytes."""
    return Digest(hashlib.sha256(content).hexdigest())


class SchemaChange(ValueError):
    """The files do not have the form that the parser was written for."""


class SnapshotState(StrEnum):
    """State of a copy. Only a confirmed copy can become active."""

    QUARANTINED = "quarantined"
    PENDING = "pending"
    CONFIRMED = "confirmed"


@dataclass(frozen=True, slots=True)
class Source:
    """External source with its documented terms.

    Attributes:
        id: Name of the source. It is also the name of the ledger file.
        publisher: Publisher as named by the source.
        document_uri: Address of the document.
        schema_uri: Address of the schema that the document refers to.
        terms_uri: Page with the terms of access.
        license_ref: SPDX identifier or `LicenseRef-` name.
        allowed_uses: Uses that the terms were checked for. Every other use is forbidden.
        coverage: Which period of the law the source covers.
    """

    id: str
    publisher: str
    document_uri: str
    schema_uri: str
    terms_uri: str
    license_ref: str
    allowed_uses: tuple[str, ...]
    coverage: str

    def __post_init__(self) -> None:
        _match(_ID, self.id, "id")
        for uri in (self.document_uri, self.schema_uri, self.terms_uri):
            _match(_URI, uri, "uri")
        for text in (self.publisher, self.license_ref, self.coverage, *self.allowed_uses):
            _match(_LINE, text, "text")
        if not self.allowed_uses:
            raise ValueError("a source needs at least one permitted use")

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        names = [name for name in cls.__slots__ if name != "allowed_uses"]
        *values, uses = _fields(data, *names, "allowed_uses")
        return cls(
            **dict(zip(names, values, strict=True)),
            allowed_uses=tuple(_list(uses, "allowed_uses")),
        )

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        data = {name: getattr(self, name) for name in self.__slots__}
        return {**data, "allowed_uses": list(self.allowed_uses)}


@dataclass(frozen=True, slots=True)
class Snapshot:
    """Copy of a document and its schema, examined by one version of the parser.

    Attributes:
        document: Digest of the unchanged bytes of the document.
        schema: Digest of the unchanged bytes of the schema.
        parser: Version of the parser that examined the bytes.
        document_uri: Address that the document was retrieved from.
        schema_uri: Address that the schema was retrieved from.
        retrieved_at: Time of the first retrieval of these bytes.
        revision: Revision stated by the source, or `None` in quarantine.
        problem: Reason for the quarantine, or `None`.
    """

    document: Digest
    schema: Digest
    parser: Reference
    document_uri: str
    schema_uri: str
    retrieved_at: Timestamp
    revision: str | None
    problem: str | None

    def __post_init__(self) -> None:
        _match(_URI, self.document_uri, "document_uri")
        _match(_URI, self.schema_uri, "schema_uri")
        if (self.revision is None) != (self.problem is not None):
            raise ValueError("a snapshot has either a revision or a problem")
        _match(_LINE, self.problem if self.revision is None else self.revision, "text")

    @property
    def id(self) -> Digest:
        """Identity of the copy. The same bytes read by a new parser are a new snapshot."""
        return digest_of(
            {
                "document": str(self.document),
                "schema": str(self.schema),
                "parser": str(self.parser),
            }
        )

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form and verify its identity."""
        id_, document, schema, parser, document_uri, schema_uri, retrieved_at, revision, problem = (
            _fields(data, "id", *cls.__slots__)
        )
        snapshot = cls(
            document=Digest(document),
            schema=Digest(schema),
            parser=Reference.parse(parser),
            document_uri=document_uri,
            schema_uri=schema_uri,
            retrieved_at=Timestamp.from_json(retrieved_at),
            revision=revision,
            problem=problem,
        )
        if Digest(id_) != snapshot.id:
            raise ValueError("the id does not match the content of the snapshot")
        return snapshot

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {
            "id": str(self.id),
            "document": str(self.document),
            "schema": str(self.schema),
            "parser": str(self.parser),
            "document_uri": self.document_uri,
            "schema_uri": self.schema_uri,
            "retrieved_at": self.retrieved_at.to_json(),
            "revision": self.revision,
            "problem": self.problem,
        }


@dataclass(frozen=True, slots=True)
class Activation:
    """Decision of a person to use a snapshot from this time on."""

    snapshot: Digest
    at: Timestamp


@dataclass(frozen=True, slots=True)
class Ledger:
    """All snapshots of one source and all activations in their order.

    A snapshot is confirmed when it was activated at least once. The last activation names
    the active snapshot.
    """

    source: Source
    snapshots: tuple[Snapshot, ...] = ()
    activations: tuple[Activation, ...] = ()

    def __post_init__(self) -> None:
        known = {snapshot.id: snapshot for snapshot in self.snapshots}
        if len(known) != len(self.snapshots):
            raise ValueError("a snapshot appears twice")
        earlier = None
        for activation in self.activations:
            snapshot = known.get(activation.snapshot)
            if snapshot is None:
                raise ValueError(f"unknown snapshot {activation.snapshot}")
            if snapshot.problem is not None:
                raise ValueError(f"{snapshot.id} is in quarantine: {snapshot.problem}")
            if activation.at.moment < snapshot.retrieved_at.moment:
                raise ValueError("an activation lies before the retrieval")
            if earlier is not None and activation.at.moment < earlier.at.moment:
                raise ValueError("the activations are not in order")
            if earlier is not None and activation.snapshot == earlier.snapshot:
                raise ValueError(f"{snapshot.id} is already active")
            earlier = activation

    def get(self, id_: Digest) -> Snapshot:
        """Return the snapshot with this identity.

        Raises:
            ValueError: If the ledger does not contain it.
        """
        for snapshot in self.snapshots:
            if snapshot.id == id_:
                return snapshot
        raise ValueError(f"unknown snapshot {id_}")

    def state(self, id_: Digest) -> SnapshotState:
        """Return the state of a snapshot."""
        if self.get(id_).problem is not None:
            return SnapshotState.QUARANTINED
        if any(activation.snapshot == id_ for activation in self.activations):
            return SnapshotState.CONFIRMED
        return SnapshotState.PENDING

    @property
    def active(self) -> Snapshot | None:
        """The active snapshot, or `None` as long as nothing was confirmed."""
        return self.get(self.activations[-1].snapshot) if self.activations else None

    def active_at(self, time: Timestamp) -> Snapshot | None:
        """Return the snapshot that was active at this time, or `None` if there was none."""
        past = [item for item in self.activations if item.at.moment <= time.moment]
        return self.get(past[-1].snapshot) if past else None

    def add(self, snapshot: Snapshot) -> Self:
        """Add a snapshot without activating it. A known one keeps its first retrieval."""
        if any(known.id == snapshot.id for known in self.snapshots):
            return self
        return replace(self, snapshots=(*self.snapshots, snapshot))

    def confirm(self, id_: Digest, at: Timestamp) -> Self:
        """Activate a pending snapshot after a person has reviewed it.

        Raises:
            ValueError: If the snapshot is unknown, in quarantine or already confirmed.
        """
        if self.state(id_) is SnapshotState.CONFIRMED:
            raise ValueError(f"{id_} is already confirmed")
        return replace(self, activations=(*self.activations, Activation(id_, at)))

    def rollback(self, id_: Digest, at: Timestamp) -> Self:
        """Activate a snapshot that was confirmed before.

        Raises:
            ValueError: If the snapshot was never confirmed or is already active.
        """
        if self.state(id_) is not SnapshotState.CONFIRMED:
            raise ValueError(f"{id_} was never confirmed")
        return replace(self, activations=(*self.activations, Activation(id_, at)))

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form.

        Raises:
            ValueError: If a field is missing, unknown or malformed or if an activation
                names an unknown or quarantined snapshot.
        """
        schema, source, snapshots, activations = _fields(
            data, "schema", "source", "snapshots", "activations"
        )
        if schema != SCHEMA:
            raise ValueError(f"unsupported schema: {schema!r}")
        decisions = [_fields(item, "snapshot", "at") for item in _list(activations, "activations")]
        return cls(
            Source.from_json(source),
            tuple(Snapshot.from_json(item) for item in _list(snapshots, "snapshots")),
            tuple(Activation(Digest(id_), Timestamp.from_json(at)) for id_, at in decisions),
        )

    def to_json(self) -> dict[str, object]:
        """Return the JSON form."""
        return {
            "schema": SCHEMA,
            "source": self.source.to_json(),
            "snapshots": [snapshot.to_json() for snapshot in self.snapshots],
            "activations": [
                {"snapshot": str(item.snapshot), "at": item.at.to_json()}
                for item in self.activations
            ],
        }

    @classmethod
    def load(cls, path: Path, source: Source) -> Self:
        """Read the ledger of a source, or start an empty one if there is no file.

        Raises:
            ValueError: If the file is malformed or states other terms than the connector.
        """
        if not path.exists():
            return cls(source)
        ledger = cls.from_json(read_json(path.read_text(encoding="utf-8")))
        if ledger.source != source:
            raise ValueError(f"{path.name}: the source differs from its connector")
        return ledger

    def save(self, path: Path) -> None:
        """Write the ledger. An interrupted write leaves the former file in place."""
        text = json.dumps(self.to_json(), indent=2, ensure_ascii=False) + "\n"
        _write(path, text.encode())


@dataclass(frozen=True, slots=True)
class Store:
    """Folder that contains files under the digest of their content."""

    root: Path

    def put(self, content: bytes) -> Digest:
        """Store unchanged bytes and return their digest."""
        digest = sha256(content)
        path = self.root / str(digest)
        if not path.exists():
            _write(path, content)
        self.get(digest)
        return digest

    def get(self, digest: Digest) -> bytes:
        """Return the bytes.

        Raises:
            FileNotFoundError: If the bytes are not stored here.
            ValueError: If the file was changed.
        """
        content = (self.root / str(digest)).read_bytes()
        if sha256(content) != digest:
            raise ValueError(f"the stored file {digest} was changed")
        return content


@dataclass(frozen=True, slots=True)
class Connector[T]:
    """Access to one source.

    Attributes:
        source: Source with its terms.
        parser: Version of `parse`. Every change of the resulting addresses or texts needs
            a new version.
        parse: Reads the document and its schema. It raises `SchemaChange` if one of them
            has an unexpected form.
        revision: Returns the revision that a parsed document states.
    """

    source: Source
    parser: Reference
    parse: Callable[[bytes, bytes], T]
    revision: Callable[[T], str]

    def examine(
        self, store: Store, document: bytes, schema: bytes, retrieved_at: Timestamp
    ) -> Snapshot:
        """Store the bytes and describe them. An unexpected form leads to quarantine."""
        revision = problem = None
        try:
            revision = self.revision(self.parse(document, schema))
        except SchemaChange as error:
            problem = " ".join(str(error).split())[:500].strip() or "unknown"
        return Snapshot(
            document=store.put(document),
            schema=store.put(schema),
            parser=self.parser,
            document_uri=self.source.document_uri,
            schema_uri=self.source.schema_uri,
            retrieved_at=retrieved_at,
            revision=revision,
            problem=problem,
        )

    def read(self, store: Store, snapshot: Snapshot) -> T:
        """Parse the stored bytes of a snapshot, for example for its review.

        Raises:
            FileNotFoundError: If the bytes are not stored here.
            ValueError: If the bytes were changed, are in quarantine or were examined by
                another version of the parser.
        """
        if snapshot.problem is not None:
            raise ValueError(f"{snapshot.id} is in quarantine: {snapshot.problem}")
        if snapshot.parser != self.parser:
            raise ValueError(f"{snapshot.id} was examined by {snapshot.parser}, not {self.parser}")
        return self.parse(store.get(snapshot.document), store.get(snapshot.schema))

    def read_active(self, store: Store, ledger: Ledger) -> T:
        """Parse the active snapshot. This is the only way to a text for a statement.

        Raises:
            LookupError: If no snapshot was confirmed.
            FileNotFoundError: If the bytes are not stored here.
            ValueError: If the bytes were changed or belong to another parser version.
        """
        if ledger.active is None:
            raise LookupError(f"{ledger.source.id}: no snapshot was confirmed")
        return self.read(store, ledger.active)


def _write(path: Path, content: bytes) -> None:
    """Write through a temporary file, so that no reader sees an incomplete one."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    temporary = Path(name)
    try:
        with os.fdopen(handle, "wb") as file:
            file.write(content)
            file.flush()
            os.fsync(file.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
