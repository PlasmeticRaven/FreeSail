"""Whose journal a station's note is written in again, by a replay of the stations' acts
(carried fault 148; `core.acts`).

A note's act names its journal by the station the journal was begun at ("captain"), and
every ship has one of each. That name alone found a journal on whatever ship had one, and
one ship's officer's notes went into another's.

**A save of this build** keeps with each note whose journal it is, as the game keeps them:
the person's, by the key of `World.person_journals` ("whose"), or a journal of nobody named,
by the ship it was begun aboard ("of") and its station. A replay writes it there.

**An older save** has neither, and two things in it say whose a note was. It holds the
journals themselves, each ship's by her stations: words that one of them alone holds are in
that one. And the act a note was in: a station's act ends with its state, under the name and
the ship it had then (`OldNotes._closed_by`). A note written out of turn has no state after
it and the next act may be another's: the save's transcripts, which have the words each
station's model wrote and when, say whose it was. A note goes to who the act says, so long as
nothing in the save says otherwise: never into a journal known to be another's, nor into one
the save has whole and without it (one put there before that is known is taken out again).
Where whose it is cannot be known the note is left out, never given to who was nearest, and
the loader says how many were.
"""

from __future__ import annotations

import bisect
from collections import Counter
from itertools import islice
from typing import Any

from freesail.agents.journal import Journal, holders_journal
from freesail.world.hulls import world_of

DIRECTOR = "director"  # the log every station's prose stands in as well

__all__ = ["OldNotes", "journal_by_key", "journal_key", "journal_of_note"]

# (its person's key,) or (the ship's id as an act has it, the station)
Key = tuple[str, ...]


def journal_key(world: Any, journal: Any) -> Key | None:
    """What a journal of the game is known by in a save and in its replay; None for one from
    a checkpoint of before that no person is known by."""
    books = getattr(world_of(world), "person_journals", None) or {}
    for name, book in books.items():
        if book is journal:
            return (name,)
    if journal.hull is None:
        return None
    return (journal.hull, journal.station)


def journal_by_key(world: Any, key: Key, station: str) -> Any:
    """The journal of a key, begun where the replay has none yet; None for a ship it has
    not."""
    from freesail.agents.harness import harnesses_of
    from freesail.core import acts

    game = world_of(world)
    if len(key) == 1:
        books = getattr(game, "person_journals", None)
        if books is None:
            books = game.person_journals = {}
        if key[0] not in books:
            books[key[0]] = Journal(station, acts.hull_id_of(world))
        return books[key[0]]
    hull = acts.hull_by_act_id(world, key[0])
    if hull is None:
        return None
    # nobody's journal: its station may be a named man's by now, and the journal under its name
    # his (the lead's reader's first must); a harness that began it writes in it still
    persons = list((getattr(game, "person_journals", None) or {}).values())
    lying = hull.agent_journals.get(key[1])
    kept = [
        h.journal for _aboard, h in harnesses_of(game) if getattr(h, "journal", None) is not None
    ]
    for journal in [lying, *kept]:
        if journal is None or any(journal is book for book in persons):
            continue
        if (journal.hull, journal.station) == key:
            return journal
    if lying is not None and any(lying is book for book in persons):
        return None
    if key[1] not in hull.agent_journals:
        hull.agent_journals[key[1]] = Journal(key[1], key[0])
    return hull.agent_journals[key[1]]


def journal_of_note(world: Any, entry: dict[str, Any], old: OldNotes | None, at: int) -> Any:
    """The journal a note's act is written in again, `at` its place in the save's acts; None
    where whose it is cannot be known."""
    d, station = entry["note"], str(entry.get("station") or "")
    if d.get("whose"):
        return journal_by_key(world, (str(d["whose"]),), station)
    if d.get("of") is not None:
        return journal_by_key(world, (str(d["of"]), station), station)
    if old is None:
        return holders_journal(world, station)
    return old.journal(world, entry, at)


