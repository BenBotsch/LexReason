"""Tests of the links between passages. The law and all of its texts are fictional."""

import json
from dataclasses import replace
from pathlib import Path

import pytest
from gii_example import DTD, archive, example, norm, xml

from lexreason import ReviewState
from lexreason.gii import Document
from lexreason.links import (
    SCHEMA,
    Extraction,
    LinkKind,
    LinkProblem,
    binding_links,
    extract,
    load_links,
)
from lexreason.snapshots import sha256

SNAPSHOT = sha256(b"fictional snapshot")
GUEST = (
    "<P>(1) Ein Mondgast ist, wer einen Helm trägt. Er meldet sich an.</P>"
    "<P>(2) Satz 1 beschreibt den Helm. Zulässig sind <DL><DT>1.</DT><DD><LA>Blech,</LA></DD>"
    "<DT>2.</DT><DD><LA>Papier,</LA></DD><DT>3.</DT><DD><LA>Glas.</LA></DD></DL></P>"
    "<P>(3) Der Helm ist rund.</P>"
)


def law(text: str, *, notes: str = "", official: str = "") -> Document:
    """Return a law whose § 2 has the given content. The other sections are fixed."""
    content = xml(
        norm(1, "§ 1", GUEST),
        norm(2, "§ 2", text, notes=(notes, official)),
        norm(3, "§ 3", "<P>Der Krater ist offen.</P>"),
        norm(4, "§ 4", "<P>Die Schleuse ist zu.</P>"),
    )
    return example().parse(archive(content), DTD)


def pairs(found: Extraction, kind: LinkKind) -> list[tuple[str, str]]:
    """Return source and target without the prefix of the law."""
    return [
        (link.source.removeprefix("mgb/"), link.target.removeprefix("mgb/"))
        for link in found.links
        if link.kind is kind
    ]


def problems(found: Extraction) -> list[LinkProblem]:
    """Return the reasons of all unresolved references."""
    return [item.problem for item in found.unresolved]


def test_link_has_location() -> None:
    document = law(
        "<P>Abweichend von § 1 Absatz 1 Satz 2 meldet ein Mondgast (§ 1) nichts.</P>",
        notes="<P>(+++ § 2: Zur Anwendung vgl. § 3 +++)</P>",
    )
    found = extract(document, SNAPSHOT)
    quotes = {}
    for link in found.links:
        place = link.location
        assert place.snapshot == SNAPSHOT
        quotes[link.kind] = document.text(place.address)[place.start : place.end]
    assert quotes == {
        LinkKind.EXCEPTION: "Abweichend von § 1 Absatz 1 Satz 2",
        LinkKind.DEFINITION: "Mondgast (§ 1",
        LinkKind.FOOTNOTE: "§ 2",
    }
    assert pairs(found, LinkKind.EXCEPTION) == [("par-1/abs-1/satz-2", "par-2/satz-1")]
    assert pairs(found, LinkKind.DEFINITION) == [("par-2/satz-1", "par-1")]
    assert pairs(found, LinkKind.FOOTNOTE) == [("par-2", "par-2/fn-1")]


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        ("Abweichend von § 9 ist der Helm eckig.", LinkProblem.UNKNOWN_ADDRESS),
        ("Abweichend von den §§ 3 und 9 ist der Helm eckig.", LinkProblem.UNKNOWN_ADDRESS),
        ("Ein Helm im Sinne des § 1 des Marsgesetzes ist rot.", LinkProblem.OTHER_LAW),
        ("Ein Helm im Sinne des § 1 jenes Gesetzes ist rot.", LinkProblem.OTHER_LAW),
        ("Ein Helm im Sinne des § 1 MarsG ist rot.", LinkProblem.OTHER_LAW),
        (
            "Ein Helm im Sinne des § 1 in der bis gestern geltenden Fassung ist rot.",
            LinkProblem.OTHER_VERSION,
        ),
        ("Abweichend von § 1 Absatz 1 Halbsatz 2 ist er rot.", LinkProblem.UNREADABLE_REFERENCE),
        ("Abweichend von Satz 1 des § 3 ist er rot.", LinkProblem.UNREADABLE_REFERENCE),
        ("Abweichend von den §§ 4 bis 3 ist er rot.", LinkProblem.UNREADABLE_REFERENCE),
        ("Abweichend von den §§ 1 bis 3 Absatz 1 ist er rot.", LinkProblem.UNREADABLE_REFERENCE),
        ("Die §§ 1 bis 3 Absatz 1 gelten nicht bei Nacht.", LinkProblem.UNREADABLE_REFERENCE),
        ("Dies gilt nicht bei Nacht.", LinkProblem.IMPLICIT_REFERENCE),
    ],
)
def test_unknown_target_reported(text: str, problem: LinkProblem) -> None:
    document = law(f"<P>{text}</P>")
    found = extract(document, SNAPSHOT)
    assert found.links == ()
    (item,) = found.unresolved
    assert item.problem is problem
    assert item.location.address == "mgb/par-2/satz-1"
    assert document.text(item.location.address)[item.location.start : item.location.end] in text


