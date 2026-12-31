"""Links from a passage to its definitions, exceptions and footnotes.

Only an explicit reference such as "Abweichend von § 271 Absatz 1" leads to a link. A
reference that cannot be resolved to exactly one address is reported with a reason. An
extracted link is a draft, and only a person can make it binding.
"""

import re
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Self

from bb_contracts import Digest

from lexreason.case import ADDRESS, ReviewState, _fields, _list, _match, read_json
from lexreason.gii import Document

SCHEMA = "passage-links@1"

_LEVELS = ("art", "par", "abs", "satz", "nr", "buchst")
_UNIT = re.compile(
    r"(?<!\w)(?:(?P<art>Artikels?|Artikeln|Art\.)|(?P<par>§§?)|(?P<abs>Absatz(?:es)?|Absätzen?|Abs\.)"
    r"|(?P<satz>Satz(?:es)?|Sätzen?)|(?P<nr>Nummern?|Nrn?\.)|(?P<buchst>Buchstaben?|Buchst\.)) "
)
_NUMBER = re.compile(r"[0-9]+[a-z]*(?!\w)")
_LETTER = re.compile(r"[a-z](?![\w.)])")
_SEPARATOR = re.compile(r", | (?:und|oder|sowie|u\.) | (?P<range>bis) ")
_ARTICLE = re.compile(r"(?:den|der|dem|des) ")  # "des § 910 und des § 923"
_NEXT_ITEM = re.compile(r"[0-9]+[a-z]*\. \S")  # "Absatz 1, 2. Verträge" continues a list.

_FINER = re.compile(
    r" (?:\w+ )?(?:Halbs|Alternative|Alt\.|Variante|Unterabs|Doppelbuchst|Teilsatz)"
    r"| des (?:§|Abs|Art|Satz)| bis "
)
_VERSION = re.compile(r"[^.;]{0,40}? in der [^.;]{0,80}?Fassung")
_LAW = re.compile(
    r" (?:des|der|dieses|jenes) (?:[\w-]+ ){0,4}?[\w-]*(?:[Gg]esetz(?:es|buche?s)|[Oo]rdnung"
    r"|[Rr]ichtlinie|[Aa]bkommens|[Üü]bereinkommens|[Vv]ertrags)\b| [A-ZÄÖÜ]\w*[A-ZÄÖÜ]\w*\b"
)

_ARTICLE_WORD = r"(?:(?:den|der|dem|des) )?"
_DEVIATION = re.compile(
    rf"\b[Aa]bweichend von {_ARTICLE_WORD}"
    r"(?:(?:Vorschrift|Bestimmung|Regelung)(?:en)? (?:des|der) )?$"
)
_NOT_APPLIED = re.compile(
    r" (?:(?:gilt|gelten) nicht\b(?! nur)"
    r"|(?:ist|sind) (?:insoweit )?nicht (?:entsprechend )?(?:anzuwenden|anwendbar)"
    r"|(?:findet|finden) (?:insoweit )?keine Anwendung)"
)
_IMPLICIT = re.compile(r"\b[Dd](?:ies|as) gilt nicht\b(?! nur)")
_MEANING = re.compile(r"\bim Sinne (?:des|der|von) $")
_TERM = re.compile(r"[A-ZÄÖÜ][\w-]+ \($")
_CONTEXT = 80  # Characters before a reference that can contain its trigger.

type _Path = tuple[tuple[str, str], ...]


class LinkKind(StrEnum):
    """What the target of a link is for its source."""

    DEFINITION = "definition"
    EXCEPTION = "exception"
    FOOTNOTE = "footnote"


class LinkProblem(StrEnum):
    """Why a reference did not lead to a link."""

    UNKNOWN_ADDRESS = "unknown_address"
    AMBIGUOUS_ADDRESS = "ambiguous_address"
    OTHER_LAW = "other_law"
    OTHER_VERSION = "other_version"
    UNREADABLE_REFERENCE = "unreadable_reference"
    IMPLICIT_REFERENCE = "implicit_reference"


