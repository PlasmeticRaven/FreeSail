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

import bisect
import contextlib
import dataclasses
import functools
import importlib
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


def known(world: Any, station: str) -> None:
    """A station of the game by its acts (carried fault 148): its actor among the stations
    its World knows (`World.is_station`), as its act is journaled in play and as a replay
    gives it, so that what the station orders is its own and never a player's input, whether
    or not a harness holds that station in the replay when its order comes."""
    if not station:
        return
    from freesail.core.events import station_actor
    from freesail.core.world import station_titles
    from freesail.world.hulls import world_of

    station_titles(world_of(world)).add(station_actor(station))


def _entry(world: Any, station: str, kind: str, payload: Any) -> None:
    known(world, station)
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
    payload: dict[str, Any] = {
        "order": text,
        "actor": actor,
        "said": said,
        "routine": bool(routine),
    }
    _entry(world, frames[-1].station, "order", payload)
    frames.append(_Frame(frames[-1].station, False))
    try:
        e = world.submit(text, actor=actor, said=said, routine=routine)
    finally:
        frames.pop()
    # whether play refused it (carried fault 148): a replay that refuses an order play
    # carried out has parted from the play there, and says so
    payload["refused"] = getattr(e, "kind", "") == REFUSED
    return e


# An order's event where it is refused (`World.submit`).
REFUSED = "order.rejected"


def _held_station(world: Any, station: str) -> bool:
    """Whether a harness holds `station` aboard the act's own ship now (`world`, hers): in
    play the harness that acted was in her `agents` under that name (`frame`). Asked of her
    alone, since every ship has a captain and an officer of the watch. A harness aboard her
    whose own station at home has the name is its holder too, come or gone in that act."""
    agents = getattr(world, "agents", None) or {}
    if station in agents:
        return True
    return any(
        (home := getattr(h, "_home", None)) is not None and home[1].name == station
        for h in agents.values()
    )


def visitor_parts(station: str) -> tuple[str, str, str] | None:
    """A visitor's station's name in its parts (`movement.visitor_name`): his station at
    home, his ship and his host, as the name has them; None for any other station."""
    if ", of the " not in station or ", aboard the " not in station:
        return None
    home_station, _, rest = station.partition(", of the ")
    of, _, aboard = rest.rpartition(", aboard the ")
    return home_station, of, aboard


def _proper(world: Any, lowered: str) -> str:
    """A ship's name as the game writes it, from a visitor's key's lower-case words."""
    from freesail.world.hulls import world_of

    game = world_of(world)
    for hull in (game.__dict__.get("hulls") or {}).values():
        name = str(getattr(getattr(hull, "ship", None), "name", "") or "")
        if name.lower() == lowered or str(getattr(hull, "id", "")) == lowered:
            return name or lowered
    return lowered.title()


def _hull_id_named(world: Any, lowered: str) -> str | None:
    """The id of the one ship of that name as an act has it ("" the game's first); None
    where no hull of the game answers to it, or two do."""
    from freesail.world.hulls import world_of

    found = [
        hull
        for hid, hull in (world_of(world).__dict__.get("hulls") or {}).items()
        if " ".join(str(getattr(getattr(hull, "ship", None), "name", "") or "").lower().split())
        == lowered
        or str(hid).lower() == lowered
    ]
    return _act_id(found[0]) if len(found) == 1 else None


def _act_id(hull: Any) -> str:
    from freesail.world.ships import PLAYER_ID

    hid = str(getattr(hull, "id", "") or "")
    return "" if hid == PLAYER_ID else hid


def _hull_by_act_id(world: Any, hid: str) -> Any:
    from freesail.world.hulls import world_of

    game = world_of(world)
    if not hid:
        return game.__dict__.get("_own") or game
    return (game.__dict__.get("hulls") or {}).get(hid)


