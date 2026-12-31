"""Retrieve, review and activate copies of external sources.

`fetch` never activates anything. A person reads the copy with `show` and activates it
with `confirm`. The bytes stay in the local folder `.sources`, the ledgers are committed.
"""

import argparse
import io
import sys
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

from bb_contracts import Digest, Timestamp

from lexreason.gii import CONNECTORS, MAX_BYTES, Document
from lexreason.links import extract
from lexreason.snapshots import Ledger, Store

ROOT = Path(__file__).resolve().parent.parent


def download(uri: str) -> bytes:
    """Return the unchanged body of one address.

    Raises:
        OSError: If the address cannot be read.
        ValueError: If the answer is too large or comes from another host.
    """
    with urllib.request.urlopen(uri, timeout=60) as response:
        target = urlsplit(response.url)
        if (target.scheme, target.netloc) != ("https", urlsplit(uri).netloc):
            raise ValueError(f"{uri} was redirected to another host")
        content: bytes = response.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError(f"{uri} is too large")
    return content


def show(ledger: Ledger) -> None:
    """Print all snapshots of a source."""
    active = ledger.active
    print(f"{ledger.source.id}: {ledger.source.coverage}")
    for snapshot in ledger.snapshots:
        mark = "active" if snapshot == active else ledger.state(snapshot.id).value
        detail = snapshot.problem or f"revision {snapshot.revision}"
        print(f"  {snapshot.id} {mark}, {snapshot.retrieved_at.to_json()}, {detail}")


def show_links(document: Document, snapshot: Digest, address: str) -> None:
    """Print the draft links and the unresolved references that concern an address."""

    def concerns(*names: str) -> bool:
        return any(name == address or name.startswith(address + "/") for name in names)

    found = extract(document, snapshot)
    for link in found.links:
        if concerns(link.source, link.target):
            place = link.location
            quote = document.text(place.address)[place.start : place.end]
            print(f"{link.review} {link.kind} {link.source} -> {link.target}: {quote}")
    for item in found.unresolved:
        place = item.location
        if concerns(place.address):
            quote = document.text(place.address)[place.start : place.end]
            print(f"unresolved {item.kind} in {place.address}, {item.problem}: {quote}")


def main() -> int:
    """Run the command line."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="folder of the repository")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (
        ("status", "list the snapshots"),
        ("fetch", "retrieve the current files without activating them"),
        ("recheck", "examine the stored bytes of a snapshot with the current parser"),
        ("show", "print the stated revision and the text below an address"),
        ("links", "print the draft links of an address without recording them"),
        ("confirm", "activate a reviewed snapshot"),
        ("rollback", "activate a snapshot that was confirmed before"),
    ):
        command = commands.add_parser(name, help=text)
        command.add_argument("source", choices=sorted(CONNECTORS))
        if name in ("recheck", "show", "links", "confirm", "rollback"):
            command.add_argument("snapshot", type=Digest)
        if name in ("show", "links"):
            command.add_argument("address")
    try:
        return run(parser.parse_args())
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


def run(args: argparse.Namespace) -> int:
    """Run one command. Quarantine is reported with the exit code 2."""
    connector = CONNECTORS[args.source]
    path = args.root / "data" / "manifests" / "sources" / f"{args.source}.json"
    store = Store(args.root / ".sources")
    ledger = Ledger.load(path, connector.source)
    now = Timestamp(datetime.now(UTC))
    snapshot = None
    if args.command in ("show", "links"):
        document = connector.read(store, ledger.get(args.snapshot))
        try:
            text = document.text(args.address)
        except KeyError:
            raise ValueError(f"unknown address {args.address}") from None
        if args.command == "links":
            show_links(document, args.snapshot, args.address)
        else:
            print("\n".join((*document.notes, "", text)))
        return 0
    if args.command == "fetch":
        source = connector.source
        files = download(source.document_uri), download(source.schema_uri)
        snapshot = connector.examine(store, *files, now)
    elif args.command == "recheck":
        former = ledger.get(args.snapshot)
        files = store.get(former.document), store.get(former.schema)
        snapshot = connector.examine(store, *files, former.retrieved_at)
    elif args.command == "confirm":
        connector.read(store, ledger.get(args.snapshot))
        ledger = ledger.confirm(args.snapshot, now)
    elif args.command == "rollback":
        connector.read(store, ledger.get(args.snapshot))
        ledger = ledger.rollback(args.snapshot, now)
    if snapshot is not None:
        ledger = ledger.add(snapshot)
    if args.command != "status":
        ledger.save(path)
    show(ledger)
    return 2 if snapshot is not None and snapshot.problem is not None else 0


if __name__ == "__main__":
    sys.exit(main())
