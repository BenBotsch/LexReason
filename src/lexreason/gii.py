"""Connector for the XML files of Gesetze im Internet.

The parser accepts exactly the form that was examined on 2026-12-31 and rejects everything
else. The site offers the current consolidated version only. Its revision states when a
file was built and does not say from when a provision applied.
"""

import io
import re
import xml.etree.ElementTree as ET
import zipfile
import zlib
from collections.abc import Iterator
from dataclasses import dataclass
from functools import partial

from bb_contracts import Digest, Reference

from lexreason.snapshots import Connector, SchemaChange, Source, sha256

PARSER = Reference.parse("gii-norm@1")
DTD_URI = "https://www.gesetze-im-internet.de/dtd/1.01/gii-norm.dtd"
DTD_DIGEST = Digest("95db2514fbd5e79280511d05ed45c1449616aa1123a26c594f006f6150a5acd8")
MAX_BYTES = 32 * 1024 * 1024

_PROLOG = re.compile(
    rb'<\?xml version="1\.0" encoding="UTF-8" ?\?>\s*'
    rb'<!DOCTYPE dokumente SYSTEM "' + re.escape(DTD_URI.encode()) + rb'">\s*<dokumente[ >]'
)
_REVISION = re.compile(r"[0-9]{14}")
_DOKNR = re.compile(r"BJN[A-Z0-9]{8,40}")

_SECTION = re.compile(r"§ ([0-9]+[a-z]*)")
_ARTICLE = re.compile(r"Art ([0-9]+[a-z]*)")
_ANNEX = re.compile(r"Anlage ([0-9]+[a-z]*)")
_NOT_ADDRESSED = re.compile(r"\(XXXX\) ?§§ .+|Inhaltsübersicht")
_REPEALED = re.compile(r"\((?:weggefallen|aufgehoben|gegenstandslos)\)|-")
_PARAGRAPH = re.compile(r"\(([0-9]+[a-z]*)\)\s*(?!bis \()")
_PARAGRAPH_RANGE = re.compile(r"\([0-9]+[a-z]*\) bis \([0-9]+[a-z]*\) \(weggefallen\)")
_LABELS = (
    ("nr", re.compile(r"([0-9]+[a-z]*)\.")),
    ("buchst", re.compile(r"([a-z])\)")),
    ("doppelbuchst", re.compile(r"(([a-z])\2)\)")),
)

_NOTE = re.compile(r"\(\+\+\+(.*?)\+\+\+\)")
_EDITORIAL = frozenset({"noindex", "kommentar"})
_WINDOW = 1000  # Characters before a full stop that decide whether it ends a sentence.
_LIST = "\ufffc"  # Stands for a list inside the running text.
_END = re.compile(r"[.!?][“\")]*(?=\s+[„\"(]?[A-ZÄÖÜ§\ufffc])")
_ABBREVIATION = re.compile(
    r"(?:\b(?:Abs|Nr|Art|Buchst|Satz|S|Halbs|Alt|vgl|bzw|ggf|usw|gem|i|V|m|z|B|d|h|u|a|Bek|G|v|Nrn"
    r"|EG|ABl|BGBl|GBl|RGBl|Anl|Kap|Abschn|Dr|St|Tel|einschl|sog|ca|Mio|Mrd|evtl|entspr))\.$"
)
_NUMBER = re.compile(r"[0-9]{1,3}\.")
_ENUMERATION = re.compile(r"[0-9]+[a-z]*|und|oder|bis")
_REFERENCE = re.compile(
    r"§§?|Artikels?|Absatz(?:es)?|Absätzen?|Abs\.|Nummern?|Nr\.|Satz(?:es)?|Sätzen?|Buch"
)


@dataclass(frozen=True, slots=True)
class Passage:
    """Text below a stable address such as `bgb/par-477/abs-1/satz-2/nr-1`."""

    address: str
    text: str


@dataclass(frozen=True, slots=True)
class Provision:
    """Section, article or annex.

    Attributes:
        address: Address of the whole provision.
        doknr: Identifier given by the source.
        title: Official heading, or an empty text.
        text: Whole text without the footnotes.
        passages: Paragraphs, sentences and numbers in their order. An annex has none,
            because its forms and tables follow no common numbering.
        footnotes: Notes of the editor and official notes, such as `bgb/par-204/fn-1`.
            They are not part of the law, and their number is their position.
    """

    address: str
    doknr: str
    title: str
    text: str
    passages: tuple[Passage, ...]
    footnotes: tuple[Passage, ...] = ()


