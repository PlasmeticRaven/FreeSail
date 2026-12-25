"""The agent's journal (spec M4 §11; `docs/agents/README.md` commitment 5): an audit
trail of its own, per station, saved with the game.

The `journal` tool appends a note; the harness appends its own entries (stood by, opted
out, stopped, nudged, paused) so that the exit report has a record behind it. The
journal is kept on the World by station name (`World.agent_journals`), apart from the
agent, so that a released station's journal is still shown by `show the watcher's
journal` and saved by `World.save()`. A save restores it on load, and a replay writes
it again from the recorded transcript, entry for entry (`tests/test_agents.py`).

**Read back, and whose** (package 37g, item 15). The journal is the station's record: the
model at the station reads it back with the `read_journal` tool (`select`: newest first,
by count or since a tick, and by kind, its own notes apart from the harness's lines),
and a model that later takes the same station reads what the holder before it wrote
there. So each entry says whose it is (`by`, the identity at the station when it was
written; "" for the game's own scripted station and for an entry from before this
package, which a save simply leaves out).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from freesail import units
from freesail.world.hulls import world_of

__all__ = [
    "HANDOVER_KIND",
    "OWN_KINDS",
    "WORD_KEPT_KIND",
    "WORD_PASSED_KIND",
    "Journal",
    "JournalEntry",
    "journal_of",
    "journal_seen",
    "person_journal",
]

# The kinds of entry that are the model's own words: the journal tool's notes, and the
# handover and stand-down notes (the harness's lines are every other kind).
HANDOVER_KIND = "agent.handover"
OWN_KINDS: tuple[str, ...] = ("note", HANDOVER_KIND)
# The captain's word to a station nobody holds (package 37l; the review of gate 5c's
# playtests, G17: "a `tell` to an unmanned station is rejected and its words are lost"):
# kept in the station's journal, and passed to whoever takes the station next, in its
# first sample, with a line that says they were passed.
WORD_KEPT_KIND = "agent.word_kept"
WORD_PASSED_KIND = "agent.word_passed"
# A person nobody holds, spoken for by the director (package 52; spec M7b §9): his words,
# journaled as his, and what was said to him or asked of him, in his own journal (the
# person's, package 45c), which a model or the player bound to him later reads back.
SAID_KIND = "person.said"
HEARD_KIND = "person.heard"


@dataclass(frozen=True)
class JournalEntry:
    tick: int
    stamp: str  # the watch-and-bells stamp people read
    kind: str  # "note" for the tool's notes; else the harness's log kind, "agent.stood_by"
    text: str
    by: str = ""  # whose entry it is: the identity at the station then (package 37g)

    @property
    def own(self) -> bool:
        """The model's own words (a note, a handover or a stand-down note), as apart from
        the harness's lines about it."""
        return self.kind in OWN_KINDS

    def line(self) -> str:
        who = "" if self.kind == "note" else f"({self.kind.removeprefix('agent.')}) "
        return f"{self.stamp}  {who}{self.text}"

    def to_dict(self) -> dict[str, Any]:
        d = {"tick": self.tick, "stamp": self.stamp, "kind": self.kind, "text": self.text}
        if self.by:
            d["by"] = self.by
        return d


def _holder(world: Any, station: str) -> Any:
    """The person the station is bound to now, or None for nobody named (the
    watcher's, a passenger's before anyone is aboard, a world with no people)."""
    stations = getattr(world, "stations", None)
    if stations is None:
        return None
    try:
        return stations.holder(station)
    except Exception:  # a people's build that cannot run binds nobody
        return None


def _book(by_person: dict[str, Journal], person: Any) -> tuple[str, Journal | None]:
    """The key a person's journal is kept under, and the journal when there is one: his
    name, and "<name>#2" and on for a second person of that name (two ships' companies are
    named from one list, and two of a name wrote in one book; carried fault 148). A journal
    from a checkpoint of before knows no person, and is the first's of its name who asks."""
    from freesail.world.people import Person

    name = str(getattr(person, "name", person) or "")
    key, n = name, 1
    while (journal := by_person.get(key)) is not None:
        if not isinstance(person, Person) or journal.person is None or journal.person is person:
            return key, journal
        n += 1
        key = f"{name}#{n}"
    return key, None


def _claim(journal: Journal, person: Any) -> None:
    from freesail.world.people import Person

    if journal.person is None and isinstance(person, Person):
        journal.person = person