class OldNotes:
    """The notes of a save whose acts do not say whose journal each is in. Which of the
    save's journals each is in is found before the replay begins (`_dealt`)."""

    def __init__(self, data: dict[str, Any], station_acts: list[dict[str, Any]]):
        self._acts = station_acts
        self._told = _told(data)
        # the save's journals, each with the names it is under: (the ship's id as an act has
        # it, the station's name)
        self.names: list[set[tuple[str, str]]] = []
        # what each holds: two alike may be one person's, under two names
        self.holds: list[Counter[Any]] = []
        # whose acts the notes that its words alone place in it were in, by their places in
        # the acts: its writer's names as the game went, where `names` has those of its end
        self.wrote: dict[int, list[tuple[int, tuple[str, str]]]] = {}
        # the note's place in the acts -> its journal, for each note found in one
        self.which: dict[int, int] = {}
        # the places of the notes that may be in more journals than one
        self.unsure: set[int] = set()
        notes = [
            (at, _sig(a.get("tick"), a["note"]))
            for at, a in enumerate(station_acts)
            if "note" in a and "whose" not in a["note"] and "of" not in a["note"]
        ]
        if notes:
            self._journals(data, Counter(sig for _at, sig in notes))
            self._dealt(notes)
        # the names that at some time wrote in a journal the save has not, and so were not
        # always who the save has by them
        self.unsaved = {
            (str(self._acts[at].get("ship") or ""), self._closed_by(at))
            for at, _s in notes
            if at not in self.which and at not in self.unsure
        }

    def _journals(self, data: dict[str, Any], written: Counter[Any]) -> None:
        """What each of the save's journals holds. One journal is in the save under every
        name its person had, and two people's may hold the same words (two stood down in one
        tick): alike, they are one where the acts wrote any of their words once."""
        alike: dict[tuple[Any, ...], list[tuple[str, str]]] = {}
        ships = {"": str((data.get("ship_ref") or {}).get("name") or "").lower()}
        for ship, block in [("", data)] + [
            (str(b.get("id") or ""), b) for b in data.get("hulls") or []
        ]:
            ships[ship] = str(block.get("name") or ships.get(ship) or "").lower()
            for name, entries in (block.get("agent_journals") or {}).items():
                held = tuple(_sig(e.get("tick"), e) for e in entries)
                if held:
                    alike.setdefault(held, []).append((ship, str(name)))
        holds = {held: Counter(held) for held in alike}
        for held, names in alike.items():
            mine = [x for x in holds[held] if written[x]]
            if not mine or any(
                written[x] - sum(c[x] for h, c in holds.items() if h != held) <= holds[held][x]
                for x in mine
            ):
                groups = [set(names)]
            else:  # each apart, a visitor's with his own at home
                groups = []
                for ship, name in sorted(names, key=lambda n: _visitor(n[1]) is not None):
                    parts = _visitor(name)
                    home = next(
                        (
                            g
                            for g in groups
                            if parts is not None
                            and any(n == parts[0] and ships.get(h) == parts[1] for h, n in g)
                        ),
                        None,
                    )
                    if home is not None:
                        home.add((ship, name))
                    else:
                        groups.append({(ship, name)})
            for group in groups:
                self.names.append(group)
                self.holds.append(holds[held])

    def _dealt(self, notes: list[tuple[int, Any]]) -> None:
        """Each note given to the journal that holds it, each entry of a journal to one note.
        Words that one journal alone holds, as often as the acts wrote them, are that one's
        whoever acted next. Else (the same words in two, or written by one whose journal the
        save has not) a note of a known station's act is given to a journal under that
        writer's name at the time (`_then`) and to no other, and one of nobody's act to the only
        one there is."""
        journals = [Counter(held) for held in self.holds]
        written = Counter(sig for _at, sig in notes)
        begun: dict[int, str] = {}
        later = []
        rest = []
        for at, sig in notes:
            held = [n for n, journal in enumerate(self.holds) if sig in journal]
            if len(held) != 1 or written[sig] > self.holds[held[0]][sig]:
                rest.append((at, sig, held))
                continue
            journals[held[0]][sig] -= 1
            self.which[at] = held[0]
            begun.setdefault(held[0], str(self._acts[at].get("station") or ""))
            if closed_by := self._closed_by(at):
                ship = str(self._acts[at].get("ship") or "")
                self.wrote.setdefault(held[0], []).append((at, (ship, closed_by)))
        for at, sig, held in rest:
            closed_by = (str(self._acts[at].get("ship") or ""), self._closed_by(at))
            if closed_by[1]:
                held = [n for n in held if closed_by in self._then(n, at)]
            if len(held) != 1:
                later.append((at, sig, held))
            elif journals[held[0]][sig] > 0:
                journals[held[0]][sig] -= 1
                self.which[at] = held[0]
                begun.setdefault(held[0], str(self._acts[at].get("station") or ""))
        for at, sig, held in later:
            station = str(self._acts[at].get("station") or "")
            left = [
                n
                for n in held
                if journals[n][sig] > 0
                and (
                    begun[n] == station
                    if n in begun
                    else any((_visitor(m) or (m,))[0] == station for _ship, m in self.names[n])
                )
            ]
            if len(left) == 1:
                journals[left[0]][sig] -= 1
                self.which[at] = left[0]
                begun.setdefault(left[0], station)
            elif held:
                self.unsure.add(at)

    def _then(self, which: int, at: int) -> set[tuple[str, str]]:
        """The names a journal's writer may have had at a place in the acts: those of the
        last note before it and the first after it that are surely in that journal; where
        none is after it, those the save has."""
        wrote = self.wrote.get(which) or []
        i = bisect.bisect_left(wrote, (at, ("", "")))
        after = i + 1 if i < len(wrote) and wrote[i][0] == at else i
        then = {wrote[i - 1][1]} if i else set()
        return then | ({wrote[after][1]} if after < len(wrote) else self.names[which])

    def _closed_by(self, at: int) -> str:
        """The station whose act a note was in: the next that did anything else aboard that
        ship in that tick (an act ends with its station's state); "" for none. A note out of
        turn has no state after it, and the next to act may be another: where the save's
        transcripts have the note's words at that tick, it is one of theirs or nobody's."""
        note = self._acts[at]
        next_to_act = self._next_to_act(at)
        d, ship = note["note"], str(note.get("ship") or "")
        told = self._told.get((int(note.get("tick") or 0), _words(d.get("text"))))
        if not told or note.get("station") == DIRECTOR or (ship, next_to_act) in told:
            return next_to_act
        # a man is in the save under the name he has at its end: at home, or as a visitor
        base = {(s, (_visitor(name) or (name,))[0]) for s, name in told}
        if (_visitor(next_to_act) or (next_to_act,))[0] in {name for _s, name in base}:
            return next_to_act
        here = {name for s, name in told if s == ship}
        return here.pop() if len(told) == len(here) == 1 else ""

    def _next_to_act(self, at: int) -> str:
        note = self._acts[at]
        for a in islice(self._acts, at + 1, None):
            if a.get("tick") != note.get("tick"):
                break
            if "note" not in a and str(a.get("ship") or "") == str(note.get("ship") or ""):
                return str(a.get("station") or "")
        return ""

    def journal(self, world: Any, entry: dict[str, Any], at: int) -> Any:
        station = str(entry.get("station") or "")
        # the replay's journal each of the save's is, as far as it has come: the journal
        # itself, since the station it is under and whose it is may both change
        settled = world_of(world).__dict__.setdefault("_note_books", {})
        which = self.which.get(at)
        if which in settled:
            return settled[which]
        for journal in self._may_be(world, entry, at, which):
            if journal is None or journal.station != station:
                continue
            # another's: settled as one of the save's that is not this one, nor alike (one
            # person's under two names); each of those is whole, and a note in none of them
            # is in the journal of nobody they are
            if any(
                journal is book and (which is None or self.holds[n] != self.holds[which])
                for n, book in settled.items()
            ):
                continue
            if which is not None:
                settled[which] = journal
                self._taken_out(world, journal, which)
            else:
                placed = world_of(world).__dict__.setdefault("_notes_placed", [])
                placed.append((journal, _sig(entry.get("tick"), entry["note"])))
            return journal
        return None

    def _taken_out(self, world: Any, journal: Any, which: int) -> None:
        """A journal found to be one of the save's, which has it whole: a note given to it
        before by the act alone, and not in the save's, was another's (the lead's ruling of 22
        December 2026). It is taken out, and counted with those left out."""
        game = world_of(world).__dict__
        for book, sig in game.get("_notes_placed") or []:
            if book is not journal or sig in self.holds[which]:
                continue
            for n, e in enumerate(book.entries):
                if _sig(e.tick, {"kind": e.kind, "text": e.text, "by": e.by}) == sig:
                    del book.entries[n]
                    game["_notes_left"] = int(game.get("_notes_left") or 0) + 1
                    break

    def _may_be(self, world: Any, entry: dict[str, Any], at: int, which: int | None) -> Any:
        """The replay's journals a note may be in, the likeliest first: of who has a name its
        writer had at the time, who acted before any other; of who has one of the names the
        save has it by; of who acted all the same; and one held by nobody, under one of its
        names. A name that at some time wrote in a journal the save has not is tried after
        who acted. Of a note in none of the save's journals and in nobody's act, the one
        journal aboard begun at its station."""
        from freesail.core import acts

        station, ship = str(entry.get("station") or ""), str(entry.get("ship") or "")
        closed_by = self._closed_by(at)
        names = self.names[which] if which is not None else set()
        then = self._then(which, at) if which is not None else set()
        ordered = sorted(
            names | then, key=lambda n: (n not in then, n != (ship, closed_by), n[0] != ship, n)
        )
        if closed_by:
            ordered.append((ship, closed_by))
        ordered.sort(key=lambda n: n != (ship, closed_by) and n in self.unsaved)
        for hid, name in ordered:
            journal = _held_by(world, hid, name, station)
            if journal is not None and _anothers_now(world, hid, name, journal):
                return  # two people at one station, and nothing says which of them wrote
            yield journal
        for hid, name in sorted(names, key=lambda n: (n[0] != ship, n)):
            hull = acts.hull_by_act_id(world, hid)
            if hull is not None and _visitor(name) is None:
                yield holders_journal(hull, name)
        if which is None and not closed_by and at not in self.unsure:
            aboard = {
                id(j): j
                for h in (getattr(world, "agents", None) or {}).values()
                if (j := getattr(h, "journal", None)) is not None and j.station == station
            }
            if len(aboard) < 2:
                yield next(iter(aboard.values()), None) or holders_journal(world, station)