@dataclass(frozen=True, slots=True)
class Document:
    """Parsed law.

    Attributes:
        revision: Time at which the source built the file, as fourteen digits.
        notes: Statements of the source about the state of the text. They name the last
            change and are no verified period of validity.
        provisions: All provisions that have an address.
    """

    revision: str
    notes: tuple[str, ...]
    provisions: tuple[Provision, ...]

    def text(self, address: str) -> str:
        """Return the text below an address.

        Raises:
            KeyError: If the document has no such address.
        """
        for provision in self.provisions:
            if provision.address == address:
                return provision.text
            if address.startswith(provision.address + "/"):
                for passage in (*provision.passages, *provision.footnotes):
                    if passage.address == address:
                        return passage.text
        raise KeyError(address)


def connector(slug: str, doknr: str, dtd: Digest = DTD_DIGEST) -> Connector[Document]:
    """Return the connector for one law.

    Args:
        slug: Name of the law in the address of the site, for example `bgb`.
        doknr: Identifier that the file has to state.
        dtd: Digest of the only accepted schema.
    """
    site = "https://www.gesetze-im-internet.de"
    return Connector(
        source=Source(
            id=f"gii-{slug}",
            publisher="Bundesministerium der Justiz und für Verbraucherschutz",
            document_uri=f"{site}/{slug}/xml.zip",
            schema_uri=DTD_URI,
            terms_uri=f"{site}/hinweise.html",
            license_ref="LicenseRef-gesetze-im-internet",
            allowed_uses=("local-processing",),
            coverage="current consolidated version only, no historical versions",
        ),
        parser=PARSER,
        parse=partial(parse, slug=slug, doknr=doknr, dtd=dtd),
        revision=lambda document: document.revision,
    )


def parse(archive: bytes, schema: bytes, *, slug: str, doknr: str, dtd: Digest) -> Document:
    """Read the archive of one law.

    Raises:
        SchemaChange: If the archive, the schema or the structure has an unexpected form.
    """
    if sha256(schema) != dtd:
        raise SchemaChange("the schema of the source differs from the examined one")
    content = _unpack(archive)
    # Without an internal subset there are no entities that could be expanded.
    if not _PROLOG.match(content):
        raise SchemaChange("unexpected XML declaration or document type")
    try:
        root = ET.fromstring(content)
    except ET.ParseError as error:
        raise SchemaChange(f"malformed XML: {error}") from error
    _check_structure(root, _children(schema.decode("utf-8")))
    if root.get("doknr") != doknr:
        raise SchemaChange("the file contains another document")
    revision = root.get("builddate", "")
    if not _REVISION.fullmatch(revision):
        raise SchemaChange("missing or invalid builddate")
    provisions = [item for norm in root for item in _provision(norm, slug)]
    if not provisions:
        raise SchemaChange("no provision found")
    seen: set[str] = set()
    for address in _addresses(provisions):
        if address in seen:
            raise SchemaChange(f"the address {address} is not unique")
        seen.add(address)
    notes = tuple(
        ": ".join(_flat(part) for part in note)
        for note in root.iterfind("norm/metadaten/standangabe")
    )
    return Document(revision, notes, tuple(provisions))


def _addresses(provisions: list[Provision]) -> Iterator[str]:
    for provision in provisions:
        yield provision.address
        for passage in provision.passages:
            yield passage.address


def _unpack(archive: bytes) -> bytes:
    """Return the only XML file of the archive. No name is ever used as a path."""
    try:
        with zipfile.ZipFile(io.BytesIO(archive)) as file:
            names = [item for item in file.infolist() if item.filename.lower().endswith(".xml")]
            if len(names) != 1:
                raise SchemaChange(f"{len(names)} XML files instead of one")
            with file.open(names[0]) as member:
                content = member.read(MAX_BYTES + 1)
    except (
        zipfile.BadZipFile,
        zlib.error,
        NotImplementedError,
        RuntimeError,
        EOFError,
        OSError,
    ) as error:
        raise SchemaChange(f"unreadable archive: {error}") from error
    if len(content) > MAX_BYTES:
        raise SchemaChange("the XML file is too large")
    return content


