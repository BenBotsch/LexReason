"""Tests of the connector for Gesetze im Internet with a fictional law."""

import time

import pytest
from gii_example import DTD, LIST, archive, example, norm, xml

from lexreason.gii import CONNECTORS, Document, split_sentences
from lexreason.snapshots import SchemaChange


def parse(*norms: str) -> Document:
    return example().parse(archive(xml(*norms)), DTD)


def test_stable_addresses() -> None:
    document = parse()
    passages = {item.address: item.text for item in document.provisions[0].passages}
    card = "eine Karte hat a) aus Papier, b) aus Blech."
    first = f"Ein Mondgast ist, wer 1. einen Helm trägt oder 2. {card}"
    second = "Nach Absatz 2 Nr. 3 gilt der 1. Januar 2030."
    assert passages == {
        "mgb/par-1/abs-1": f"{first} {second} Das Nähere regelt § 7.",
        "mgb/par-1/abs-1/satz-1": first,
        "mgb/par-1/abs-1/satz-1/nr-1": "einen Helm trägt oder",
        "mgb/par-1/abs-1/satz-1/nr-2": card,
        "mgb/par-1/abs-1/satz-1/nr-2/buchst-a": "aus Papier,",
        "mgb/par-1/abs-1/satz-1/nr-2/buchst-b": "aus Blech.",
        "mgb/par-1/abs-1/satz-2": second,
        "mgb/par-1/abs-1/satz-3": "Das Nähere regelt § 7.",
        "mgb/par-1/abs-2": "(weggefallen)",
    }
    assert document.text("mgb/par-1/abs-1/satz-3") == "Das Nähere regelt § 7."
    assert document.text("mgb/par-1").endswith("(2) (weggefallen)")
    assert document.notes == ("Stand: erfundene Fassung",)
    with pytest.raises(KeyError):
        document.text("mgb/par-1/abs-3")


def test_an_added_provision_leaves_other_addresses_unchanged() -> None:
    before = parse(norm(1, "§ 1", LIST), norm(2, "§ 2", "<P>Der Mond ist rund.</P>"))
    after = parse(
        norm(1, "§ 1", LIST),
        norm(3, "§ 1a", "<P>Neu.</P>"),
        norm(2, "§ 2", "<P>Der Mond ist rund.</P>"),
    )
    assert set(before.provisions) < set(after.provisions)
    assert after.text("mgb/par-2/satz-1") == "Der Mond ist rund."


def test_kinds_of_provisions() -> None:
    document = parse(
        norm(1, "", "<P/>", "Erster Teil"),
        norm(2, "Inhaltsübersicht", "<P>Übersicht</P>"),
        norm(3, "(XXXX) §§ 3 bis 6", "<P/>"),
        norm(4, "", "<P>Der Mond ist rund.</P>", "Art 5"),
        norm(5, "§ 58", "<P>(1) Er scheint.</P><P>(3) bis (5) (weggefallen)</P>", "Art 5"),
        norm(6, "Anlage 1", "<P>Muster</P><P>(1)Feld<BR/>Wert</P>", "-"),
        norm(7, "§ 9", "<P>(weggefallen)</P>"),
    )
    assert [(item.address, len(item.passages)) for item in document.provisions] == [
        ("mgb/art-5", 1),
        ("mgb/art-5/par-58", 2),
        ("mgb/anlage-1", 0),
        ("mgb/par-9", 0),
    ]
    assert document.text("mgb/anlage-1") == "Muster\n(1)Feld Wert"


def test_editorial_notes_are_no_text_of_the_law() -> None:
    document = parse(norm(1, "§ 1", "<P>Der Mond<noindex>(Hinweis)</noindex> ist rund.</P>"))
    assert document.text("mgb/par-1/satz-1") == "Der Mond ist rund."
    assert document.text("mgb/par-1") == "Der Mond ist rund."