def _anothers_now(world: Any, ship: str, name: str, journal: Any) -> bool:
    """Whether another was seated at the station in play whom the replay had no place for,
    the first being still there, and the station is his by the binding, where nothing is
    settled yet of the journal the first writes in. A station only bound to another, its
    harness going on, writes where it wrote."""
    from freesail.core import acts

    game = world_of(world).__dict__
    if (ship, name) not in (game.get("_seated_over") or ()):
        return False
    if any(journal is book for book in (game.get("_note_books") or {}).values()):
        return False
    stations = getattr(acts.hull_by_act_id(world, ship), "stations", None)
    holder = stations.holder(name) if stations is not None else None
    return holder is not None and journal.person is not None and holder is not journal.person


def _held_by(world: Any, ship: str, name: str, station: str) -> Any:
    """The journal, begun at `station`, of who has a station's name aboard a ship in the
    replay: aboard her, or gone from her to another; a visitor's at his home, where the
    replay never brought him; or the one that lies under the name with nobody there."""
    from freesail.agents.harness import harnesses_of
    from freesail.core import acts

    hull = acts.hull_by_act_id(world, ship)
    found = []
    if hull is not None:
        found.append((getattr(hull, "agents", None) or {}).get(name))
        found += [
            h
            for _aboard, h in harnesses_of(world_of(world))
            if (home := getattr(h, "_home", None)) is not None
            and home[1].name == name
            and acts.hull_by_act_id(world, _act_ship(home[0])) is hull
        ]
    for h in found:
        journal = getattr(h, "journal", None)
        if journal is not None and journal.station == station:
            return journal
    parts = _visitor(name)
    if parts is not None:
        home_ship = acts.hull_id_named(world, parts[1])
        return _held_by(world, home_ship, parts[0], station) if home_ship is not None else None
    if hull is not None:
        journal = (hull.__dict__.get("agent_journals") or {}).get(name)
        if journal is None and name == station:
            journal = holders_journal(hull, station)
        if journal is not None and journal.station == station:
            return journal
    return None