def _not_held(world: Any, entry: dict[str, Any], station: str) -> bool:
    """An act of a station no harness holds aboard the act's own ship in the replay (carried
    fault 148): the replay has parted from the play by then, since in play one held it there.
    Said once a station of a ship. True where the act is not to be given:

    - a visitor's, who in the replay never came aboard: not carried out as if he had (his
      orders were journaled as a player's, and the next load gave them twice). Where a
      station of his own ship was refused an order that names his host, the parting is
      dated there and that order said (on the owner's v3.1-1 the Lynx's boat, beyond a
      boat's pull under this build's rule);
    - a ship's own station's is given all the same: the station is hers whoever sits at it,
      and what it ordered is what she did. Its person was elsewhere in the replay (on the
      same save, gone aboard a prize that in play foundered first)."""
    from freesail.agents.harness import harnesses_of, note_parting
    from freesail.world.hulls import world_of

    game = world_of(world)
    told = game.__dict__.setdefault("_not_held_told", set())
    tick = int(entry.get("tick") or 0)
    ship = str(entry.get("ship") or "")
    parts = visitor_parts(station)
    first = (ship, station) not in told
    told.add((ship, station))
    if parts is None:
        if first:
            own_id = str(getattr(getattr(world, "own", None), "id", "") or "")
            away = next(
                (
                    hull
                    for hull, h in harnesses_of(game)
                    if (home := getattr(h, "_home", None)) is not None
                    and home[1].name == station
                    and str(home[0]) == own_id
                ),
                None,
            )
            where = (
                f"was aboard the {_ship_word(away)}" if away is not None else "was held by nobody"
            )
            note_parting(
                world,
                tick,
                f"it {where} in the replay when it acted at its own station in play; what it "
                "did there is given all the same",
                station,
                ship,
                sure=True,
            )
        return False
    if first:
        home_station, of, aboard = parts
        home_id = _hull_id_named(world, of)
        host = _proper(world, aboard)
        why = (
            f"it was never aboard the {host} in the replay, and what it did there as a "
            "visitor is not replayed"
        )
        refused = [
            r
            for r in game.__dict__.get("_refused_acts") or []
            if r["ship"] == home_id and r["tick"] <= tick and aboard in str(r["order"]).lower()
        ]
        if refused:
            r = refused[-1]
            whose = "its order" if r["station"] == home_station else f"the {r['station']}'s order"
            why = (
                f"it was never aboard the {host} in the replay, where {whose} "
                f"'{r['order']}' was refused ({str(r['words']).rstrip('.')}); what it did "
                f"there as a visitor, from tick {tick}, is not replayed"
            )
            tick = r["tick"]
        note_parting(world, tick, why, home_station, home_id or "", sure=True)
    return True


def _ship_word(hull: Any) -> str:
    return str(getattr(getattr(hull, "ship", None), "name", "") or getattr(hull, "id", "") or "")


# The journal's entries a station's act writes in another's journal: the captain's words kept
# for a station nobody holds, what a person nobody holds said and heard (`agents.journal`).
_ANOTHERS = ("agent.word_kept", "person.said", "person.heard")


def writers(station_acts: list[dict[str, Any]]) -> dict[int, str]:
    """Who wrote each note of a save from before a note kept its journal's ship (`note`'s
    "of"), by the note's place in the list: the station that acted aboard that ship, whose
    own name or whose name at home is the journal's, nearest the note in the list (a
    station's note is followed by its state at its act's end). A note names its journal by
    the station it was begun at, and a visiting captain's reads as his host's captain's."""
    acted: dict[tuple[str, str], list[tuple[int, str]]] = {}
    for k, a in enumerate(station_acts):
        if any(kind in a for kind in ("order", "line", "state", "seated")):
            name = str(a.get("station") or "")
            parts = visitor_parts(name)
            key = (str(a.get("ship") or ""), parts[0] if parts else name)
            acted.setdefault(key, []).append((k, name))
    out: dict[int, str] = {}
    for k, a in enumerate(station_acts):
        if "note" not in a or "of" in a["note"]:
            continue
        near = acted.get((str(a.get("ship") or ""), str(a.get("station") or "")))
        if near:
            at = bisect.bisect(near, (k, ""))
            # the one after it before the one before it, at one distance
            out[k] = min(near[max(0, at - 1) : at + 1][::-1], key=lambda n: abs(n[0] - k))[1]
    return out


def _journal_for(world: Any, entry: dict[str, Any], station: str, writer: str) -> Any:
    """The journal a note is written in again: the one begun at `station` aboard the ship the
    note names ("of"), or her its writer is of (`writers`, for a save from before); never one
    found by the station's name on whatever ship has one (carried fault 148: on v3.1-1 the
    Indefatigable's officer's notes went into the Chevalier's officer's journal). None where
    whose it is cannot be known."""
    from freesail.agents.journal import journal_of
    from freesail.world.hulls import world_of

    agents = getattr(world, "agents", None) or {}
    here = hull_id_of(world)
    of = entry["note"].get("of")
    parts = visitor_parts(writer)
    if of is None and parts is not None:
        of = _hull_id_named(world, parts[1])
        if of is None:
            return None
    elif of is None and writer:
        of = here
    if of is None:
        # nobody of that station acted aboard her: a harness aboard whose journal it is (a
        # prize master, his journal his own), or a journal no station's act is known by
        if station in agents:
            return journal_of(world, station)
        for h in agents.values():
            if getattr(getattr(h, "journal", None), "station", None) == station:
                return h.journal
        stations = getattr(world, "stations", None)
        try:
            holder = stations.holder(station) if stations is not None else None
        except Exception:  # noqa: BLE001  (a people's build that cannot run binds nobody)
            holder = None
        named = str(getattr(holder, "name", "") or "")
        if named and named.lower() != station.lower():
            if entry["note"].get("kind") not in _ANOTHERS:
                return None
        return journal_of(world, station)

    def its(journal: Any) -> bool:
        return getattr(journal, "station", None) == station and getattr(journal, "hull", None) == of

    first = agents.get(station)
    for h in ([first] if first is not None else []) + list(agents.values()):
        if its(getattr(h, "journal", None)):
            return h.journal
    if of == here:
        return journal_of(world, station)
    # his harness not aboard: his own journal, by his station in his own ship
    home = _hull_by_act_id(world, of)
    if home is not None:
        return journal_of(home, station)
    books = (getattr(world_of(world), "person_journals", None) or {}).values()
    found = [j for j in books if its(j)]
    return found[0] if len(found) == 1 else None


