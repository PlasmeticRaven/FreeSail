"""Whose journal a station's note is written in again, by a replay of the stations' acts
(carried fault 148; `core.acts`).

A note's act names its journal by the station the journal was begun at ("captain"), and
every ship has one of each. That name alone found a journal on whatever ship had one, and
one ship's officer's notes went into another's.

**A save of this build** keeps with each note whose journal it is, as the game keeps them:
the person's, by the key of `World.person_journals` ("whose"), or a journal of nobody named,
by the ship it was begun aboard ("of") and its station. A replay writes it there.

**An older save** has neither, but it holds the journals themselves, each ship's by her
stations: the tick, the kind and the words of a note say which of them it is in
(`OldNotes`). Which journal of the replay that one is, is settled at its first note, by who
is aboard, and kept for the rest of the replay whoever goes where. A note in none of them
was somebody's whose journal the save did not keep; it is given to who acted nearest it, and
to no journal known to be another's. One that cannot be placed so is left out, and the
loader says how many were.
"""

from __future__ import annotations

import bisect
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
        self._acted = _acted(station_acts)
        # the save's journals, each with the names it is under: (the ship's id as an act has
        # it, the station's name)
        self.names: list[set[tuple[str, str]]] = []
        # the note's place in the acts -> its journal, for each note found in one
        self.which: dict[int, int] = {}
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
        """Each note given to the journal that holds it, each entry of a journal to one note.
        First those only one journal holds, which show the station each journal was begun at
        (the one its notes name); then the rest, to a journal begun at the note's station,
        the one of the station whose act the note was in where that is known."""
        begun: dict[int, str] = {}
        several = []
        for at, sig in notes:
            held = [n for n, journal in enumerate(journals) if sig in journal]
            if len(held) != 1:
                several.append((at, sig, held))
            elif journals[held[0]][sig] > 0:
                journals[held[0]][sig] -= 1
                self.which[at] = held[0]
                begun.setdefault(held[0], str(self._acts[at].get("station") or ""))
        for at, sig, held in several:
            act = self._acts[at]
            ship, station = str(act.get("ship") or ""), str(act.get("station") or "")
            left = [n for n in held if journals[n][sig] > 0 and begun.get(n, station) == station]
            if not left:
                continue
            closed_by = self._closed_by(at)
            n = min(
                left,
                key=lambda n: (
                    (ship, closed_by) not in self.names[n],
                    (ship, station) not in self.names[n],
                ),
            )
            journals[n][sig] -= 1
            self.which[at] = n
            begun.setdefault(n, station)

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

    def writer(self, entry: dict[str, Any], at: int) -> str:
        """The station nearest a note in the acts of those whose own name, or whose name at
        home, is the journal's: the next in that tick aboard that ship, else the nearest."""
        near = self._acted.get((str(entry.get("ship") or ""), str(entry.get("station") or "")))
        if not near:
            return ""
        i = bisect.bisect(near, (at, "", 0))
        after = near[i] if i < len(near) else None
        if after is not None and after[2] == int(entry.get("tick") or 0):
            return after[1]
        return min(near[max(0, i - 1) : i + 1], key=lambda n: abs(n[0] - at))[1]

    def journal(self, world: Any, entry: dict[str, Any], at: int) -> Any:
        station = str(entry.get("station") or "")
        settled = world_of(world).__dict__.setdefault("_note_books", {})
        which = self.which.get(at)
        if which in settled:
            return _by_key(world, settled[which], station)
        for journal in self._may_be(world, entry, at, which):
            key = journal_key(world, journal) if journal is not None else None
            if key is None or key in settled.values():
                continue
            if which is not None:
                settled[which] = key
            return journal
        return None

    def _may_be(self, world: Any, entry: dict[str, Any], at: int, which: int | None) -> Any:
        """The replay's journals a note may be in, the likeliest first."""
        from freesail.core import acts

        station, ship = str(entry.get("station") or ""), str(entry.get("ship") or "")
        names = self.names[which] if which is not None else set()
        agents = getattr(world, "agents", None) or {}
        aboard = {
            name: h.journal
            for name, h in agents.items()
            if getattr(getattr(h, "journal", None), "station", None) == station
        }
        # held under one of the save's names for it, aboard her or on its own ship
        yield from (j for name, j in aboard.items() if (ship, name) in names)
        homes = [
            (hull, name)
            for hid, name in sorted(names)
            if _visitor(name) is None and (hull := acts.hull_by_act_id(world, hid)) is not None
        ]
        for hull, name in homes:
            h = (getattr(hull, "agents", None) or {}).get(name)
            if getattr(getattr(h, "journal", None), "station", None) == station:
                yield h.journal
        # by the station whose act it was in, whatever name its person has by the save
        yield aboard.get(self._closed_by(at))
        writer = self.writer(entry, at)
        yield aboard.get(writer)
        # held by nobody in the replay
        yield from (journal_of(hull, name) for hull, name in homes)
        if which is None and not writer:
            yield from aboard.values()
        parts = _visitor(writer)
        if parts is None:
            yield journal_of(world, station)
        else:
            hid = acts.hull_id_named(world, parts[1])
            yield journal_of(acts.hull_by_act_id(world, hid), parts[0]) if hid is not None else None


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


def _acted(station_acts: list[dict[str, Any]]) -> dict[tuple[str, str], list[tuple[int, str, int]]]:
    """Where each station acted: by the ship and the name its journal may have, the places in
    the list, each with the station's own name and the tick."""
    from freesail.core import acts

    out: dict[tuple[str, str], list[tuple[int, str, int]]] = {}
    for k, a in enumerate(station_acts):
        if any(kind in a for kind in ("order", "line", "state", "seated")):
            name = str(a.get("station") or "")
            parts = acts.visitor_parts(name)
            key = (str(a.get("ship") or ""), parts[0] if parts else name)
            out.setdefault(key, []).append((k, name, int(a.get("tick") or 0)))
    return out
