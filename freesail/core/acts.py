"""A station's acts as inputs (spec M6 §14; decision 36's replay on any build; package 42,
item 3).

Until this package a station's part of a game was replayed from its transcript: its
recorded replies were handed back wherever the replaying build's sampling opened a turn,
so a build that samples otherwise (another wake, another glass, another fold) replays
another game. Now **everything a station puts into the World is journaled at its tick as
an input**, as the driver's lines are, and a replay applies it there whatever the build's
sampling would have asked: the transcript is the record, and no longer the replay's
source.

**What is journaled** (`World.station_acts`; the save's `station_acts`). While a station's
harness acts (its seating, its turn on a tick or an order, a reply delivered, an act from
a door; the entry points carry `frame`), each thing it does to the World is an entry with
the tick and the count of inputs before it (`after_inputs`), in order:

- `seated`: the station taken, its definition and the harness's whole state; a replay
  builds the station here;
- `order`: an order the station gave (`World.submit` with the station's actor, the words
  the log says it in): given again, so that the ship, the book and every station under it
  carry it out again; what it writes into the log is written by giving it, and is not
  journaled apart;
- `line`: a line of the station's in the log (its words, a refusal, a stand-by, a nudge,
  a pause, the deck given back, a leaving), written again as it was;
- `note`: an entry in the station's journal, written again;
- `state`: what changed of the station's state (its agent's counters and the deck, its
  stand-by, its grants, who sits there), set again, before each order the station gives
  and at the end of each act, so that what the player's own orders find of it (the
  deck, a stand-by, a pause) is what they found in play.

A line the World writes of itself, a driver's line and the player's orders are inputs or
consequences of inputs as before, and are not journaled here. An order given inside an
order (the captain's station telling the officer he has the deck) is the outer order's.

**The replay's rule** (`core.replay.replay`): a save whose every station's acts are inputs
(`agents[i].acts`) and which another build wrote is replayed by its acts, each at its tick
after as many inputs as came before it in play; the harness is driven by them (`driven`:
it samples nothing and asks no model) until the replay ends, when it takes up the game
from where it stands, its conversation beginning at its brief when a door takes it over.
A save of this build is replayed from its transcript as it always was, which rebuilds the
station's conversation too (and the REPL's turn mode depends on it); both roads give the
same log (`tests/test_replay.py`). A save from before this package has no acts and
replays as before: from its checkpoint, or on the build that wrote it.

**Anything else a station changes in the World** must come through an order, a line, its
journal or its state, or journal its own entry (`record(world, station, kind, payload)`
with an applier registered in `APPLIERS`); a tool that wrote the World some other way
would replay by its acts without it.
"""

from __future__ import annotations

import contextlib
import dataclasses
import functools
import importlib
import re
from collections.abc import Callable
from typing import Any

__all__ = [
    "APPLIERS",
    "HARNESS_FIELDS",
    "capturing",
    "frame",
    "give",
    "line",
    "note",
    "order",
    "record",
    "saved",
]

# The harness's own fields that are its state beside the agent's (`AgentState`): who sits
# at the station and through which door, what the save says of the seating, the deck held
# while paused, a stand-down the captain ordered and not yet carried out.
HARNESS_FIELDS: tuple[str, ...] = (
    "model_name",
    "door",
    "first_model_name",
    "first_door",
    "budget_tokens",
    "reserve_tokens",
    "stand_by_ends_turn",
    "_deck_was",
    "_stand_down_requested",
    "_start_after_orders",
    "_start_after_inputs",
)

# The agent's fields that are not state to set (the station it serves is the harness's).
SKIPPED = ("station",)


class _Frame:
    __slots__ = ("capture", "station")

    def __init__(self, station: str, capture: bool):
        self.station = station
        self.capture = capture


def _frames(world: Any) -> list[_Frame] | None:
    return getattr(world, "_acts_frames", None)


def capturing(world: Any) -> bool:
    """Whether a station is acting now and what it writes is to be journaled."""
    f = _frames(world)
    return bool(f) and f[-1].capture