@dataclass(frozen=True, slots=True)
class Location:
    """Characters of a passage in a snapshot that state a link.

    Attributes:
        snapshot: Identity of the snapshot.
        address: Passage or footnote that contains the statement.
        start: First character in the text of this address.
        end: Character after the last one.
    """

    snapshot: Digest
    address: str
    start: int
    end: int

    def __post_init__(self) -> None:
        _match(ADDRESS, self.address, "address")
        if type(self.start) is not int or type(self.end) is not int:
            raise ValueError("the location is not a pair of integers")
        if not 0 <= self.start < self.end:
            raise ValueError("the location is empty or negative")


@dataclass(frozen=True, slots=True)
class Link:
    """Link between two addresses of the same snapshot.

    Attributes:
        kind: What the target is for the source.
        source: Passage that the definition, exception or footnote belongs to.
        target: Definition, exception or footnote.
        location: Where the law or its editor states the link.
        review: Only a reviewed link is binding.
    """

    kind: LinkKind
    source: str
    target: str
    location: Location
    review: ReviewState = ReviewState.DRAFT

    def __post_init__(self) -> None:
        _match(ADDRESS, self.source, "source")
        _match(ADDRESS, self.target, "target")
        if self.source == self.target:
            raise ValueError(f"{self.source} is linked to itself")

    @classmethod
    def from_json(cls, data: object) -> Self:
        """Read the JSON form."""
        kind, source, target, location, review = _fields(data, *cls.__slots__)
        snapshot, address, start, end = _fields(location, *Location.__slots__)
        return cls(
            LinkKind(kind),
            source,
            target,
            Location(Digest(snapshot), address, start, end),
            ReviewState(review),
        )

    def to_json(self) -> dict[str, object]:
        """Return the JSON form. It contains no text of the source."""
        place = self.location
        return {
            "kind": self.kind.value,
            "source": self.source,
            "target": self.target,
            "location": {
                "snapshot": str(place.snapshot),
                "address": place.address,
                "start": place.start,
                "end": place.end,
            },
            "review": self.review.value,
        }


@dataclass(frozen=True, slots=True)
class Unresolved:
    """Reference that did not lead to a link."""

    kind: LinkKind
    problem: LinkProblem
    location: Location


@dataclass(frozen=True, slots=True)
class Extraction:
    """Draft links of a document and all references that need a person."""

    links: tuple[Link, ...]
    unresolved: tuple[Unresolved, ...]


def extract(document: Document, snapshot: Digest) -> Extraction:
    """Extract the links of a parsed snapshot. All of them are drafts.

    Args:
        document: Parsed text of the snapshot.
        snapshot: Identity of the snapshot, which every location repeats.
    """
    index = _Index(document)
    links: dict[Link, None] = {}  # Keeps the order and removes repetitions.
    unresolved: list[Unresolved] = []
    for kind, place, start, end, found in _statements(document, index):
        location = Location(snapshot, place, start, end)
        if isinstance(found, LinkProblem):
            unresolved.append(Unresolved(kind, found, location))
            continue
        for source, target in found:
            if source != target:
                links[Link(kind, source, target, location)] = None
    return Extraction(tuple(links), tuple(unresolved))


def load_links(path: Path) -> tuple[Link, ...]:
    """Read recorded links, including those without a review.

    Raises:
        ValueError: If the file is malformed or contains a link twice.
    """
    schema, records = _fields(read_json(path.read_text(encoding="utf-8")), "schema", "links")
    if schema != SCHEMA:
        raise ValueError(f"unsupported schema: {schema!r}")
    links = tuple(Link.from_json(item) for item in _list(records, "links"))
    if len({(item.kind, item.source, item.target, item.location) for item in links}) < len(links):
        raise ValueError("a link appears twice")
    return links


