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
    """The notes of a save whose acts do not say whose journal each is in."""

    def __init__(self, data: dict[str, Any], station_acts: list[dict[str, Any]]):
        # each journal of the save, by what it holds: one journal is under every name its
        # person had, with the names it is under, (the ship's id as an act has it, the name)
        self.names: list[set[tuple[str, str]]] = []
        self._in: dict[tuple[Any, ...], list[int]] = {}
        seen: dict[tuple[Any, ...], int] = {}
        for ship, block in [("", data)] + [
            (str(b.get("id") or ""), b) for b in data.get("hulls") or []
        ]:
            for name, entries in (block.get("agent_journals") or {}).items():
                held = tuple(_sig(e.get("tick"), e) for e in entries)
                if not held:
                    continue
                if held not in seen:
                    seen[held] = len(self.names)
                    self.names.append(set())
                    for sig in held:
                        self._in.setdefault(sig, []).append(seen[held])
                self.names[seen[held]].add((ship, str(name)))
        self._acted = _acted(station_acts)

    def writer(self, entry: dict[str, Any], at: int) -> str:
        """The station that wrote a note, by the acts about it: of those whose own name, or
        whose name at home, is the journal's, the one that acts next in that tick aboard that
        ship (a station's act ends with its state), else the nearest."""
        near = self._acted.get((str(entry.get("ship") or ""), str(entry.get("station") or "")))
        if not near:
            return ""
        i = bisect.bisect(near, (at, "", 0))
        after = near[i] if i < len(near) else None
        if after is not None and after[2] == int(entry.get("tick") or 0):
            return after[1]
        return min(near[max(0, i - 1) : i + 1], key=lambda n: abs(n[0] - at))[1]

    def journal(self, world: Any, entry: dict[str, Any], at: int) -> Any:
        station, ship = str(entry.get("station") or ""), str(entry.get("ship") or "")
        writer = self.writer(entry, at)
        settled = world_of(world).__dict__.setdefault("_note_books", {})
        held = self._in.get(_sig(entry.get("tick"), entry["note"])) or []
        if len(held) > 1:  # the same words at the same tick in two journals
            held = [n for n in held if (ship, writer) in self.names[n]] or held
        which = held[0] if held else None
        if which in settled:
            return _by_key(world, settled[which], station)
        for journal in self._may_be(world, ship, station, writer, which):
            key = journal_key(world, journal) if journal is not None else None
            if key is None or key in settled.values():
                continue
            if which is not None:
                settled[which] = key
            return journal
        return None

    def _may_be(self, world: Any, ship: str, station: str, writer: str, which: int | None) -> Any:
        """The replay's journals a note may be in, the likeliest first."""
        from freesail.core import acts

        names = self.names[which] if which is not None else set()
        agents = getattr(world, "agents", None) or {}
        aboard = [
            (name, h.journal)
            for name, h in agents.items()
            if getattr(getattr(h, "journal", None), "station", None) == station
        ]
        # who is aboard, his journal begun at that station: under a name the save's is under,
        # then the one who acted, then any
        yield from (j for name, j in aboard if (ship, name) in names)
        yield from (j for name, j in aboard if name == writer)
        if which is not None or not writer:
            yield from (j for _name, j in aboard)
        # nobody aboard: by the save's own names for it, each on her own ship
        for hid, name in sorted(names):
            hull = acts.hull_by_act_id(world, hid)
            if hull is not None and acts.visitor_parts(name) is None:
                yield journal_of(hull, name)
        parts = acts.visitor_parts(writer)
        if parts is not None:
            hid = acts.hull_id_named(world, parts[1])
            yield journal_of(acts.hull_by_act_id(world, hid), parts[0]) if hid is not None else None
        else:
            yield journal_of(world, station)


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
