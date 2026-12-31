"""Fictional law in the form of Gesetze im Internet. No text is taken from a real law."""

import io
import zipfile

from lexreason.gii import DTD_URI, Document, connector
from lexreason.snapshots import Connector, sha256

DTD = b"""<?xml version="1.0" encoding="UTF-8"?>
<!-- Reduced schema for the tests. <!ELEMENT comment EMPTY> -->
<!ELEMENT dokumente (norm*)>
<!ELEMENT norm (metadaten, textdaten?)>
<!ELEMENT metadaten (jurabk+, gliederungseinheit?, enbez?, titel?, standangabe*)>
<!ELEMENT textdaten (text?, fussnoten?)>
<!ENTITY % inline "#PCDATA | BR | noindex">
<!ENTITY % block "%inline; | DL">
<!ELEMENT jurabk (#PCDATA)>
<!ELEMENT gliederungseinheit (gliederungsbez)>
<!ELEMENT gliederungsbez (#PCDATA)>
<!ELEMENT enbez (#PCDATA)>
<!ELEMENT titel (%inline;)*>
<!ELEMENT standangabe (standtyp, standkommentar)>
<!ELEMENT standtyp (#PCDATA)>
<!ELEMENT standkommentar (#PCDATA)>
<!ELEMENT text (Content?, Footnotes?)>
<!ELEMENT fussnoten (Content?)>
<!ELEMENT Footnotes (Footnote+)>
<!ELEMENT Footnote (#PCDATA)>
<!ELEMENT Content (P*)>
<!ELEMENT P (%block;)*>
<!ELEMENT BR EMPTY>
<!ELEMENT noindex ANY>
<!ELEMENT DL (DT, DD)+>
<!ELEMENT DT (%block;)*>
<!ELEMENT DD (LA)+>
<!ELEMENT LA (%block;)*>
"""

PROLOG = f'<?xml version="1.0" encoding="UTF-8" ?><!DOCTYPE dokumente SYSTEM "{DTD_URI}">\n'
HEADER = (
    "<norm><metadaten><jurabk>MGB</jurabk><standangabe><standtyp>Stand</standtyp>"
    "<standkommentar>erfundene Fassung</standkommentar></standangabe></metadaten></norm>"
)
LIST = (
    "<P>(1) Ein Mondgast ist, wer <DL><DT>1.</DT><DD><LA>einen Helm trägt oder</LA></DD>"
    "<DT>2.</DT><DD><LA>eine Karte hat <DL><DT>a)</DT><DD><LA>aus Papier,</LA></DD>"
    "<DT>b)</DT><DD><LA>aus Blech.</LA></DD></DL></LA></DD></DL>"
    "Nach Absatz 2 Nr. 3 gilt der 1. Januar 2030. Das Nähere regelt § 7.</P>"
    "<P>(2) (weggefallen)</P><P/>"
)


def norm(
    number: int,
    label: str,
    content: str,
    division: str = "",
    notes: tuple[str, str] = ("", ""),
) -> str:
    """Return one provision with optional notes of the editor and an official note."""
    editor, official = notes
    unit = (
        f"<gliederungseinheit><gliederungsbez>{division}</gliederungsbez></gliederungseinheit>"
        if division
        else ""
    )
    enbez = f"<enbez>{label}</enbez>" if label else ""
    footnotes = f"<Footnotes><Footnote>{official}</Footnote></Footnotes>" if official else ""
    editorial = f"<fussnoten><Content>{editor}</Content></fussnoten>" if editor else "<fussnoten/>"
    return (
        f'<norm doknr="BJNR999999999BJNE{number:09d}"><metadaten><jurabk>MGB</jurabk>{unit}{enbez}'
        f"<titel>Mondgäste</titel></metadaten><textdaten><text><Content>{content}</Content>"
        f"{footnotes}</text>{editorial}</textdaten></norm>"
    )


def xml(*norms: str, revision: str = "20300101000000") -> str:
    """Return the file of the law, by default with one section."""
    body = "".join(norms or (norm(1, "§ 1", LIST),))
    start = f'<dokumente builddate="{revision}" doknr="BJNR999999999">'
    return f"{PROLOG}{start}{HEADER}{body}</dokumente>"


def archive(content: str, *more: str) -> bytes:
    """Return an archive with the file, a picture and optional further files."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as file:
        for name, text in (("a.xml", content), ("b.gif", "picture"), *((n, "") for n in more)):
            file.writestr(zipfile.ZipInfo(name), text)
    return buffer.getvalue()


def example() -> Connector[Document]:
    """Return the connector of the fictional law."""
    return connector("mgb", "BJNR999999999", sha256(DTD))