def test_ambiguous_target_reported() -> None:
    content = (
        "<P>(1) Erlaubt sind <DL><DT>1.</DT><DD><LA>Blech.</LA></DD></DL></P>"
        "<P>(2) Ein Helm ist <DL><DT>1.</DT><DD><LA>rund.</LA></DD></DL>"
        "Eine Karte ist <DL><DT>1.</DT><DD><LA>eckig.</LA></DD></DL></P>"
        "<P>(3) Absatz 1 Nummer 1 gilt nicht. Absatz 2 Nummer 1 gilt nicht.</P>"
    )
    found = extract(law(content), SNAPSHOT)
    assert pairs(found, LinkKind.EXCEPTION) == [("par-2/abs-1/satz-1/nr-1", "par-2/abs-3/satz-1")]
    assert problems(found) == [LinkProblem.AMBIGUOUS_ADDRESS]


@pytest.mark.parametrize(
    ("reference", "sources"),
    [
        ("Die §§ 3, 4", ["par-3", "par-4"]),
        ("§ 1 Absatz 1 bis 3", ["par-1/abs-1", "par-1/abs-2", "par-1/abs-3"]),
        ("§ 1 Abs. 1 Satz 2 und Abs. 3", ["par-1/abs-1/satz-2", "par-1/abs-3"]),
        ("§ 1 Absatz 1 und 2 Satz 1", ["par-1/abs-1", "par-1/abs-2/satz-1"]),
        ("§ 1 Absatz 2 Nummer 1 oder 3", [f"par-1/abs-2/satz-2/nr-{n}" for n in (1, 3)]),
        ("Die Vorschrift des § 3 und des § 4", ["par-3", "par-4"]),
    ],
)
def test_reference_lists(reference: str, sources: list[str]) -> None:
    found = extract(law(f"<P>{reference} gelten nicht bei Nacht.</P>"), SNAPSHOT)
    assert pairs(found, LinkKind.EXCEPTION) == [(source, "par-2/satz-1") for source in sources]
    assert found.unresolved == ()


def test_reference_inside_the_same_section() -> None:
    content = (
        "<P>(1) Der Helm ist rot. Satz 1 ist nicht anzuwenden.</P><P>(2) Absatz 1 gilt nicht.</P>"
    )
    assert pairs(extract(law(content), SNAPSHOT), LinkKind.EXCEPTION) == [
        ("par-2/abs-1/satz-1", "par-2/abs-1/satz-2"),
        ("par-2/abs-1", "par-2/abs-2/satz-1"),
    ]


@pytest.mark.parametrize(
    "text",
    [
        "Die Vorschriften über den Mondgast (§§ 1 bis 4) bleiben unberührt.",
        "Satz 1 gilt nicht nur bei Nacht.",
        "Nach § 1 ist der Helm rund.",
        "Der Mondgast trägt einen Helm.",
    ],
)
def test_other_mentions_are_no_links(text: str) -> None:
    assert extract(law(f"<P>{text}</P>"), SNAPSHOT) == Extraction((), ())