def _children(dtd: str) -> dict[str, frozenset[str] | None]:
    """Return the permitted children of each element. `None` permits everything."""
    dtd = re.sub(r"<!--.*?-->", "", dtd, flags=re.DOTALL)
    entities = dict(re.findall(r'<!ENTITY\s+%\s+(\S+)\s+"([^"]*)"\s*>', dtd))
    children: dict[str, frozenset[str] | None] = {}
    for name, content in re.findall(r"<!ELEMENT\s+(\S+)\s+([^>]*)>", dtd):
        model = content
        for _ in range(8):  # Entities may contain entities.
            model = re.sub(r"%([^;\s]+);", lambda match: entities.get(match[1], ""), model)
        names = frozenset(re.findall(r"#?[A-Za-z][\w.-]*", model))
        children[name] = None if names == {"ANY"} else names - {"EMPTY"}
    return children


def _check_structure(root: ET.Element, children: dict[str, frozenset[str] | None]) -> None:
    """Check that every element and every text stands where the schema permits it."""
    for element in root.iter():
        if element.tag not in children:
            raise SchemaChange(f"unknown element {element.tag}")
        permitted = children[element.tag]
        if permitted is None:
            continue
        for child in element:
            if child.tag not in permitted:
                raise SchemaChange(f"unexpected element {child.tag} in {element.tag}")
        texts = [element.text, *(child.tail for child in element)]
        if "#PCDATA" not in permitted and any(text and text.strip() for text in texts):
            raise SchemaChange(f"unexpected text in {element.tag}")
    for norm in root:
        if norm.find("metadaten/jurabk") is None:
            raise SchemaChange("a norm without metadaten or jurabk")


def _provision(norm: ET.Element, slug: str) -> Iterator[Provision]:
    """Yield the provision of a norm. Headings and repealed ranges have no address."""
    label = _clean(norm.findtext("metadaten/enbez") or "")
    division = _clean(norm.findtext("metadaten/gliederungseinheit/gliederungsbez") or "")
    article = _ARTICLE.fullmatch(division)
    section = _SECTION.fullmatch(label)
    annex = _ANNEX.fullmatch(label)
    if _NOT_ADDRESSED.fullmatch(label) or (not label and not article):
        return
    if section and (article or not division):
        address = (
            f"{slug}/art-{article[1]}/par-{section[1]}" if article else f"{slug}/par-{section[1]}"
        )
    elif annex:
        address = f"{slug}/anlage-{annex[1]}"
    elif article and not label:
        address = f"{slug}/art-{article[1]}"
    else:
        raise SchemaChange(f"unknown label {label[:60]!r} in {division[:60]!r}")
    doknr = norm.get("doknr", "")
    if not _DOKNR.fullmatch(doknr):
        raise SchemaChange(f"{address}: missing or invalid doknr")
    content = norm.find("textdaten/text/Content")
    blocks = [] if content is None else list(content)
    texts = [_flat(block) for block in blocks]
    yield Provision(
        address=address,
        doknr=doknr,
        title=_clean("".join(_strings(norm.find("metadaten/titel")))),
        text="\n".join(text for text in texts if text),
        passages=() if annex else tuple(_paragraphs(blocks, address)),
        footnotes=tuple(
            Passage(f"{address}/fn-{number}", note)
            for number, note in enumerate(_footnotes(norm), start=1)
        ),
    )


def _footnotes(norm: ET.Element) -> Iterator[str]:
    """Yield the notes of the editor and then the official ones."""
    for block in norm.iterfind("textdaten/fussnoten/Content/*"):
        # The captured text of a marked note and the text between two of them alternate.
        yield from filter(None, map(_clean, _NOTE.split(_flat(block))))
    for note in norm.iterfind("textdaten/text/Footnotes/Footnote"):
        yield from filter(None, [_flat(note)])


def _paragraphs(blocks: list[ET.Element], address: str) -> Iterator[Passage]:
    filled = [block for block in blocks if _flat(block)]
    for block in filled:
        text = _flat(block)
        if block.tag != "P":
            raise SchemaChange(f"{address}: unexpected element {block.tag}")
        if _REPEALED.fullmatch(text) or _PARAGRAPH_RANGE.fullmatch(text):
            continue
        number = _PARAGRAPH.match(text)
        if number is None and len(filled) > 1:
            raise SchemaChange(f"{address}: a paragraph without a number")
        if number is None:
            yield from _sentences(block, address)
            continue
        place = f"{address}/abs-{number[1]}"
        yield Passage(place, text[number.end() :])
        if not _REPEALED.fullmatch(text[number.end() :]):
            yield from _sentences(block, place, skip=number[0].strip())