def acting_station(world: Any) -> str:
    """The station acting now ("" when none is)."""
    f = _frames(world)
    return f[-1].station if f else ""


def hull_id_of(world: Any) -> str:
    """The hull a station acts on, by id: "" for the followed hull (the player's ship), so
    that every entry of hers reads as it did; another hull's id for a station on her
    (package 84, step 8: the hull on each input and act)."""
    from freesail.world.ships import PLAYER_ID

    hull = getattr(world, "own", None)
    hid = str(getattr(hull, "id", "") or "")
    return "" if not hid or hid == PLAYER_ID else hid


def target_of(world: Any, entry: dict[str, Any]) -> Any:
    """The world an entry is given to again: the hull it names (`ship`), made in the far
    shape by `crews.station_world` when the replay has not made her yet (a seat made her
    so in play), else the World itself (the followed hull)."""
    ship = str(entry.get("ship") or "")
    if not ship:
        return world
    hulls = getattr(world, "hulls", None) or {}
    hull = hulls.get(ship)
    if hull is not None:
        return hull
    from freesail.world.crews import station_world

    return station_world(world, ship)[1]


def act_target_of(world: Any, entry: dict[str, Any]) -> Any:
    """The world an act is given to again (`give`): as `target_of`, but an act keyed "" is
    the game's first hull's (`hull_id_of`; package 60), not the followed hull's as an input's is
    (`World.submit` names a hull only when she is not followed), so it is given to her by
    her own handle when another hull is current or followed (package 97: under `follow` it
    landed on the followed hull); the World itself otherwise, as in every recorded passage."""
    if not str(entry.get("ship") or ""):
        # the game's first hull (package 60: "" is `PLAYER_ID`'s, the first hull's for the
        # whole game, whichever ship is the player's; the same hull in every save before)
        first = (getattr(world, "__dict__", None) or {}).get("_own")
        if first is not None and getattr(world, "own", None) is not first:
            return first
    return target_of(world, entry)


def _entry(world: Any, station: str, kind: str, payload: Any) -> None:
    entry = {
        "tick": world.clock.tick,
        "after_inputs": len(world.inputs),
        "station": station,
        kind: payload,
    }
    hid = hull_id_of(world)
    if hid:
        entry["ship"] = hid
    world.station_acts.append(entry)


@contextlib.contextmanager
def aside(world: Any) -> Any:
    """What is written meanwhile is an input's or the World's own, not a station's act
    (a binding's line, package 41's; a harness's entry point inside it journals its own)."""
    frames = _frames(world)
    if frames is None:
        yield
        return
    frames.append(_Frame(frames[-1].station if frames else "", False))
    try:
        yield
    finally:
        frames.pop()


def record(world: Any, station: str, kind: str, payload: Any) -> None:
    """An act of a kind the appliers know, journaled while a station acts (for a tool
    that changes the World by a road of its own; `APPLIERS`)."""
    if capturing(world):
        _entry(world, station, kind, payload)


# ---------------------------------------------------------------------------
# The hooks the World and the journal call
# ---------------------------------------------------------------------------


def line(world: Any, event: Any) -> None:
    """A line the World logged: journaled when a station is acting and the line is not a
    driver's (which is an input of its own)."""
    if not capturing(world) or event.actor == "driver":
        return
    _entry(
        world,
        _frames(world)[-1].station,  # type: ignore[index]
        "line",
        {
            "severity": event.severity.value,
            "kind": event.kind,
            "text": event.text,
            "actor": event.actor,
            "subject": event.subject,
            "data": encode(dict(event.data or {})),
        },
    )


def order(world: Any, text: str, actor: str, said: str | None, routine: bool) -> Any:
    """An order a station gives, journaled and then given; what it writes is its own."""
    frames = _frames(world)
    assert frames is not None
    _sync(world)  # the stations' state as it stands when the order is given
    _entry(
        world,
        frames[-1].station,
        "order",
        {"order": text, "actor": actor, "said": said, "routine": bool(routine)},
    )
    frames.append(_Frame(frames[-1].station, False))
    try:
        return world.submit(text, actor=actor, said=said, routine=routine)
    finally:
        frames.pop()


