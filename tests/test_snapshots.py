"""Tests of the ledger, the store and the command line."""

import importlib.util
import io
import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import ModuleType

import pytest
from bb_contracts import Reference, Timestamp
from gii_example import DTD, archive, example, norm, xml

from lexreason.gii import CONNECTORS
from lexreason.snapshots import Ledger, Snapshot, SnapshotState, Store, sha256

ROOT = Path(__file__).resolve().parent.parent
FIRST = archive(xml(norm(1, "§ 1", "<P>Alt.</P>")))
SECOND = archive(xml(norm(1, "§ 1", "<P>Neu.</P>"), revision="20310101000000"))
MGB = example()


def at(days: int) -> Timestamp:
    return Timestamp(datetime(2030, 1, 1, tzinfo=UTC) + timedelta(days=days))


@pytest.fixture
def store(tmp_path: Path) -> Store:
    return Store(tmp_path / "bytes")


def two(store: Store) -> tuple[Snapshot, Snapshot, Ledger]:
    first = MGB.examine(store, FIRST, DTD, at(1))
    second = MGB.examine(store, SECOND, DTD, at(3))
    return first, second, Ledger(MGB.source).add(first).add(second)


def test_unconfirmed_not_active(store: Store) -> None:
    first, second, ledger = two(store)
    assert ledger.active is None
    assert ledger.state(first.id) is SnapshotState.PENDING
    with pytest.raises(LookupError, match="no snapshot was confirmed"):
        MGB.read_active(store, ledger)
    ledger = ledger.confirm(first.id, at(4))
    assert ledger.active == first
    assert ledger.state(second.id) is SnapshotState.PENDING
    assert MGB.read_active(store, ledger).text("mgb/par-1") == "Alt."


def test_schema_change_quarantined(store: Store) -> None:
    first = MGB.examine(store, FIRST, DTD, at(1))
    ledger = Ledger(MGB.source).add(first).confirm(first.id, at(2))
    changed_file = archive(xml().replace("<P/>", "<Q/>"))
    for document, schema in ((changed_file, DTD), (SECOND, DTD + b"\n"), (b"<html/>", DTD)):
        snapshot = MGB.examine(store, document, schema, at(3))
        ledger = ledger.add(snapshot)
        assert ledger.state(snapshot.id) is SnapshotState.QUARANTINED
        assert store.get(snapshot.document) == document
        assert store.get(snapshot.schema) == schema
        with pytest.raises(ValueError, match="quarantine"):
            ledger.confirm(snapshot.id, at(4))
        with pytest.raises(ValueError, match="never confirmed"):
            ledger.rollback(snapshot.id, at(4))
        with pytest.raises(ValueError, match="quarantine"):
            MGB.read(store, snapshot)
    assert len(ledger.snapshots) == 4
    assert ledger.active == first


def test_rollback_snapshot(store: Store) -> None:
    first, second, ledger = two(store)
    ledger = ledger.confirm(first.id, at(4)).confirm(second.id, at(5))
    assert MGB.read_active(store, ledger).text("mgb/par-1") == "Neu."
    ledger = ledger.rollback(first.id, at(6))
    assert MGB.read_active(store, ledger).text("mgb/par-1") == "Alt."
    assert store.get(first.document) == FIRST
    assert [item.snapshot for item in ledger.activations] == [first.id, second.id, first.id]
    assert ledger.state(second.id) is SnapshotState.CONFIRMED


def test_invalid_decisions(store: Store) -> None:
    first, second, ledger = two(store)
    with pytest.raises(ValueError, match="never confirmed"):
        ledger.rollback(first.id, at(4))
    with pytest.raises(ValueError, match="before the retrieval"):
        ledger.confirm(first.id, at(0))
    confirmed = ledger.confirm(first.id, at(4))
    with pytest.raises(ValueError, match="already confirmed"):
        confirmed.confirm(first.id, at(5))
    with pytest.raises(ValueError, match="already active"):
        confirmed.rollback(first.id, at(5))
    with pytest.raises(ValueError, match="not in order"):
        confirmed.confirm(second.id, at(3))
    with pytest.raises(ValueError, match="unknown snapshot"):
        Ledger(MGB.source).confirm(first.id, at(4))


def test_the_same_bytes_keep_their_first_retrieval(store: Store) -> None:
    first, _, ledger = two(store)
    assert ledger.add(MGB.examine(store, FIRST, DTD, at(9))) == ledger
    assert ledger.get(first.id).retrieved_at == at(1)


def test_a_new_parser_needs_a_new_confirmation(store: Store) -> None:
    first, _, ledger = two(store)
    ledger = ledger.confirm(first.id, at(4))
    newer = replace(MGB, parser=Reference.parse("gii-norm@2"))
    with pytest.raises(ValueError, match="examined by"):
        newer.read_active(store, ledger)
    again = newer.examine(store, FIRST, DTD, first.retrieved_at)
    assert ledger.add(again).state(again.id) is SnapshotState.PENDING


def test_changed_bytes_are_noticed(store: Store) -> None:
    first, _, ledger = two(store)
    ledger = ledger.confirm(first.id, at(4))
    path = store.root / str(first.document)
    path.write_bytes(SECOND)
    with pytest.raises(ValueError, match="was changed"):
        MGB.read_active(store, ledger)
    with pytest.raises(ValueError, match="was changed"):
        store.put(FIRST)
    path.unlink()
    with pytest.raises(FileNotFoundError):
        MGB.read_active(store, ledger)