def _sentences(block: ET.Element, address: str, skip: str = "") -> Iterator[Passage]:
    """Yield the sentences of a paragraph and the numbers inside them.

    The source does not mark sentences. Their numbers are derived by `split_sentences`.
    """
    text, lists = _with_lists(block)
    text = text.removeprefix(skip).strip()
    for index, sentence in enumerate(split_sentences(text, [_flat(item) for item in lists]), 1):
        place = f"{address}/satz-{index}"
        used, lists = lists[: sentence.count(_LIST)], lists[sentence.count(_LIST) :]
        yield Passage(place, _fill(sentence, used))
        for item in used:
            yield from _items(item, place)


def _items(listing: ET.Element, address: str) -> Iterator[Passage]:
    """Yield the numbers and letters of a list. Dashes and other marks have no address."""
    for term, item in zip(listing[::2], listing[1::2], strict=True):
        label = _flat(term)
        place = next(
            (
                f"{address}/{name}-{found[1]}"
                for name, form in _LABELS
                if (found := form.fullmatch(label))
            ),
            None,
        )
        if place is not None:
            yield Passage(place, _flat(item))
            for part in item:
                for nested in _with_lists(part)[1]:
                    yield from _items(nested, place)


def split_sentences(text: str, lists: list[str]) -> list[str]:
    """Split a paragraph into sentences.

    Args:
        text: Running text in which U+FFFC stands for a list.
        lists: Texts of these lists. A list that ends with a full stop also ends its
            sentence.
    """
    sentences = []
    start = 0
    remaining = iter(lists)
    ends = {
        match.end()
        for match in _END.finditer(text)
        if _is_end(text[max(0, match.end() - _WINDOW) : match.end()])
    }
    for match in re.finditer(_LIST, text):
        if re.search(r"[.!?][“\")]*$", next(remaining)):
            ends.add(match.end())
    for end in sorted(ends):
        sentences.append(text[start:end].strip())
        start = end
    return [sentence for sentence in (*sentences, text[start:].strip()) if sentence]


def _is_end(before: str) -> bool:
    if _ABBREVIATION.search(before):
        return False
    *words, last = before.split()
    if not _NUMBER.fullmatch(last):
        return True
    # "Absatz 2. Der" ends a sentence, while "1. Januar" and "18. Lebensjahr" do not.
    while words and _ENUMERATION.fullmatch(words[-1].rstrip(",")):
        words.pop()
    return bool(words) and _REFERENCE.fullmatch(words[-1]) is not None


def _strings(element: ET.Element | None) -> Iterator[str]:
    """Yield the text without editorial notes. A line break separates words."""
    if element is None:
        return
    if element.tag not in _EDITORIAL:
        yield element.text or ""
        for child in element:
            separate = child.tag in ("BR", "DL", "DT", "DD", "LA", "P", "row", "entry")
            yield " " if separate else ""
            yield from _strings(child)
            yield " " if separate else ""
            yield child.tail or ""


def _with_lists(element: ET.Element) -> tuple[str, list[ET.Element]]:
    """Return the text with a placeholder for each list and the lists in their order."""
    lists: list[ET.Element] = []

    def strings(parent: ET.Element) -> Iterator[str]:
        if parent.tag in _EDITORIAL:
            return
        yield (parent.text or "").replace(_LIST, "")
        for child in parent:
            if child.tag == "DL":
                lists.append(child)
                yield f" {_LIST} "
            else:
                yield " " if child.tag == "BR" else ""
                yield from strings(child)
            yield (child.tail or "").replace(_LIST, "")

    return _clean("".join(strings(element))), lists


def _fill(sentence: str, lists: list[ET.Element]) -> str:
    for item in lists:
        sentence = sentence.replace(_LIST, _flat(item), 1)
    return _clean(sentence)


def _flat(element: ET.Element) -> str:
    return _clean("".join(_strings(element)))


def _clean(text: str) -> str:
    return " ".join(text.split())


CONNECTORS = {
    item.source.id: item
    for item in (
        connector("bgb", "BJNR001950896"),
        connector("bgbeg", "BJNR006049896"),
    )
}