def with_its_person(h: Any) -> None:
    """A station's move to the ship its person is in, made as it is taken again
    (`movement.station_with_its_person`): an act of its own, which a replay makes again. What it
    writes is the move's, and not journaled besides."""
    from freesail.world.movement import station_with_its_person

    was, name = h.world, h.station.name
    with aside(was):
        moved = station_with_its_person(h)
    if moved:
        record(was, name, "with_its_person", True)


def seat_at(world: Any, station: str) -> Any:
    """The seat an act was written for: the one at the station, else the one that was let go under
    that name in this ship and has gone from her with its man since. In an older build it stayed
    where it was, and whoever was seated there next left under that name, for good it may be (the
    journals' reader on f8be637e; nudge 529). None for none."""
    from freesail.agents.harness import harnesses_of, hull_id_of

    here = (getattr(world, "agents", None) or {}).get(station)
    if here is not None:
        return here
    at = (hull_id_of(world), station)
    return next((h for _hull, h in harnesses_of(world) if h._let_go_at == at), None)


def note(world: Any, station: str, entry: Any) -> None:
    """An entry in a station's journal, journaled when a station is acting."""
    if capturing(world):
        _entry(world, station, "note", {"kind": entry.kind, "text": entry.text, "by": entry.by})


# ---------------------------------------------------------------------------
# The entry points of a harness
# ---------------------------------------------------------------------------


def frame(fn: Callable[..., Any]) -> Callable[..., Any]:
    """A harness's entry point: driven by a replay of its acts it does nothing; else what
    it does to the World while it runs is journaled (the module docstring)."""

    @functools.wraps(fn)
    def acting(self: Any, *args: Any, **kwargs: Any) -> Any:
        if self.driven:
            return None
        if self._waits_as and fn.__name__ == "start":
            self._take_its_turn()  # at its station, before its first act is written there
        world = self.world
        frames = _frames(world)
        if frames is None or self.conversation or world.agents.get(self.station.name) is not self:
            return fn(self, *args, **kwargs)
        frames.append(_Frame(self.station.name, True))
        try:
            if self._acts_last is None:
                _seated(world, self)
            return fn(self, *args, **kwargs)
        finally:
            frames.pop()
            if not frames and world.station_acts is not None:
                # at the end of the outermost act (the state is journaled before each
                # order besides, which is all an act in the middle could have read)
                _sync(world)
                if self.world is not world:
                    _sync(self.world)  # it went to another hull meanwhile

    return acting


def _seated(world: Any, h: Any) -> None:
    """The station's first act: its definition and its whole state, from which a replay
    builds it. Its acts are whole from here when it had not yet started (a station taken
    in this build); a station that comes from an earlier build's checkpoint has acts
    before this point that are in no list, and its save says so."""
    state = state_of(h)
    h._acts_complete = not h.started
    h._acts_last = state
    _entry(
        world,
        h.station.name,
        "seated",
        {
            "station": h.station.save(),
            "session_kind": h.agent.session_kind,
            "door_note": h.door_note,
            "state": encode(state),
        },
    )


def _held(world: Any) -> list[tuple[str, Any, str]]:
    """What has a state to journal: each recorded station's harness ("state"), and the
    player's seat at a lesser station ("seat_state", package 41), whose state a station's
    act may change (a say heard at the seat, a station's answer to his question)."""
    out = [
        (name, h, "state")
        for name, h in list((getattr(world, "agents", None) or {}).items())
        if getattr(h, "_acts_last", None) is not None
    ]
    seat = getattr(world, "player_seat", None)
    if seat is not None and getattr(world, "station_acts", None) is not None:
        out.append((seat.station.name, seat, "seat_state"))
    return out


def _sync(world: Any) -> None:
    """Each recorded station's state where it changed since it was last journaled."""
    for name, h, kind in _held(world):
        last = getattr(h, "_acts_last", None) or {}
        now = state_of(h)
        changed = {k: v for k, v in now.items() if last.get(k, _MISSING) != v}
        if changed:
            h._acts_last = now
            _entry(world, name, kind, encode(changed))