def test_ledger_round_trip(store: Store, tmp_path: Path) -> None:
    first, _, ledger = two(store)
    ledger = ledger.add(MGB.examine(store, b"broken", DTD, at(3))).confirm(first.id, at(4))
    path = tmp_path / "ledger" / "mgb.json"
    ledger.save(path)
    assert Ledger.load(path, MGB.source) == ledger
    assert [item.name for item in path.parent.iterdir()] == ["mgb.json"]
    with pytest.raises(ValueError, match="differs from its connector"):
        Ledger.load(path, replace(MGB.source, coverage="everything"))
    assert Ledger.load(tmp_path / "missing.json", MGB.source).snapshots == ()


def test_manipulated_ledgers_are_rejected(store: Store) -> None:
    first, second, ledger = two(store)
    text = json.dumps(ledger.confirm(first.id, at(4)).to_json())
    for old, new, reason in (
        (str(first.document), str(second.document), "does not match"),
        ("source-ledger@1", "source-ledger@2", "unsupported schema"),
        ('"problem": null', '"problem": "broken"', "either a revision or a problem"),
        (f'"snapshot": "{first.id}"', f'"snapshot": "{"0" * 64}"', "unknown snapshot"),
        ('"publisher"', '"owner"', "missing or unknown fields"),
    ):
        assert old in text
        with pytest.raises(ValueError, match=reason):
            Ledger.from_json(json.loads(text.replace(old, new)))


def test_committed_ledgers_are_valid() -> None:
    for name, connector in CONNECTORS.items():
        path = ROOT / f"data/manifests/sources/{name}.json"
        assert path.is_file()
        ledger = Ledger.load(path, connector.source)
        assert ledger.snapshots
        assert all(snapshot.parser == connector.parser for snapshot in ledger.snapshots[-1:])


def load_script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("sources", ROOT / "scripts/sources.py")
    assert spec is not None
    assert spec.loader is not None
    sources = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sources)
    return sources


@pytest.mark.parametrize(
    ("url", "size", "reason"),
    [
        ("https://example.org/a", 10, None),
        ("https://example.com/a", 10, "another host"),
        ("http://example.org/a", 10, "another host"),
        ("https://example.org/a", 11, "too large"),
    ],
)
def test_download_limits(
    monkeypatch: pytest.MonkeyPatch, url: str, size: int, reason: str | None
) -> None:
    sources = load_script()
    response = io.BytesIO(b"x" * size)
    response.url = url  # type: ignore[attr-defined]
    monkeypatch.setattr(sources, "MAX_BYTES", 10)
    monkeypatch.setattr(sources.urllib.request, "urlopen", lambda uri, timeout: response)
    if reason is None:
        assert sources.download("https://example.org/a") == b"x" * size
    else:
        with pytest.raises(ValueError, match=reason):
            sources.download("https://example.org/a")


def test_command_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    sources = load_script()
    monkeypatch.setattr(sources, "CONNECTORS", {"gii-mgb": MGB})
    answers = {MGB.source.schema_uri: DTD}
    monkeypatch.setattr(sources, "download", lambda uri: answers[uri])

    def run(*args: str) -> tuple[int, str]:
        command, *rest = args
        monkeypatch.setattr(
            "sys.argv", ["sources.py", "--root", str(tmp_path), command, "gii-mgb", *rest]
        )
        code = sources.main()
        printed = capsys.readouterr()
        return code, printed.out + printed.err

    path = tmp_path / "data/manifests/sources/gii-mgb.json"

    def ids() -> list[str]:
        return [str(item.id) for item in Ledger.load(path, MGB.source).snapshots]

    assert run("status")[0] == 0
    assert not path.exists()
    for document in (FIRST, SECOND):
        answers[MGB.source.document_uri] = document
        code, output = run("fetch")
        assert code == 0
        assert "active" not in output
    first, second = ids()
    assert "Neu." in run("show", second, "mgb/par-1")[1]
    assert run("show", second, "mgb/par-2") == (1, "error: unknown address mgb/par-2\n")
    assert run("links", second, "mgb/par-1") == (0, "")
    assert run("links", second, "mgb/par-2") == (1, "error: unknown address mgb/par-2\n")
    assert run("rollback", first)[0] == 1
    assert run("confirm", first)[0] == 0
    assert run("confirm", second)[0] == 0
    assert f"{first} active" in run("rollback", first)[1]
    answers[MGB.source.document_uri] = b"<html/>"
    code, output = run("fetch")
    assert code == 2
    assert "quarantined" in output
    assert f"{first} active" in output
    assert run("confirm", ids()[2])[0] == 1
    assert run("recheck", ids()[2])[0] == 2
    assert len(ids()) == 3


def test_links_are_printed_for_an_address(capsys: pytest.CaptureFixture[str]) -> None:
    content = "<P>(1) Der Helm ist rot.</P><P>(2) Absatz 1 gilt nicht. Dies gilt nicht.</P>"
    document = MGB.parse(archive(xml(norm(1, "§ 1", content))), DTD)
    sources = load_script()
    exception = "draft exception mgb/par-1/abs-1 -> mgb/par-1/abs-2/satz-1: Absatz 1 gilt nicht\n"
    problem = (
        "unresolved exception in mgb/par-1/abs-2/satz-2, implicit_reference: Dies gilt nicht\n"
    )
    for address, expected in (
        ("mgb/par-1", exception + problem),
        ("mgb/par-1/abs-1", exception),
        ("mgb/par-1/abs-2/satz-2", problem),
    ):
        sources.show_links(document, sha256(b"fictional"), address)
        assert capsys.readouterr().out == expected