def binding_links(
    links: Iterable[Link], address: str, document: Document, snapshot: Digest
) -> tuple[Link, ...]:
    """Return the reviewed links of a passage and of the units that contain it.

    A link of another snapshot is ignored, because its review does not cover a new text.

    Raises:
        ValueError: If a reviewed link of this snapshot names an unknown address or a
            location outside of the text.
    """
    found = []
    for link in links:
        if link.review is not ReviewState.REVIEWED or link.location.snapshot != snapshot:
            continue
        for name in (link.source, link.target, link.location.address):
            try:
                text = document.text(name)
            except KeyError:
                raise ValueError(f"a reviewed link names the unknown address {name}") from None
        if link.location.end > len(text):
            raise ValueError(f"the location in {link.location.address} lies outside of the text")
        if address == link.source or address.startswith(link.source + "/"):
            found.append(link)
    return tuple(found)


type _Pairs = list[tuple[str, str]]
type _Statement = tuple[LinkKind, str, int, int, _Pairs | LinkProblem]


def _statements(document: Document, index: "_Index") -> Iterator[_Statement]:
    """Yield every statement of a link with its place and its pairs of source and target."""
    for provision in document.provisions:
        for passage in provision.passages:
            # Paragraphs repeat their sentences, and sentences contain their numbers.
            if passage.address.rsplit("/", maxsplit=1)[-1].startswith("satz-"):
                yield from _in_sentence(passage.address, passage.text, index)
        for note in provision.footnotes:
            yield _in_footnote(provision.address, note.address, note.text, index)


def _in_sentence(address: str, text: str, index: "_Index") -> Iterator[_Statement]:
    for match in _IMPLICIT.finditer(text):
        yield (
            LinkKind.EXCEPTION,
            address,
            match.start(),
            match.end(),
            LinkProblem.IMPLICIT_REFERENCE,
        )
    position = 0
    while unit := _UNIT.search(text, position):
        items, end = _references(text, unit.start(), _path(address))
        position = max(end, unit.end())
        offset = max(0, unit.start() - _CONTEXT)
        before, after = text[offset : unit.start()], text[end:]
        kind = LinkKind.EXCEPTION
        if trigger := _DEVIATION.search(before):
            start = offset + trigger.start()
        elif denial := _NOT_APPLIED.match(after):
            start, end = unit.start(), end + denial.end()
        elif trigger := _MEANING.search(before) or (
            _TERM.search(before) if after[:1] == ")" and _in_one_section(items) else None
        ):
            kind, start = LinkKind.DEFINITION, offset + trigger.start()
        else:
            continue
        found = index.resolve(address, items, after)
        if isinstance(found, LinkProblem):
            yield kind, address, start, max(end, unit.end()), found
        elif kind is LinkKind.EXCEPTION:
            yield kind, address, start, end, [(item, address) for item in found]
        else:
            yield kind, address, start, end, [(address, item) for item in found]


def _in_one_section(items: list[tuple[_Path, bool]]) -> bool:
    """Tell a definition such as "(§ 13)" from a list of rules such as "(§§ 557 bis 561)"."""
    sections = {tuple(part for part in path if part[0] in ("art", "par")) for path, _ in items}
    return len(sections) == 1


def _in_footnote(provision: str, address: str, text: str, index: "_Index") -> _Statement:
    """Link a footnote to the passage that it names, or to its provision."""
    if not _UNIT.match(text) or ":" not in text:
        return LinkKind.FOOTNOTE, address, 0, len(text), [(provision, address)]
    head = text[: text.index(":")]
    items, end = _references(head, 0, _path(provision))
    found: list[str] | LinkProblem = LinkProblem.UNREADABLE_REFERENCE
    if head[end:] in ("", " Kursivdruck"):
        found = index.resolve(provision, items, "")
    if isinstance(found, LinkProblem):
        return LinkKind.FOOTNOTE, address, 0, len(head), found
    return LinkKind.FOOTNOTE, address, 0, len(head), [(item, address) for item in found]


def _path(address: str) -> _Path:
    parts = (part.partition("-") for part in address.split("/")[1:])
    return tuple((unit, number) for unit, _, number in parts)