def saved(world: Any) -> list[dict[str, Any]]:
    """The acts as a save holds them: the list, and each station's state where it changed
    since it was last journaled (a save written in the middle of an act, as a stand-down's
    is, holds the state it saves), without journaling them twice. Every ship's stations: one
    that left a consort was in no act of the save made at its leaving, and a load by the acts
    had it at her watch again, and one that had left for good barred from nothing (carried
    fault 300)."""
    out = [dict(e) for e in (getattr(world, "station_acts", None) or [])]
    for hull in list((getattr(world, "hulls", None) or {}).values()) or [world]:
        ship = hull_id_of(hull)
        for name, h, kind in _held(hull):
            last = getattr(h, "_acts_last", None) or {}
            now = state_of(h)
            changed = {k: v for k, v in now.items() if last.get(k, _MISSING) != v}
            if changed:
                entry = {
                    "tick": world.clock.tick,
                    "after_inputs": len(world.inputs),
                    "station": name,
                    kind: encode(changed),
                }
                out.append(entry | ({"ship": ship} if ship else {}))  # as `_entry` names her
    return out


_MISSING = object()


def state_of(h: Any) -> dict[str, Any]:
    """A harness's state as journaled: its agent's fields and its own (`HARNESS_FIELDS`),
    the lists and the dictionaries copied."""
    out: dict[str, Any] = {}
    for k, v in vars(h.agent).items():
        if k not in SKIPPED:
            out[f"agent.{k}"] = _copy(v)
    for k in HARNESS_FIELDS:
        if hasattr(h, k):  # the player's seat has some of them only
            out[k] = _copy(getattr(h, k))
    return out


def _copy(v: Any) -> Any:
    if isinstance(v, list):
        return [_copy(x) for x in v]
    if isinstance(v, dict):
        return {k: _copy(x) for k, x in v.items()}
    return v


def apply_state(h: Any, encoded: dict[str, Any]) -> None:
    """A journaled state set on a harness, and the rules-based captain told of it.

    A station driven by its acts (package 138, its second pass): an act journals what
    changed since the station's last journaled state, and what the replay's own world did to
    the station between two acts outside any act (his needs' words to him, his falling
    asleep where he stood) was in play done, and undone or read by a sample, between the
    same two acts. So his state is set back to the last journaled before an act's change is
    laid over it: his state after each act is the play's `state_of` at it. And where it
    takes him out of his sleep, his needs wake him as the play's `_resume_from_stand_by`
    did, so that he grows tired again and falls asleep where he did; what the waking tells
    him was told in play to a sample before the act."""
    driven = bool(getattr(h, "driven", False))
    seatings = getattr(getattr(h, "agent", None), "seatings", 0)
    asleep = _asleep(h)
    journaled = (getattr(h, "__dict__", None) or {}).get("_journaled") if driven else None
    if journaled is not None:
        _set(h, decode(journaled))
    _set(h, decode(encoded))
    if driven:
        h.__dict__["_journaled"] = {**(journaled or {}), **encoded}
        _leave_ended(h, encoded, seatings)
    sync = getattr(h, "_sync_captain", None)
    if callable(sync):
        sync()
    if asleep and driven and not _asleep(h):
        person_and_needs = getattr(h, "_person_and_needs", None)
        person, keeper = person_and_needs() if callable(person_and_needs) else (None, None)
        if person is not None and keeper is not None:
            notices = list(h.agent.notices)
            keeper.wake(person, h, "")
            h.agent.notices[:] = notices


def _leave_ended(h: Any, encoded: dict[str, Any], seatings: int) -> None:
    """The leave of a station that was left, or taken by another, in an act of a build that kept it
    otherwise: ended here as there (`AgentState.end_leave`)."""
    if "agent.leaves" in encoded:
        return
    left = encoded.get("agent.state") == "released"
    if left or getattr(h.agent, "seatings", 0) != seatings:
        h.agent.end_leave()


