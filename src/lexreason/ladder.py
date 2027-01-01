"""Selection of versions and exceptions on top of a finished ranking.

Both steps reorder or remove the entries of a ranking and never search again. Only a
reviewed link whose snapshot supplies the selected text is followed. ADR-019 explains the
order of the steps and the reasons for an abstention.
"""

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field

from lexreason.case import ReviewState
from lexreason.links import Link, LinkKind
from lexreason.retrieval import Unit
from lexreason.versions import Reason, Selection, Version

MAX_EDGES = 2

type Choose = Callable[[str], Selection]


@dataclass(frozen=True, slots=True)
class Entry:
    """Unit in one version of its section.

    Attributes:
        version: Version that contains the text.
        address: Address of the unit, which is the same in all versions.
        heading: Heading of the section.
        text: Text that is returned.
    """

    version: Version
    address: str
    heading: str
    text: str


@dataclass(frozen=True, slots=True)
class Reading:
    """Ranking in which every section has exactly one selected version.

    Attributes:
        ranking: Keys of the entries, the best one first.
        withheld: Sections without a selectable version, with the reason.
        reason: Reason for the abstention if the first section has no version, or `None`.
    """

    ranking: tuple[str, ...] = ()
    withheld: Mapping[str, Reason] = field(default_factory=dict)
    reason: Reason | None = None


class History:
    """Entries of all versions of a law and the links between them."""

    def __init__(self, entries: Iterable[Entry], links: Iterable[Link] = ()) -> None:
        """Order the entries and keep the links that may be followed.

        The newest version comes first. A search that decides a tie by the key therefore
        prefers it. The units of one version stay next to each other.

        Args:
            entries: Entries in the order of the law.
            links: Recorded links. Drafts and links that are no exceptions are ignored.
        """
        ordered = sorted(entries, key=lambda entry: entry.version.valid_from, reverse=True)
        self.entries = {f"{number:04d}": entry for number, entry in enumerate(ordered)}
        self.units = tuple(
            Unit(key, entry.version.id, entry.heading, entry.text)
            for key, entry in self.entries.items()
        )
        self._snapshots = {entry.version.id: entry.version.snapshot for entry in ordered}
        self._exceptions = [
            link
            for link in links
            if link.kind is LinkKind.EXCEPTION and link.review is ReviewState.REVIEWED
        ]

    def applicable(self, ranking: Sequence[str], choose: Choose, limit: int) -> Reading:
        """Keep the entries of the selected versions.

        Args:
            ranking: Keys of a search over all versions.
            choose: Selection of the version of a section.
            limit: Largest number of entries that are kept.
        """
        kept: list[str] = []
        withheld: dict[str, Reason] = {}
        for place, key in enumerate(ranking):
            version = self.entries[key].version
            selection = choose(version.provision)
            if selection.reason_code is not None:
                if place == 0:
                    return Reading(reason=selection.reason_code)
                withheld[version.provision] = selection.reason_code
            elif selection.version_id == version.id:
                kept.append(key)
                if len(kept) == limit:
                    break
        return Reading(tuple(kept), withheld)

    def with_exceptions(self, reading: Reading, choose: Choose, limit: int) -> Reading:
        """Insert the exceptions of each hit directly behind it.

        An exception stands behind the first hit that leads to it. Exceptions of exceptions
        follow up to `MAX_EDGES` edges away, and the nearer ones come first.

        Args:
            reading: Result of `applicable`.
            choose: The same selection as before.
            limit: Largest number of entries that are kept.
        """
        order: dict[str, None] = {}
        withheld = dict(reading.withheld)
        for hit in reading.ranking:
            if len(order) >= limit:
                break
            order.setdefault(hit)
            reached, front = {hit}, [hit]
            for _ in range(MAX_EDGES):
                found = {
                    key
                    for source in front
                    for key in self._follow(self.entries[source].address, choose, withheld)
                }
                front = sorted(found - reached, key=lambda key: self.entries[key].address)
                reached.update(front)
                order.update(dict.fromkeys(key for key in front if key not in order))
        return Reading(tuple(order)[:limit], withheld, reading.reason)

    def _follow(self, address: str, choose: Choose, withheld: dict[str, Reason]) -> Iterable[str]:
        """Yield the exceptions one edge away and note those without a selectable version."""
        for link in self._exceptions:
            if not _overlap(address, link.source):
                continue
            # The review covers the text of one snapshot, so another text breaks the edge.
            stated = self._select(link.location.address, choose, withheld)
            if stated is None or self._snapshots.get(stated) != link.location.snapshot:
                continue
            target = self._select(link.target, choose, withheld)
            for key, entry in self.entries.items():
                if entry.version.id == target and _overlap(entry.address, link.target):
                    yield key

    @staticmethod
    def _select(address: str, choose: Choose, withheld: dict[str, Reason]) -> str | None:
        provision = section_of(address)
        selection = choose(provision)
        if selection.reason_code is not None:
            withheld[provision] = selection.reason_code
        return selection.version_id


def section_of(address: str) -> str:
    """Return the section or article that contains an address."""
    return "/".join(address.split("/")[:2])


def _overlap(one: str, other: str) -> bool:
    """Return whether one of the addresses contains the other one or equals it."""
    return f"{one}/".startswith(f"{other}/") or f"{other}/".startswith(f"{one}/")