def _seats_own(world: Any, station: str) -> Journal | None:
    """The book of the seat that has the station now, a model's or the player's; None where nobody
    sits there. A BOOK IS ITS WRITER'S (the lead's rule, nudge 557): a man who comes home to a
    post another has had since is bound to it again, and his own book is not hers who sits there."""
    seat = getattr(world, "player_seat", None)
    for h in ((getattr(world, "agents", None) or {}).get(station), seat):
        if h is None or h.station.name != station or h.agent.released:
            continue
        if getattr(h, "started", True):
            return getattr(h, "journal", None)
    return None


def journal_of(world: Any, station: str) -> Journal:
    """The journal of a station, for whatever writes in it or shows it: the book of the seat that
    has it now, and where nobody sits there, its holder's (`holders_journal`)."""
    own = _seats_own(world, station)
    if own is not None:
        world.agent_journals[station] = own
        return own
    return holders_journal(world, station)


def holders_journal(world: Any, station: str) -> Journal:
    """The journal a seat has as it is taken, which is its writer's from then on (package 45c, the
    owner's word of 2026-10-15 and his note 21 of gate m6a-2): the journal of the person who holds
    the station, so that a person moved to another station, or two stations of one kind held by two
    people, keep their own; a station bound to nobody named keeps one of its own name, and not the
    book of a man who has gone from her company to another ship's (two models wrote in one: a
    prize's captain, and whoever had the watch he left; the lead's nudge 544). Kept on the World by
    station name (`World.agent_journals`, which the save and `show the officer's journal` read) and
    by person (`World.person_journals`), the two names one object, re-pointed when the station's
    holder changes."""
    journals = world.agent_journals
    person = _holder(world, station)
    if not str(getattr(person, "name", "") or ""):
        journal = journals.get(station)
        if journal is None or _of_one_gone(world, journal):
            journal = journals[station] = Journal(station, _hull_id(world))
        return journal
    by_person = getattr(world, "person_journals", None)
    if by_person is None:  # a World from before package 45c (a checkpoint)
        by_person = world_of(world).person_journals = {}  # the World's (97)
    who, journal = _book(by_person, person)
    if journal is None:
        # the person's first station: the journal kept under its name until now is his
        journal = journals.get(station)
        if journal is None or journal in by_person.values():
            journal = Journal(station, _hull_id(world))
        by_person[who] = journal
    _claim(journal, person)
    journals[station] = journal
    return journal


def has_a_book(world: Any, station: str) -> bool:
    """Whether whoever is bound to the station has a journal of his own to go on in: one that a
    model has written in as him, and that nobody writes in now, as one does where he has another
    station besides. A book of nothing but words kept for him has had no writer."""
    from freesail.agents.harness import harnesses_of

    person = _holder(world, station)
    by_person = getattr(world, "person_journals", None) or {}
    his = _book(by_person, person)[1] if getattr(person, "name", "") else None
    if his is None or not any(e.own for e in his.entries):
        return False
    return not any(
        h.journal is his and h.started and not h.agent.released for _hull, h in harnesses_of(world)
    )


def _of_one_gone(world: Any, journal: Journal) -> bool:
    """Whether a book is a man's who is of another ship's company now."""
    from freesail.world.hearing import own_hull

    by_person = getattr(world, "person_journals", None) or {}
    registry = getattr(world, "registry", None)
    his = next((name for name, j in by_person.items() if j is journal), "")
    if not his or registry is None:
        return False
    man = next((p for p in registry.persons() if p.name == his), None)
    home = str(getattr(man, "home", "") or "")
    return bool(home) and home != own_hull(world)


def person_journal(world: Any, person: Any) -> Journal:
    """The journal of a person, whether or not he holds a station (package 52): his own,
    kept by his name (`World.person_journals`), the same object `journal_of` gives the
    station he is or will be bound to, so that what he said while nobody held him is in
    the journal the next holder reads back."""
    name = str(getattr(person, "name", person) or "")
    by_person = getattr(world, "person_journals", None)
    if by_person is None:  # a World from before package 45c (a checkpoint)
        by_person = world_of(world).person_journals = {}  # the World's (97)
    key, journal = _book(by_person, person)
    if journal is not None:
        _claim(journal, person)
        return journal
    stations = getattr(world, "stations", None)
    for station in stations.names() if stations is not None else ():
        try:
            holder = stations.holder(station)
        except Exception:  # a people's build that cannot run binds nobody
            holder = None
        if holder is person or (key == name and holder is not None and holder.name == name):
            return holders_journal(world, station)  # his station's, now his by name
    journal = Journal(name, _hull_id(world))
    _claim(journal, person)
    by_person[key] = journal
    return journal