def _given_order(world: Any, entry: dict[str, Any], station: str, e: Any) -> None:
    """What a replay's order from an act came to (carried fault 148): a refusal kept for the
    words of a parting it leads to, and said as a parting itself where play carried it out."""
    from freesail.agents.harness import note_parting
    from freesail.world.hulls import world_of

    if getattr(e, "kind", "") != REFUSED:
        return
    d = entry["order"]
    tick = int(entry.get("tick") or 0)
    ship = str(entry.get("ship") or "")
    words = str(getattr(e, "text", "") or "")
    words = words.split("): ", 1)[1] if words.startswith("Order not carried out (") else words
    world_of(world).__dict__.setdefault("_refused_acts", []).append(
        {"tick": tick, "station": station, "ship": ship, "order": d["order"], "words": words}
    )
    if d.get("refused") is False:
        note_parting(
            world,
            tick,
            f"its order '{d['order']}', carried out in play, was refused in the replay: {words}",
            station,
            ship,
            sure=True,
        )


def note(world: Any, station: str, entry: Any, of: str | None = None) -> None:
    """An entry in a station's journal, journaled when a station is acting: the journal by
    the station it was begun at and the ship it was begun aboard (`of`, her id)."""
    if capturing(world):
        payload = {"kind": entry.kind, "text": entry.text, "by": entry.by}
        if of is not None:
            payload["of"] = of
        _entry(world, station, "note", payload)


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
    is, holds the state it saves), without journaling them twice."""
    out = [dict(e) for e in (getattr(world, "station_acts", None) or [])]
    for name, h, kind in _held(world):
        last = getattr(h, "_acts_last", None) or {}
        now = state_of(h)
        changed = {k: v for k, v in now.items() if last.get(k, _MISSING) != v}
        if changed:
            out.append(
                {
                    "tick": world.clock.tick,
                    "after_inputs": len(world.inputs),
                    "station": name,
                    kind: encode(changed),
                }
            )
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
    asleep = _asleep(h)
    journaled = (getattr(h, "__dict__", None) or {}).get("_journaled") if driven else None
    if journaled is not None:
        _set(h, decode(journaled))
    _set(h, decode(encoded))
    if driven:
        h.__dict__["_journaled"] = {**(journaled or {}), **encoded}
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


def _set(h: Any, state: dict[str, Any]) -> None:
    for k, v in state.items():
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


def _note_of_nobody(world: Any, entry: dict[str, Any], station: str) -> None:
    """A note whose journal cannot be known, not written, and said once a station."""
    from freesail.agents.harness import note_parting
    from freesail.world.hulls import world_of

    told = world_of(world).__dict__.setdefault("_not_held_told", set())
    ship = str(entry.get("ship") or "")
    if (ship, station, "note") in told:
        return
    told.add((ship, station, "note"))
    note_parting(
        world,
        int(entry.get("tick") or 0),
        "it wrote notes in play whose writer the replay does not have aboard; they are not kept",
        station,
        ship,
        sure=True,
    )


def give(
    world: Any,
    entry: dict[str, Any],
    build: Callable[[Any, dict[str, Any]], Any],
    writer: str = "",
) -> None:
    """One act again, as the replay reaches it. `build(world, seated)` makes a station from
    its `seated` entry on the world the act names (`harness.driven_station`); `writer`, whose
    act a note of an older save was (`writers`)."""
    station = str(entry.get("station") or "")
    world = act_target_of(world, entry)  # the hull the act is hers (package 84, step 8)
    known(world, station)
    if "seated" in entry:
        h = world.agents.get(station)
        if h is None:
            h = build(world, entry["seated"])
        apply_state(h, entry["seated"]["state"])
        return
    if any(k in entry for k in ("order", "line", "state")) and not _held_station(world, station):
        if _not_held(world, entry, station):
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
        return
    if "order" in entry:
        d = entry["order"]
        e = world.submit(d["order"], actor=d["actor"], said=d.get("said"), routine=d.get("routine"))
        _given_order(world, entry, station, e)
        return
    if "note" in entry:
        d = entry["note"]
        journal = _journal_for(world, entry, station, writer)
        if journal is None:
            _note_of_nobody(world, entry, station)
            return
        journal.append(world, d["text"], kind=d["kind"], by=d.get("by") or "")
        return
    if "state" in entry:
        h = world.agents.get(station)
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