# The captain's leave as a build from before `world.leave` kept it. He gives it again in a replay,
# by the orders that gave it, and what stood is worked out from them; the old list laid over it
# had an order he took back stand again
_THE_OLD_LEAVE = ("agent.grants", "agent.allowances")


def _set(h: Any, state: dict[str, Any]) -> None:
    for k, v in state.items():
        if k in _THE_OLD_LEAVE:
            continue
        if k.startswith("agent."):
            setattr(h.agent, k.removeprefix("agent."), v)
        else:
            setattr(h, k, v)


def _asleep(h: Any) -> bool:
    """Whether a harness's station stands by asleep, below or where he stood."""
    from freesail.agents.harness import ASLEEP_BELOW, ASLEEP_WHERE

    stand_by = getattr(getattr(h, "agent", None), "stand_by", None)
    return stand_by is not None and getattr(stand_by, "words", None) in (ASLEEP_BELOW, ASLEEP_WHERE)


# ---------------------------------------------------------------------------
# A replay's giving
# ---------------------------------------------------------------------------


def give(world: Any, entry: dict[str, Any], build: Callable[[Any, dict[str, Any]], Any]) -> None:
    """One act again, as the replay reaches it. `build(world, seated)` makes a station from
    its `seated` entry on the world the act names (`harness.driven_station`)."""
    station = str(entry.get("station") or "")
    world = act_target_of(world, entry)  # the hull the act is hers (package 84, step 8)
    if "seated" in entry:
        h = world.agents.get(station)
        if h is None:
            h = build(world, entry["seated"])
        apply_state(h, entry["seated"]["state"])
        return
    if "line" in entry:
        d = entry["line"]
        world.record(
            d["severity"],
            d["kind"],
            d["text"],
            actor=d["actor"],
            subject=d.get("subject"),
            data=decode(d.get("data") or {}),
        )
        if d["kind"] == "agent.said":
            _answer_heard(world, decode(d.get("data") or {}), d["text"])
        return
    if "order" in entry:
        d = entry["order"]
        world.submit(d["order"], actor=d["actor"], said=d.get("said"), routine=d.get("routine"))
        return
    if "note" in entry:
        from freesail.agents.journal import journal_of

        d = entry["note"]
        agents = getattr(world, "agents", None) or {}
        journal = None
        if station not in agents:
            # a visitor's note (package 82: his harness at another station of the hull he
            # visits, his journal his own, by the name of his first station; package 138,
            # its second pass): written in his journal, as in play, and not in the journal
            # of whoever holds a station of that name aboard her
            journal = next(
                (
                    h.journal
                    for h in agents.values()
                    if getattr(getattr(h, "journal", None), "station", None) == station
                ),
                None,
            )
        if journal is None:
            seat = None if station in agents else seat_at(world, station)
            journal = journal_of(world, station) if seat is None else seat.journal
        journal.append(world, d["text"], kind=d["kind"], by=d.get("by") or "")
        return
    if "state" in entry:
        h = seat_at(world, station)
        if h is not None:
            apply_state(h, entry["state"])
        return
    if "seat_state" in entry:
        seat = getattr(world, "player_seat", None)
        if seat is not None and seat.station.name == station:
            apply_state(seat, entry["seat_state"])
        return
    for kind, applier in APPLIERS.items():
        if kind in entry:
            applier(world, station, entry[kind])
            return


def _with_its_person(world: Any, station: str, payload: Any) -> None:
    """The station's move to its person's ship as it was taken again (`with_its_person`)."""
    from freesail.world.movement import station_with_its_person

    h = (getattr(world, "agents", None) or {}).get(station)
    if h is not None:
        station_with_its_person(h)


def _answer_heard(world: Any, data: dict[str, Any], text: str) -> None:
    """The captain's answer to what a station asked is his word to it like any other
    (`harness.deliver_answer`), heard in the replay where the line of it stands: a save of a build
    that kept no leave of it has none in its acts, and one taken back in an answer stood (the load's
    reader on 535fc8af, nudge 528). One of this build has it in that station's own acts besides."""
    from freesail.agents.agent import CAPTAIN
    from freesail.agents.harness import holder_of
    from freesail.world import reports

    asker = str(data.get("to") or "")
    if data.get("station") != CAPTAIN or not data.get("question") or not asker:
        return
    held = holder_of(world, asker)
    if held is not None:
        words = re.sub(r"^\[[^\]]*\]\s*", "", str(text))
        reports.keep_captains_word(held.world.ship, held.agent, words, {"station": CAPTAIN})