@pytest.mark.parametrize(
    ("text", "count"),
    [
        ("Das gilt nach § 3 Abs. 1 Satz 2. Der Rest gilt nicht.", 2),
        ("Das gilt nach den §§ 1, 2 und 3. Der Rest gilt nicht.", 2),
        ("Das gilt ab dem 1. Januar. Der Rest gilt nicht.", 2),
        ("Wer das 18. Lebensjahr vollendet hat, ist Mondgast.", 1),
        ("Das Gesetz vom 3. Mai 2029 (BGBl. I S. 1) gilt.", 1),
        ("Er sagt: „Es ist Nacht.“ Der Mond scheint.", 2),
        ("Das gilt nach § 2050 bs. 4 weiter.", 1),
    ],
)
def test_sentences(text: str, count: int) -> None:
    sentences = split_sentences(text, [])
    assert len(sentences) == count
    assert " ".join(sentences) == text


def test_a_list_ends_its_sentence_only_with_a_full_stop() -> None:
    assert len(split_sentences("Wer \ufffc ist Gast.", ["1. winkt,"])) == 1
    assert len(split_sentences("Gast ist, wer \ufffc Er zahlt.", ["1. winkt."])) == 2


def test_long_enumerations_take_linear_time() -> None:
    end = "4. Der Rest gilt nicht."
    assert len(split_sentences("Es gelten die §§ " + "1, 2 und 3 " * 50 + end, [])) == 2
    start = time.perf_counter()
    split_sentences("Es gelten die §§ " + "1, 2 und 3 " * 20_000 + end, [])
    assert time.perf_counter() - start < 5


GOOD = xml()


@pytest.mark.parametrize(
    ("content", "reason"),
    [
        (GOOD.replace("<P/>", "<Q/>"), "unexpected element Q in Content"),
        (GOOD.replace("<P/>", "<LA/>"), "unexpected element LA in Content"),
        (GOOD.replace("<P/>", "<P><noindex><Q/></noindex></P>"), "unknown element Q"),
        (GOOD.replace("<P/>", "Text"), "unexpected text in Content"),
        (GOOD.replace("<titel>", "<comment/><titel>"), "unexpected element comment in metadaten"),
        (GOOD.replace("1.01/gii", "1.02/gii"), "document type"),
        (GOOD.replace('norm.dtd">', 'norm.dtd" [<!ENTITY x "y">]>'), "document type"),
        (GOOD.replace("</dokumente>", ""), "malformed XML"),
        (GOOD.replace('builddate="2', 'builddate="x'), "builddate"),
        (GOOD.replace('doknr="BJNR999999999">', 'doknr="BJNR999999998">'), "another document"),
        (GOOD.replace("BJNR999999999BJNE", "X"), "doknr"),
        (GOOD.replace("§ 1<", "Paragraph 1<"), "unknown label"),
        (GOOD.replace("(2) (weggefallen)", "(1) Doppelt."), "not unique"),
        (GOOD.replace("(2) (weggefallen)", "Ohne Nummer."), "without a number"),
        (GOOD.replace("<jurabk>MGB</jurabk><enbez>", "<enbez>"), "jurabk"),
        (xml(norm(1, "", "<P/>", "Erster Teil")), "no provision"),
    ],
)
def test_unexpected_forms_are_rejected(content: str, reason: str) -> None:
    assert content != GOOD
    with pytest.raises(SchemaChange, match=reason):
        example().parse(archive(content), DTD)


@pytest.mark.parametrize(
    "document", [b"<html>Wartung</html>", archive(GOOD)[:-40], archive(GOOD, "c.XML")]
)
def test_unexpected_archives_are_rejected(document: bytes) -> None:
    with pytest.raises(SchemaChange, match=r"archive|XML files"):
        example().parse(document, DTD)


def test_size_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("lexreason.gii.MAX_BYTES", 100)
    with pytest.raises(SchemaChange, match="too large"):
        parse()


def test_changed_schema_file_is_rejected() -> None:
    with pytest.raises(SchemaChange, match="schema of the source"):
        example().parse(archive(GOOD), DTD + b"\n")


def test_connectors_name_their_terms() -> None:
    assert sorted(CONNECTORS) == ["gii-bgb", "gii-bgbeg"]
    for item in CONNECTORS.values():
        assert item.source.allowed_uses == ("local-processing",)
        assert "no historical versions" in item.source.coverage