def _act_ship(hull_id: Any) -> str:
    """A hull's id as an act has it ("" the game's first)."""
    from freesail.world.ships import PLAYER_ID

    return "" if str(hull_id) == PLAYER_ID else str(hull_id)


def _visitor(name: str) -> tuple[str, str, str] | None:
    from freesail.core import acts

    return acts.visitor_parts(name)


def _words(text: Any) -> str:
    return " ".join(str(text or "").split())  # as a journal keeps them


def _told(data: dict[str, Any]) -> dict[tuple[int, str], set[tuple[str, str]]]:
    """Who wrote what, by the save's transcripts: a note's tick and words, and the stations
    (the ship's id as an act has it, the name) whose replies or doors have them."""
    out: dict[tuple[int, str], set[tuple[str, str]]] = {}
    for ship, block in [("", data)] + [
        (str(b.get("id") or ""), b) for b in data.get("hulls") or []
    ]:
        for record in block.get("agents") or []:
            name = str((record.get("station") or {}).get("name") or "")
            for e in record.get("transcript") or []:
                reply = e.get("reply") or {}
                said = [reply.get("text")]
                said += [
                    (c.get("args") or {}).get("note")
                    for c in reply.get("calls") or []
                    if c.get("name") == "journal"
                ]
                said += [e.get("reason")] if e.get("door") == "journal" else []
                for text in filter(None, map(_words, said)):
                    out.setdefault((int(e.get("tick") or 0), text), set()).add((ship, name))
    return out


def _sig(tick: Any, e: dict[str, Any]) -> tuple[Any, ...]:
    return (
        int(tick or 0),
        str(e.get("kind") or ""),
        str(e.get("text") or ""),
        str(e.get("by") or ""),
    )