def _working_told(world: Any, station: str, payload: Any) -> None:
    """The master's working told to the station (package 41): the navigation's working
    marked told, as the station's sample marked it in play."""
    nav = getattr(world, "navigation", None)
    w = getattr(nav, "master_working", None) if nav is not None else None
    if isinstance(w, dict):
        w["told"] = True


def _world_order(world: Any, station: str, payload: Any) -> None:
    """A world order the director gave (package 50): carried out again through the
    channel with its source, as the tool did (its line is the driver's, written by the
    carrying out; the director's log's entries are the station's notes, given apart)."""
    d = payload or {}
    e = world._apply_world_order(str(d.get("text") or ""), str(d.get("source") or "the director"))
    from freesail.agents import director as director_mod

    done = str((getattr(e, "data", None) or {}).get("result") or "") == "done"
    if d.get("source") == director_mod.SOURCE and done:
        # the day's count, as the door counted it: only an order done spends an act
        # (package 118: a refused one was counted here and not in play, and a replay could
        # be held by a budget the play was not)
        director_mod.budget_of(world).acts += 1


# Appliers for acts of other kinds (`record`), by kind: `fn(world, station, payload)`.
APPLIERS: dict[str, Callable[[Any, str, Any], None]] = {
    "with_its_person": _with_its_person,
    "working_told": _working_told,
    "world_order": _world_order,
}


# ---------------------------------------------------------------------------
# The state's encoding: plain JSON, the game's own small classes named
# ---------------------------------------------------------------------------


def encode(v: Any) -> Any:
    if v is None or isinstance(v, (bool, int, float, str)):
        return v
    if isinstance(v, tuple):
        return {"__tuple__": [encode(x) for x in v]}
    if isinstance(v, list):
        return [encode(x) for x in v]
    if isinstance(v, dict):
        return {str(k): encode(x) for k, x in v.items()}
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        cls = type(v)
        return {
            "__class__": f"{cls.__module__}:{cls.__qualname__}",
            "fields": {f.name: encode(getattr(v, f.name)) for f in dataclasses.fields(v)},
        }
    if hasattr(v, "value") and type(v).__module__.startswith("freesail."):
        return encode(v.value)  # an enum of the game's: its value
    if type(v).__module__ == "numpy" and callable(getattr(v, "item", None)):
        return encode(v.item())  # a number of numpy's, as the log's digest reads it
    return str(v)


def decode(v: Any) -> Any:
    if isinstance(v, list):
        return [decode(x) for x in v]
    if isinstance(v, dict):
        if "__tuple__" in v and len(v) == 1:
            return tuple(decode(x) for x in v["__tuple__"])
        if "__class__" in v and set(v) == {"__class__", "fields"}:
            module, _, name = str(v["__class__"]).partition(":")
            if not module.startswith("freesail."):
                raise ValueError(f"an act names {module}:{name}, which an act may not hold")
            # a record of the game's, defined in that module of the game by that name
            # (package 115, part B: the same cause as the checkpoint's, a name from a file
            # walked through whatever a module of the game imports; no walk now leaves the
            # module the name says, and nothing but a record class is made)
            cls: Any = importlib.import_module(module)
            for part in name.split("."):
                cls = cls.__dict__.get(part) if isinstance(cls, type) else vars(cls).get(part)
                if cls is None:
                    break
            if (
                not isinstance(cls, type)
                or not dataclasses.is_dataclass(cls)
                or cls.__module__ != module
                or cls.__qualname__ != name
            ):
                raise ValueError(f"an act names {module}:{name}, which is no record of the game")
            return cls(**{k: decode(x) for k, x in v["fields"].items()})
        return {k: decode(x) for k, x in v.items()}
    return v