def test_footnotes() -> None:
    plain = law("<P>(1) Der Helm ist rot.</P>")
    document = law(
        "<P>(1) Der Helm ist rot.</P>",
        notes=(
            "<P>(+++ § 2 Abs. 1: Zur Anwendung vgl. § 3 +++)<BR/>(+++ § 9: Erfunden +++)</P>"
            "<P>§ 2 Kursivdruck: Schreibfehler</P>"
            "<P>(+++ § 2 MGB: Erfunden +++)</P>"
        ),
        official="Amtlicher Hinweis: Erfunden.",
    )
    found = extract(document, SNAPSHOT)
    assert pairs(found, LinkKind.FOOTNOTE) == [
        ("par-2/abs-1", "par-2/fn-1"),
        ("par-2", "par-2/fn-3"),
        ("par-2", "par-2/fn-5"),
    ]
    assert problems(found) == [LinkProblem.UNKNOWN_ADDRESS, LinkProblem.UNREADABLE_REFERENCE]
    assert document.text("mgb/par-2/fn-1") == "§ 2 Abs. 1: Zur Anwendung vgl. § 3"
    # A footnote is not part of the law and changes neither its text nor its addresses.
    assert [replace(item, footnotes=()) for item in document.provisions] == list(plain.provisions)


def test_unreviewed_link_not_binding(tmp_path: Path) -> None:
    document = law("<P>Abweichend von § 1 Absatz 1 ist der Helm eckig.</P>")
    (draft,) = extract(document, SNAPSHOT).links
    assert draft.review is ReviewState.DRAFT
    assert binding_links([draft], "mgb/par-1/abs-1", document, SNAPSHOT) == ()

    reviewed = replace(draft, review=ReviewState.REVIEWED)
    path = tmp_path / "links.json"
    path.write_text(json.dumps({"schema": SCHEMA, "links": [reviewed.to_json()]}), encoding="utf-8")
    links = load_links(path)
    assert links == (reviewed,)
    assert binding_links(links, "mgb/par-1/abs-1", document, SNAPSHOT) == links
    # The exception to a paragraph concerns its sentences, but not another paragraph.
    assert binding_links(links, "mgb/par-1/abs-1/satz-2", document, SNAPSHOT) == links
    assert binding_links(links, "mgb/par-1/abs-2", document, SNAPSHOT) == ()
    # The review does not cover the text of another snapshot.
    assert binding_links(links, "mgb/par-1/abs-1", document, sha256(b"later")) == ()


def test_reviewed_link_must_fit_the_snapshot() -> None:
    document = law("<P>Abweichend von § 1 Absatz 1 ist der Helm eckig.</P>")
    (draft,) = extract(document, SNAPSHOT).links
    link = replace(draft, review=ReviewState.REVIEWED)
    unknown = replace(link, target="mgb/par-9")
    outside = replace(link, location=replace(link.location, end=999))
    with pytest.raises(ValueError, match="unknown address mgb/par-9"):
        binding_links([unknown], "mgb/par-1", document, SNAPSHOT)
    with pytest.raises(ValueError, match="outside of the text"):
        binding_links([outside], "mgb/par-1", document, SNAPSHOT)


def test_malformed_links_are_rejected(tmp_path: Path) -> None:
    document = law("<P>Abweichend von § 1 Absatz 1 ist der Helm eckig.</P>")
    (link,) = extract(document, SNAPSHOT).links
    path = tmp_path / "links.json"
    reviewed = replace(link, review=ReviewState.REVIEWED)
    for schema, records, message in (
        ("passage-links@0", [], "unsupported schema"),
        (SCHEMA, [link.to_json(), reviewed.to_json()], "appears twice"),
    ):
        path.write_text(json.dumps({"schema": schema, "links": records}), encoding="utf-8")
        with pytest.raises(ValueError, match=message):
            load_links(path)
    with pytest.raises(ValueError, match="linked to itself"):
        replace(link, target=link.source)
    for start, end in ((3, 3), (-1, 2), (True, 2)):
        with pytest.raises(ValueError, match="location"):
            replace(link.location, start=start, end=end)