def journal_seen(world: Any, station: str) -> Journal | None:
    """The station's journal as `journal_of` finds it, or None when there is none yet; a
    read, which makes none."""
    if (own := _seats_own(world, station)) is not None:
        return own
    person = _holder(world, station)
    by_person = getattr(world, "person_journals", None) or {}
    if str(getattr(person, "name", "") or ""):
        key, journal = _book(by_person, person)
        if journal is not None:
            return journal
        if key != person.name and world.agent_journals.get(station) in by_person.values():
            return None  # another's of his name: he has written none
    return world.agent_journals.get(station)


def _hull_id(world: Any) -> str:
    from freesail.core import acts

    return acts.hull_id_of(world)


class Journal:
    # whose it is (his `Person`), and the ship it was begun aboard, by her id ("" the game's
    # first), which tells one ship's from another's where it is nobody's (carried fault 148;
    # `core.note_books`). None in a checkpoint from before.
    person: Any = None
    hull: str | None = None

    def __init__(self, station: str, hull: str | None = None):
        self.station = station
        self.hull = hull
        self.entries: list[JournalEntry] = []

    def __len__(self) -> int:
        return len(self.entries)

    def append(self, world: Any, text: str, kind: str = "note", by: str = "") -> JournalEntry:
        text = " ".join(str(text).split())
        entry = JournalEntry(
            tick=world.clock.tick,
            stamp=units.time_stamp(world.clock.ship_time),
            kind=kind,
            text=text,
            by=by,
        )
        self.entries.append(entry)
        from freesail.core import acts

        acts.note(world, self, entry)  # a station's own entry, as its act (42)
        return entry

    def last_note(self) -> JournalEntry | None:
        """The last handover or stand-down note written at the station, by whoever held
        it (package 37g: every brief for a station taken again carries it whole)."""
        return next((e for e in reversed(self.entries) if e.kind == HANDOVER_KIND), None)

    def kept_words(self) -> list[str]:
        """The captain's words kept for the station since they were last passed to it
        (`WORD_KEPT_KIND`), oldest first; [] when there are none."""
        last = max(
            (i for i, e in enumerate(self.entries) if e.kind == WORD_PASSED_KIND), default=-1
        )
        return [e.text for e in self.entries[last + 1 :] if e.kind == WORD_KEPT_KIND]

    def size_words(self) -> str:
        """One line of the journal's size: '41 entries, the latest at Middle watch, 4 bells
        (02:00)'; '' when it is empty."""
        n = len(self.entries)
        if not n:
            return ""
        return f"{n} {'entry' if n == 1 else 'entries'}, the latest at {self.entries[-1].stamp}"

    def select(
        self, count: int | None = None, since_tick: int | None = None, kind: str = ""
    ) -> tuple[list[JournalEntry], int]:
        """The entries to read back, newest first: those of `kind` ('notes': the model's
        own words; 'harness': the harness's lines; '' or 'all': every entry; else a kind
        by its name, with or without 'agent.'), from `since_tick` on when one is given,
        the newest `count` of them. Returns them and how many older ones were left out."""
        key = " ".join(str(kind or "").lower().split())
        found = list(self.entries)
        if key in ("notes", "note", "my notes", "own", "mine"):
            found = [e for e in found if e.own]
        elif key in ("harness", "the harness", "lines"):
            found = [e for e in found if not e.own]
        elif key not in ("", "all", "every", "everything"):
            found = [e for e in found if e.kind in (key, f"agent.{key}")]
        if since_tick is not None:
            found = [e for e in found if e.tick >= int(since_tick)]
        left_out = 0
        if count is not None and count >= 0 and len(found) > count:
            left_out = len(found) - count
            found = found[len(found) - count :] if count else []
        return list(reversed(found)), left_out

    def lines(self) -> list[str]:
        """For `show the <station>'s journal`."""
        if not self.entries:
            return [f"The {self.station}'s journal is empty."]
        n = len(self.entries)
        head = f"The {self.station}'s journal ({n} {'entry' if n == 1 else 'entries'}):"
        return [head, *(f"  {e.line()}" for e in self.entries)]

    def save(self) -> list[dict[str, Any]]:
        return [e.to_dict() for e in self.entries]

    @classmethod
    def load(cls, station: str, saved: list[dict[str, Any]]) -> Journal:
        j = cls(station)
        for d in saved:
            j.entries.append(
                JournalEntry(
                    int(d["tick"]),
                    str(d["stamp"]),
                    str(d["kind"]),
                    str(d["text"]),
                    str(d.get("by") or ""),
                )
            )
        return j