def _references(text: str, position: int, base: _Path) -> tuple[list[tuple[_Path, bool]], int]:
    """Read consecutive references such as "§ 5 Absatz 1 und 3 Satz 2".

    Args:
        text: Text that contains the references.
        position: Start of the first unit.
        base: Path of the passage. It completes a reference that starts below a section.

    Returns:
        The path of each reference with a mark whether a range from the previous one ends
        here, and the position after the last reference. A finer unit replaces the path of
        the number that it follows.
    """
    items: list[tuple[_Path, bool]] = []
    end = position
    finer = False
    while unit := _UNIT.match(text, position):
        name = unit.lastgroup or ""
        form = _LETTER if name == "buchst" else _NUMBER
        number = form.match(text, unit.end())
        previous = items[-1][0] if items else base
        if number is None or (finer and _LEVELS.index(name) <= _LEVELS.index(previous[-1][0])):
            break
        above = tuple(part for part in previous if part[0] in _LEVELS[: _LEVELS.index(name)])
        if finer and items.pop()[1]:
            return [], number.end()  # A range such as "§§ 1 bis 3 Absatz 2" is unclear.
        items.append(((*above, (name, number[0])), False))
        end = number.end()
        while (
            (separator := _SEPARATOR.match(text, end))
            and (number := form.match(text, separator.end()))
            and not _NEXT_ITEM.match(text, separator.end())
        ):
            items.append(((*above, (name, number[0])), separator["range"] is not None))
            end = number.end()
        separator = _SEPARATOR.match(text, end)
        finer = text[end : end + 1] == " " and _UNIT.match(text, end + 1) is not None
        if finer:
            position = end + 1
        elif separator and not separator["range"]:
            article = _ARTICLE.match(text, separator.end())
            position = article.end() if article else separator.end()
        else:
            break
    return items, end


class _Index:
    """Addresses of a document in their order."""

    def __init__(self, document: Document) -> None:
        self._addresses = {
            address: None
            for provision in document.provisions
            for address in (provision.address, *(item.address for item in provision.passages))
        }
        self._siblings: defaultdict[str, list[str]] = defaultdict(list)
        self._without_sentence: defaultdict[str, list[str]] = defaultdict(list)
        for address in self._addresses:
            self._siblings[self._family(address)].append(address)
            short = re.sub(r"/satz-[0-9]+(?=/)", "", address)
            if short != address:
                self._without_sentence[short].append(address)

    def resolve(
        self, address: str, items: list[tuple[_Path, bool]], after: str
    ) -> list[str] | LinkProblem:
        """Return the addresses of references, or the first reason why one is unclear.

        Args:
            address: Any address of the same law.
            items: References as read by `_references`.
            after: Text behind them, which can name another law or version.
        """
        if not items or _FINER.match(after):
            return LinkProblem.UNREADABLE_REFERENCE
        if _LAW.match(after):
            return LinkProblem.OTHER_LAW
        if _VERSION.match(after):
            return LinkProblem.OTHER_VERSION
        law = address.split("/", maxsplit=1)[0]
        found: list[str] = []
        for path, ends_range in items:
            target = self._one("/".join((law, *(f"{unit}-{number}" for unit, number in path))))
            if isinstance(target, LinkProblem):
                return target
            if ends_range:
                family = self._siblings[self._family(target)]
                if found[-1] not in family or family.index(found[-1]) >= family.index(target):
                    return LinkProblem.UNREADABLE_REFERENCE
                found += family[family.index(found[-1]) + 1 : family.index(target)]
            found.append(target)
        return found

    def _one(self, address: str) -> str | LinkProblem:
        if address in self._addresses:
            return address
        # A law often leaves out the sentence, as in "§ 434 Absatz 2 Nummer 3".
        candidates = self._without_sentence.get(address, [])
        if len(candidates) == 1:
            return candidates[0]
        return LinkProblem.AMBIGUOUS_ADDRESS if candidates else LinkProblem.UNKNOWN_ADDRESS

    @staticmethod
    def _family(address: str) -> str:
        """Return the address without its last number."""
        return address.rpartition("-")[0]
