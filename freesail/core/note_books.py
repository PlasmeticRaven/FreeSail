"""Whose journal a station's note is written in again, by a replay of the stations' acts
(carried fault 148; `core.acts`).

A note's act names its journal by the station the journal was begun at ("captain"), and
every ship has one of each. That name alone found a journal on whatever ship had one, and
one ship's officer's notes went into another's.

**A save of this build** keeps with each note whose journal it is, as the game keeps them:
the person's, by the key of `World.person_journals` ("whose"), or a journal of nobody named,
by the ship it was begun aboard ("of") and its station. A replay writes it there.

**An older save** has neither. The act a note was in says it: a station's act ends with
its state, under the name and the ship it had then (`OldNotes._closed_by`), and the journal
is that station's, aboard, at home or away. Where the replay has not that station, the save
says it: it holds the journals themselves, each ship's by her stations, and the tick, the
kind and the words of a note say which of them it is in, so long as that journal has the
station's name. Where neither says it the note is left out, never given to who was nearest,
and the loader says how many were.
"""

from __future__ import annotations

from collections import Counter
from itertools import islice
from typing import Any

from freesail.agents.journal import Journal, journal_of
from freesail.world.hulls import world_of

__all__ = ["OldNotes", "journal_key", "journal_of_note"]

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


def _by_key(world: Any, key: Key, station: str) -> Any:
    """The journal of a key, begun where the replay has none yet; None for a ship it has
    not."""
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
    if key[1] not in hull.agent_journals:
        hull.agent_journals[key[1]] = Journal(key[1], key[0])
    return hull.agent_journals[key[1]]


def journal_of_note(world: Any, entry: dict[str, Any], old: OldNotes | None, at: int) -> Any:
    """The journal a note's act is written in again, `at` its place in the save's acts; None
    where whose it is cannot be known."""
    d, station = entry["note"], str(entry.get("station") or "")
    if d.get("whose"):
        return _by_key(world, (str(d["whose"]),), station)
    if d.get("of") is not None:
        return _by_key(world, (str(d["of"]), station), station)
    if old is None:
        return journal_of(world, station)
    return old.journal(world, entry, at)


class OldNotes:
    """The notes of a save whose acts do not say whose journal each is in. Which of the
    save's journals each is in is found before the replay begins (`_dealt`)."""

    def __init__(self, data: dict[str, Any], station_acts: list[dict[str, Any]]):
        self._acts = station_acts
        # the save's journals, each with the names it is under: (the ship's id as an act has
        # it, the station's name)
        self.names: list[set[tuple[str, str]]] = []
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
            self._dealt(notes, self._journals(data, Counter(sig for _at, sig in notes)))

    def _journals(self, data: dict[str, Any], written: Counter[Any]) -> list[Counter[Any]]:
        """What each of the save's journals holds. One journal is in the save under every
        name its person had, and two people's may hold the same words (two stood down in one
        tick): alike, they are one where the acts wrote their words once."""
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
        out: list[Counter[Any]] = []
        for held, names in alike.items():
            sig = next((x for x in held if written[x]), None)
            others = sum(c[sig] for h, c in holds.items() if h != held) if sig else 0
            if sig is None or written[sig] - others <= holds[held][sig]:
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
                out.append(Counter(held))
        return out

    def _dealt(self, notes: list[tuple[int, Any]], journals: list[Counter[Any]]) -> None:
        """Each note given to the journal that holds it, each entry of a journal to one note:
        of a known station's act, to a journal under that station's name and to no other (the
        same words may stand in another's); else to the only one that holds it, or the only
        one begun at the note's station."""
        begun: dict[int, str] = {}
        later = []
        for at, sig in notes:
            closed_by = (str(self._acts[at].get("ship") or ""), self._closed_by(at))
            held = [n for n, journal in enumerate(journals) if sig in journal]
            if closed_by[1]:
                held = [n for n in held if closed_by in self.names[n]]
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

    def _closed_by(self, at: int) -> str:
        """The station whose act a note was in: the next that did anything else aboard that
        ship in that tick (an act ends with its station's state); "" for none."""
        note = self._acts[at]
        for a in islice(self._acts, at + 1, None):
            if a.get("tick") != note.get("tick"):
                break
            if "note" not in a and str(a.get("ship") or "") == str(note.get("ship") or ""):
                return str(a.get("station") or "")
        return ""

    def journal(self, world: Any, entry: dict[str, Any], at: int) -> Any:
        station, ship = str(entry.get("station") or ""), str(entry.get("ship") or "")
        # whose journal each is, as far as the replay has come: by the save's journal, and by
        # the writer (the ship and the name of the station whose act closed the note)
        settled = world_of(world).__dict__.setdefault("_note_books", {})
        which, closed_by = self.which.get(at), self._closed_by(at)
        if which in settled:
            return _by_key(world, settled[which], station)
        if closed_by:
            journal = _held_by(world, ship, closed_by, station)
            if journal is not None:
                key = journal_key(world, journal)
                if key is not None:
                    settled[(ship, closed_by) if which is None else which] = key
                return journal
        if which is None and (closed_by or at in self.unsure):
            return None
        for journal in self._may_be(world, ship, station, which):
            key = journal_key(world, journal) if journal is not None else None
            if key is None or key in settled.values():
                continue
            if which is not None:
                settled[which] = key
            return journal
        return None

    def _may_be(self, world: Any, ship: str, station: str, which: int | None) -> Any:
        """The replay's journals a note may be in whose writer it has not, the likeliest
        first: under one of the names the save has that journal by; and of a note in none of
        them and in nobody's act, the one journal aboard that was begun at its station."""
        from freesail.core import acts

        if which is None:
            aboard = {
                id(j): j
                for h in (getattr(world, "agents", None) or {}).values()
                if (j := getattr(h, "journal", None)) is not None and j.station == station
            }
            if len(aboard) < 2:
                yield next(iter(aboard.values()), None) or journal_of(world, station)
            return
        names = sorted(self.names[which], key=lambda n: (n[0] != ship, n))
        for hid, name in names:
            yield _held_by(world, hid, name, station)
        for hid, name in names:  # held by nobody in the replay
            hull = acts.hull_by_act_id(world, hid)
            if hull is not None and _visitor(name) is None:
                yield journal_of(hull, name)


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
            journal = journal_of(hull, station)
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


def _sig(tick: Any, e: dict[str, Any]) -> tuple[Any, ...]:
    return (
        int(tick or 0),
        str(e.get("kind") or ""),
        str(e.get("text") or ""),
        str(e.get("by") or ""),
    )
