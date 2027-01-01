"""What a replay goes on without, and what no replay may lose (package 138, carried fault 252).

A save whose replay has not a ship it needs (another build's, which parted from the play long
before) goes on without her: what was done aboard her, and the orders given her, are passed over
(`passed_over`), and the loader says so. Two things are kept all the same:

- **What was passed over stays in the save.** The acts and the inputs keep their places in the
  game's record, and her stations' part of the save goes on beside it (`World.left_out`, the save's
  `left_out`), each with how much of the record it was left out of: a ship of the same id in the
  game played on from there (the launch manned again) is her own and is not passed over. A replay
  of the new save leaves out the same, and is the game that was played on; it says nothing, for the
  game it is held to never had her.
- **A leaving is never lost by a load.** A model that left the game for good, or by its own word,
  is kept from being seated unasked by the record on its station (`harness.seating`). Every leaving
  the save's record holds, of whichever ship, that no station of the replay has is kept on the game
  itself (`World.leavings_kept`, the save's `leavings_kept`), and the rule of seating reads it
  there: a station aboard a ship left out, a visitor's who never came, or any the replay parted
  from before it was made. Nor is one lost in play: a ship done with leaves hers there
  (`keep_leavings`).
- **A leaving for good holds at every moment of the save that has it** (the owner's ruling of 24
  December, carried fault 302). A load to a tick before it keeps it on the game too, so the model
  is barred there; and `held_to` empties the station it held at that tick. So it does, at the
  save's end as well, where a replay has at its station still a model whose leaving of it for good
  is kept on the game: no table shows a barred model there. Any other leaving that is still to
  come at the tick has not been made."""

from __future__ import annotations

import math
from typing import Any

__all__ = [
    "NOT_THERE",
    "aboard_one_away",
    "begin",
    "end",
    "followed_by_choice",
    "follows",
    "given_back",
    "handed_over_in",
    "held_to",
    "inputs_aboard",
    "keep_leavings",
    "keep_on_the_game",
    "looked_over",
    "leavings_of",
    "lost_until",
    "manned_anew",
    "names_now",
    "names_of",
    "passed_over",
    "put_as_recorded",
    "station_and_ship",
    "where_he_went",
]

NOT_THERE = "a ship of the save is not there in the replay"  # the loader's words are longer
UNPLACED = "a station of a ship the save has not at its end"  # and so are these
LEFT = "_ships_left_out"  # on a replaying World: each ship's id, and how much is passed over
LET_GO = "_ships_let_go"  # on a replaying World: the ids of those it had and is done with
NAMED = "_ships_named"  # on a replaying World: each ship's id in the save, and her name there
AWAY = "_followed_away"  # on a replaying World: the ship followed in play that is not there
LOST = "a ship of the save was lost in the replay, who lived on in play"  # and longer words too
PLAYED = "_ships_as_played"  # on a replaying World: the save, for when each ship was gone in play
SINCE = "_ships_lost_since"  # on a replaying World: each ship so lost, and the tick
POSTS = "_posts_lost_with_her"  # and the stations lost with them that were theirs, by number
LOOKED = "_ships_looked_over"  # and the tick at which the ships done with were last let go
RECORD = "_his_as_recorded"  # on a replaying World: which ship the save's record has him in
APART = "he was in a ship in play, and in another in the replay"  # and longer words too
HIS = "_lost_under_him"  # on a replaying World: what became of the player in a ship so lost
KEPT = "_ships_lost_before"  # and those an earlier load so lost: (id, acts, inputs, the tick)
HAND = (
    LEFT,
    LET_GO,
    NAMED,
    AWAY,
    PLAYED,
    SINCE,
    POSTS,
    LOOKED,
    KEPT,
    HIS,
    RECORD,
)  # what a replay keeps so, and no save
FIRST = "the ship"  # the game's first ship's number, who is followed from its start
BLOCK = ("id", "name", "agents", "agent_journals", "standing_orders", "stations")


def begin(world: Any, data: dict[str, Any]) -> None:
    """The ships the save's own replay left out, for this one to leave out as far as it did."""
    left: dict[str, tuple[float, float]] = {}
    lost = []
    for b in data.get("left_out") or []:
        if "since" in b:  # she was there till then, and what was done aboard her is hers
            lost.append((str(b["id"]), int(b["acts"]), int(b["inputs"]), int(b["since"])))
            continue
        acts, inputs = left.get(str(b["id"]), (0, 0))
        left[str(b["id"])] = (max(acts, int(b["acts"])), max(inputs, int(b["inputs"])))
    world.__dict__[LEFT] = left
    world.__dict__[NAMED] = names_now(data)
    world.__dict__[PLAYED] = data
    world.__dict__[KEPT] = lost


def names_now(data: dict[str, Any]) -> dict[str, str]:
    """`names_of`, but that a number an earlier load left out is the ship's who has it in the
    game played on, past that: hers alone is the name, and in a save from before ships done with
    were written down there is none where she is gone."""
    away = {str(b["id"]) for b in data.get("left_out") or []}
    now = names_of({k: data.get(k) for k in ("hulls", "hull_logs", "ships_gone")})
    return {s: n for s, n in names_of(data).items() if s not in away} | now


def names_of(data: dict[str, Any]) -> dict[str, str]:
    """Each other ship's name in a save by her number: from her own part of it, else the
    scenario, what an earlier load left out, or the line of her being followed."""
    out: dict[str, str] = {}
    lines = [e.get("line") or {} for e in data.get("inputs") or []]
    followed = [ln.get("data") or {} for ln in lines if ln.get("kind") == "driver.follow"]
    parts = [b for k in ("hulls", "hull_logs") for b in data.get(k) or []]
    parts += reversed(data.get("ships_gone") or [])
    parts += [*((data.get("scenario") or {}).get("ships") or []), *(data.get("left_out") or [])]
    for d in [*parts, *followed]:
        ship = str((d.get("id") or d.get("ship") or "") if isinstance(d, dict) else "")
        if ship and d.get("name"):
            out.setdefault(ship, str(d["name"]))
    return out


def manned_anew(world: Any, ship: str) -> None:
    """A station seated aboard a ship the replay is done with (the launch, hoisted in): in play
    she was there again, with another crew, and what they did is not the last words of those who
    were in her when she went. If she is not there again, it is said, and their part is kept."""
    from freesail.world.hulls import world_of

    world_of(world).__dict__.get(LET_GO, set()).discard(ship)


def _is_her(world: Any, ship: str, hull: Any) -> bool:
    """Whether the ship of that number in the replay is the save's. Ships are numbered as they
    are made: where the replay has not made one, the next has her number, and what was done
    aboard the one was done aboard the other. Told by her name, which no ship changes. The
    game's first ship is made with it, and is herself whatever a build calls her."""
    if hull is getattr(world, "first_hull", None) or hull is world:
        return True
    names, name = world.__dict__.get(NAMED) or {}, _name(hull)
    if names.get(ship) or not name:
        return not name or name == names[ship]
    # the save has no name for that number, she being done with by the time of it: not this
    # one, whose name the save has under another number, unless there are two of that name
    return all(
        n != name or (s in world.hulls and _name(world.hulls[s]) == name) for s, n in names.items()
    )


def follows(world: Any, ship: str, tick: int, at: int) -> bool:
    """Whether the replay can follow the ship the player followed in play. One who is not there
    is not followed, and what the player did aboard her, which names no ship, is hers still
    (`aboard_one_away`) until another is followed."""
    if passed_over(world, ship, tick, given=at):
        world.__dict__[AWAY] = ship
        return False
    world.__dict__.pop(AWAY, None)
    return True


def aboard_one_away(world: Any, entry: dict[str, Any], at: int) -> bool:
    """Whether an input that names no ship was the player's aboard a followed ship who is not
    there: an order, a station's binding, his seat. Given to the ship followed in the replay it
    was carried out aboard another."""
    away = world.__dict__.get(AWAY)
    if away is None and (away := _lost_with_him(world)) is None:
        return False
    if entry.get("ship"):
        return False
    line = entry.get("line") or {}
    seat = str(line.get("kind") or "").startswith("seat.") or (line.get("data") or {}).get("seat")
    if not ("order" in entry or "binding" in entry or seat):
        return False
    counted = [int(k[2]) for k in world.__dict__.get(KEPT) or () if k[0] == away]
    if at >= max([world.__dict__[LEFT].get(away, (0, 0))[1], *counted]):
        # past what an earlier load left out: the game played on, following another
        world.__dict__.pop(AWAY, None)
        return False
    if (his := world.__dict__.get(HIS)) is not None and his["ship"] == away:
        his["left"] += "order" in entry
        if _coming_home(entry):
            his["coming"] = at
    return True


def _lost_with_him(world: Any) -> str | None:
    """The ship followed, where she is one that a replay lost, this load's or an earlier one's, and
    no other has been followed since."""
    d = world.__dict__
    followed = d.get("followed")
    if followed is None or followed in (d.get("hulls") or {}):
        return None
    lost = followed in (d.get(SINCE) or {}) or any(k[0] == followed for k in d.get(KEPT) or ())
    return str(followed) if lost else None


def _coming_home(entry: dict[str, Any]) -> bool:
    """Whether an input is the player's order that sends his own ship's boat for him."""
    said = " ".join(str(entry.get("order") or "").lower().split()).rstrip(".")
    return said == "come aboard" and not entry.get("ship")


def _lost_under_him(world: Any) -> str | None:
    """The ship the player's body is in, by the replay's own record of his moves, where she is one
    that a replay lost."""
    d, ship = world.__dict__, world.his_body
    if ship in (d.get("hulls") or {}):
        return None
    lost = ship in (d.get(SINCE) or {}) or any(k[0] == ship for k in d.get(KEPT) or ())
    return ship if lost else None


def where_he_went(world: Any, at: int) -> None:
    """The player's person, whom a replay lost a ship under, put in the one he went to in play as
    the replay comes to it (`at`, how many inputs are given): by the save's word (`his_moves`).
    One from before it does not say when he left her: his own order to be fetched is what
    there is, and he is put in his own ship once it is passed. Where he went to a ship that is
    not there either he waits for the next."""
    if (lost := _lost_under_him(world)) is None:
        _as_recorded(world, at)
        return
    data, tick = world.__dict__.get(PLAYED) or {}, int(world.clock.tick)
    his = world.__dict__.get(HIS)
    if his is None or his["put"] is not None:  # (or lost under him once more)
        his = world.__dict__[HIS] = _his(lost, tick, at, world)
    moves = data.get("his_moves")
    if moves is None:
        if his["coming"] is not None and his["coming"] < at:
            _put_in(world, _his_own(world), at, _still_followed(world))
        return
    gone = [m for m in moves if (int(m["tick"]), int(m["after_inputs"])) <= (tick, at)]
    hulls = world.__dict__.get("hulls") or {}
    hull = hulls.get(str(gone[-1]["ship"])) if gone else None
    if hull is not None and not _gone_from_the_sea(hull):
        view = str(gone[-1].get("view") or "")
        _put_in(world, hull, at, view if view in hulls else "")


def _still_followed(world: Any) -> str:
    """The ship he follows by a driver's word, where she is there."""
    followed = str(world.__dict__.get("followed") or "")
    return followed if followed in (world.__dict__.get("hulls") or {}) else ""


def _his(lost: str, tick: int, at: int, world: Any) -> dict[str, Any]:
    """What is kept of it for the loader's words: the ship, the tick, how many of his orders were
    left out, where he was put and when; and his order to be fetched, given since he went
    aboard her."""
    since = [int(m["after_inputs"]) for m in world.his_moves or [] if m["ship"] == lost][-1]
    said = [i for i in range(since, min(at, len(world.inputs))) if _coming_home(world.inputs[i])]
    coming = said[-1] if said else None
    now = lost in (world.__dict__.get(SINCE) or {})  # and by no earlier load
    out = {"ship": lost, "tick": tick, "left": 0, "coming": coming, "put": None, "at": None}
    return out | {"now": now, "called": coming is not None}  # `called`, before she was lost


def _as_recorded(world: Any, at: int, last: bool = False) -> None:
    """Where the save's record has the player (`his_moves`) as the replay comes to it, beside where
    the replay has him: the ship followed, and the one his body is in. The record begins with the
    ship the game begins with, so that one with no move in it says that he never left her. Where
    the two are not the same the replay has parted, and the record governs: he is put where it
    has him, a move of the load's own that is written among his moves (`put`), so that a replay of
    the next save makes it again at its place, where it is no parting.

    It is done where the next second finds them apart still, or he gives an order, or the replay
    is at its end (`last`): a move that a station's act makes comes a moment after the
    second's own."""
    from freesail.agents.harness import note_parting

    d = world.__dict__
    moves, tick = (d.get(PLAYED) or {}).get("his_moves"), int(world.clock.tick)
    if moves is None:
        return  # a save from before it
    rec = d.setdefault(
        RECORD, {"next": 0, "ship": d.get("followed"), "body": world.his_body, "apart": None}
    )
    again = False
    while rec["next"] < len(moves):
        m = moves[rec["next"]]
        if (int(m["tick"]), int(m["after_inputs"])) > (tick, at):
            break
        rec["body"], again = str(m["ship"]), bool(m.get("put"))
        rec["next"], rec["ship"] = rec["next"] + 1, str(m.get("view") or m["ship"])
    if rec["ship"] is None or (rec["ship"], rec["body"]) == (d.get("followed"), world.his_body):
        rec["apart"] = None
        return
    if rec["apart"] is None:
        rec["apart"] = tick
    if not again:
        if rec["apart"] == tick and not last:
            return
        if not rec.get("noted"):
            rec["noted"] = True
            where = rec["ship"] if rec["body"] == world.his_body else rec["body"]
            note_parting(world, rec["apart"], APART, "", where, sure=True)
    if _recorded_is_there(world, rec["body"]):
        view = rec["ship"] if _recorded_is_there(world, rec["ship"]) else ""
        _put_in(world, world.hulls[rec["body"]], at, view)
        rec["apart"] = None


def put_as_recorded(world: Any, at: int) -> None:
    """He is where the save's record has him (`_as_recorded`) as he gives an order, which is given
    where he is, and as the replay ends."""
    if _lost_under_him(world) is None:
        _as_recorded(world, at, last=True)


def followed_by_choice(world: Any) -> None:
    """A driver's `follow` is an input, given again as any: the ship followed is the one it names,
    in play as in the replay, and his body is where it was."""
    if (rec := world.__dict__.get(RECORD)) is not None:
        rec["ship"], rec["apart"] = world.followed, None


def _recorded_is_there(world: Any, ship: str) -> bool:
    from freesail.world.hulls import gone

    hulls = world.__dict__.get("hulls") or {}
    # (the game's first hull gone from the sea is kept among the hulls and is not there:
    # a save of a build from before it had the captain hoisted in to her after she sank)
    return ship in hulls and not gone(hulls[ship]) and _is_her(world, ship, hulls[ship])


def _line_kind(entry: dict[str, Any]) -> str:
    return str((entry.get("line") or {}).get("kind") or "")


def _his_own(world: Any) -> Any:
    from freesail.world.knowledge import the_player

    hulls = world.__dict__.get("hulls") or {}
    home = str(getattr(the_player(world), "home", "") or "")
    own = hulls.get(home) or world.players
    # his own ship gone from the sea and kept (carried fault 583): he is put where the game
    # has him, the hull followed, and never aboard a ship gone down
    return world.own if _gone_from_the_sea(own) else own


def _gone_from_the_sea(hull: Any) -> bool:
    from freesail.world.hulls import gone

    return gone(hull)


def _put_in(world: Any, hull: Any, at: int | None, view: str = "") -> None:
    """The player's person put aboard a ship by a load, and she followed, or another that he
    followed by his own choice (`view`); written down among his moves as a load's."""
    from freesail.world.knowledge import the_player
    from freesail.world.movement import put_aboard

    his, person = world.__dict__.get(HIS), the_player(world)
    if his is not None and his["put"] is None:
        his["put"], his["at"] = str(hull.id), (int(world.clock.tick), at)
    world.__dict__.pop(AWAY, None)
    moves = list(world.his_moves or [])
    if person is not None and str(getattr(person, "hull", "") or "") != str(hull.id):
        put_aboard(world, person, hull, "deck", by="the load", said=False)
    if world.his_moves is not None:
        world.his_moves[:] = moves  # the going aboard wrote it down as his own
    world.follow_him(str(hull.id), put=True, view=view)


def handed_over_in(world: Any) -> dict[str, Any] | None:
    """At the hand-over, last of all: a player whom the replay lost a ship under, and put in no
    other, is put in his own. What the loader says of it all (`_his`), or None."""
    his = world.__dict__.get(HIS)
    if his is not None and his["put"] is None:
        _put_in(world, _his_own(world), None, _still_followed(world))
    world.__dict__.pop(RECORD, None)
    return world.__dict__.pop(HIS, None)


def inputs_aboard(
    data: dict[str, Any], ship: str, until: int, lost: bool = False
) -> tuple[list[dict[str, Any]], bool]:
    """The save's inputs to a tick that were a ship's, those given while she was followed among
    them, and whether she was followed then. What an earlier load left out under her number was
    another's. Of one `lost` in the replay, those he gave with his body in her too, which are left
    out; what he ordered from a boat that was never there is given to the ship he is in."""
    hers, followed = [], FIRST
    before = max(
        (int(b["inputs"]) for b in data.get("left_out") or [] if b["id"] == ship), default=0
    )
    moves = list(data.get("his_moves") or []) if lost else []
    for i, e in enumerate(data.get("inputs") or []):
        if int(e.get("tick") or 0) > until:
            break
        while moves and (int(moves[0]["tick"]), int(moves[0]["after_inputs"])) <= (e["tick"], i):
            m = moves.pop(0)
            followed = str(m.get("view") or m["ship"])
        line = e.get("line") or {}
        if line.get("kind") == "driver.follow":
            followed = str((line.get("data") or {}).get("ship") or "")
        elif i >= before and str(e.get("ship") or followed) == ship:
            hers.append(e)
    return hers, followed == ship


def passed_over(
    world: Any, ship: str, tick: int, *, act: int | None = None, given: int | None = None
) -> bool:
    """Whether a replay passes over what was done aboard a ship of the save's: the act or the
    input of that place in the record, or (neither) the seating of her stations. She is not there
    to have it done; it parts there of itself, noted the first time; and she is left out from then
    to the end of the record, though one like her should come later, since what was done aboard her
    would be begun without its beginning."""
    from freesail.agents.harness import note_parting
    from freesail.core.acts import target_of
    from freesail.world.crews import NotOnTheSea
    from freesail.world.hulls import world_of

    if not ship:
        return False
    game = world_of(world)
    left = game.__dict__.setdefault(LEFT, {})
    acts, inputs = left.get(ship, (0, 0))
    if (act is not None and act < acts) or (given is not None and given < inputs):
        return True
    for of, n, m, since in game.__dict__.get(KEPT) or ():
        n, m = (n if act is not None else 0), (m if given is not None else 0)
        if of == ship and tick > since and ((act or 0) < n or (given or 0) < m):
            return True
    if acts == math.inf:
        return True
    try:
        if _is_her(game, ship, target_of(world, {"ship": ship})):
            return False
    except NotOnTheSea:
        if act is not None and ship in game.__dict__.get(LET_GO, ()):
            # the replay had her and is done with her, as the game was: what a station still held
            # did after that (its leaving, kept on the game) is no parting
            return True
    left[ship] = (math.inf, math.inf)
    note_parting(game, tick, NOT_THERE, "", ship, sure=True)
    return True


def _to(entries: Any, until: int) -> list[dict[str, Any]]:
    return [dict(e) for e in entries or [] if int(e.get("tick") or 0) <= until]


def _block(data: dict[str, Any], ship: str, until: int) -> dict[str, Any]:
    """Her part of the save as far as the replay went, less the marks of her log: no log of this
    game is hers."""
    found = next((b for b in data.get("hulls") or [] if str(b.get("id") or "") == ship), {})
    name = names_now(data).get(ship)
    out = {"id": ship} | ({"name": name} if name else {})
    out |= {k: found[k] for k in BLOCK if k in found}
    out["agents"] = [
        {**r, "transcript": _to(r.get("transcript"), until)} for r in out.get("agents") or []
    ]
    journals = out.get("agent_journals") or {}
    out["agent_journals"] = {n: _to(entries, until) for n, entries in journals.items()}
    return out


def end(world: Any, data: dict[str, Any], by_acts: bool) -> None:
    """The replay at its end: what it left out, and the leavings it has not, kept on the game."""
    until = int(world.clock.tick)
    since = world.__dict__.pop(SINCE, None) or {}
    lost_before = world.__dict__.pop(KEPT, None) or []
    for key in (LET_GO, NAMED, AWAY, PLAYED, LOOKED):
        world.__dict__.pop(key, None)
    left = world.__dict__.pop(LEFT, None) or {}
    here = {s for s, (n, _i) in left.items() if n == math.inf}
    emptied = _not_to_be_held(world, data, until) if by_acts else []
    for ship, station, _seat, _notes in emptied:
        here.add(ship)
        noted = {"tick": until, "why": UNPLACED, "station": station, "ship": ship, "sure": False}
        world.__dict__.setdefault("replay_partings", []).append(noted)
    record = world.station_acts
    if (left or lost_before) and not by_acts and record is not None:
        # (a replay by the acts has put each in the record as it passed it over)
        hers = [
            dict(a)
            for i, a in enumerate(data.get("station_acts") or [])
            if int(a["tick"]) <= until
            and (
                (
                    i < left.get(str(a.get("ship") or ""), (0, 0))[0]
                    and since.get(str(a.get("ship") or ""), -1) < int(a["tick"])
                )
                or any(
                    str(a.get("ship") or "") == ship and i < n and int(a["tick"]) > tick
                    for ship, n, _m, tick in lost_before
                )
            )
        ]
        record[:] = sorted(
            [*record, *hers], key=lambda a: (int(a["tick"]), int(a.get("after_inputs") or 0))
        )
    acts, inputs = len(record or ()), len(world.inputs)
    kept = [
        {**b, "acts": min(int(b["acts"]), acts), "inputs": min(int(b["inputs"]), inputs)}
        for b in data.get("left_out") or []
    ]
    kept += [
        {**_block(data, s, until), "acts": acts, "inputs": inputs}
        | ({"since": since[s]} if s in since else {})
        for s in sorted(here)
    ]
    for ship, station, seat, notes in emptied:
        # the part of a seat left empty is kept as a missing ship's is, its journal above all
        block = next(b for b in reversed(kept) if b["id"] == ship)
        block["agents"].append(seat)
        if notes is not None:
            block["agent_journals"][station] = notes
    world.left_out = kept or None
    world.leavings_kept = _leavings_not_there(world, data, until) or None


Key = tuple[str, int, str, bool]


def _key(left: Any) -> Key:
    return str(left.identity), int(left.tick), str(left.how), bool(left.final)


def station_and_ship(station: str, ship: str, names: Any) -> str:
    """A station and her ship as a refusal says them ("the officer of the watch of the X"'s
    station); a visitor's by its own ship, each once: his station's name has both ships in it, in
    small letters ("officer of the watch, of the amazon, aboard the ...")."""
    if ", of the " in station and ", aboard the " in station:
        station, _, rest = station.partition(", of the ")
        ship = rest.partition(", aboard the ")[0]
        ship = next((n for n in names if n.lower() == ship.lower()), ship.title())
    ship = ship.removeprefix("the ")
    return f"{station} of the {ship}" if ship else station


def _name(hull: Any) -> str:
    return str(getattr(getattr(hull, "ship", None), "name", "") or "")


def keep_leavings(world: Any, hull: Any) -> None:
    """The leavings of a ship the game lets go of, kept on the game: the rule of seating walks
    the ships there are."""
    from freesail.agents.harness import leavings_on
    from freesail.world.hulls import world_of

    game = world_of(world)
    if game.__dict__.get("_replaying"):
        game.__dict__.setdefault(LET_GO, set()).add(str(hull.id))
        _lost_here(game, hull)
    _write_down(game, hull)
    for name, h in (hull.__dict__.get("agents") or {}).items():
        keep_on_the_game(hull, str(name), leavings_on(h))


def _lost_here(game: Any, hull: Any) -> None:
    """A ship the replay is done with who lived on in play (carried fault 329: a consort sunk in
    the replay of a save, whose captain in play was at his station for hours after: the load
    ended with a bare error). What was done aboard her after that is passed over as a missing
    ship's is, whoever followed her follows nobody there, and it is noted."""
    from freesail.agents.harness import note_parting

    data, ship, tick = game.__dict__.get(PLAYED), str(hull.id), int(game.clock.tick)
    left = game.__dict__.setdefault(LEFT, {})
    if data is None or left.get(ship, (0, 0))[0] == math.inf:
        return
    before = sum(str(g["id"]) == ship for g in game.ships_gone or [])
    if lost_until(data, ship, tick, before) is None:
        return
    left[ship] = (math.inf, math.inf)
    if not _is_her(game, ship, hull):
        # another has her number, the replay having made its ships in another order: she whom the
        # save means was never there, and nothing done aboard this one was hers
        note_parting(game, tick, NOT_THERE, "", ship, sure=True)
        return
    game.__dict__.setdefault(SINCE, {})[ship] = tick
    game.__dict__.setdefault(POSTS, []).extend(_posts_of(hull))
    if str(game.__dict__.get("followed") or "") == ship:
        game.__dict__[AWAY] = ship
    his = _the_players(game, ship)
    note_parting(game, tick, LOST, "", ship, sure=True)
    # she may have sunk some seconds before she was let go, and was there for certain in the
    # second before they were last looked over
    last = int(game.__dict__.get(LOOKED, tick)) - 1
    for f in game.__dict__["replay_partings"]:
        if f["why"] == LOST and str(f["ship"]) == ship:
            f["there"], f["his"] = max(0, last), his


def _posts_of(hull: Any) -> list[str]:
    """The stations held aboard a lost ship whose post is hers, by their numbers: a prize's captain
    is hers, though his seat is written down under the station he was first seated at, which is our
    watch, and nobody has left that empty with her (`replay._empty_at_home`)."""
    from freesail.world.movement import own_post

    held = [h for h in (getattr(hull, "agents", None) or {}).values() if not h.agent.released]
    return [str(h.ident) for h in held if str(own_post(h)[0]) == str(hull.id)]


def _the_players(game: Any, ship: str) -> bool:
    """Whether a ship is the player's own, or the one his person is in."""
    from freesail.world.knowledge import players_hull_id

    return ship in (str(getattr(game.players, "id", "") or ""), players_hull_id(game))


def looked_over(game: Any) -> None:
    """The ships done with have been let go: in a replay, the tick of it."""
    if game.__dict__.get("_replaying"):
        game.__dict__[LOOKED] = int(game.clock.tick)


def lost_until(data: dict[str, Any], ship: str, tick: int, before: int = 0) -> float | None:
    """Till when a ship was there in play whom the replay is done with at `tick`, having been done
    with her number `before` times: the tick she went, or infinity where she was there at the
    save's end. None where she went no later, or nothing was done aboard her after; and where
    the save cannot tell, being of before ships done with were written down (one of the first
    ship's boats may have been hoisted in and manned again)."""
    from freesail.world.ships import PLAYER_ID

    gone = [int(g["gone"]) for g in data.get("ships_gone") or [] if str(g["id"]) == ship]
    if len(gone) > before:
        there: float = gone[before]
        done = [*(data.get("station_acts") or []), *(data.get("inputs") or [])]
        if not any(
            str(e.get("ship") or "") == ship and tick < int(e["tick"]) <= there for e in done
        ):
            return None
        return there
    blocks = [b for k in ("hulls", "hull_logs") for b in data.get(k) or []]
    if not any(str(b.get("id") or "") == ship for b in blocks):
        return None
    return math.inf if gone or not ship.startswith(f"{PLAYER_ID}:") else None


def _write_down(game: Any, hull: Any) -> None:
    """A ship done with, in the game's record (`World.ships_gone`, the save's `ships_gone`): she
    has no other part of a save, and a load could tell her from no other ship by her number
    alone. Only one that something was done aboard of, by a station or by an order to her."""
    ship = str(hull.id)
    if (hull.__dict__.get("agents") or {}) or any(
        str(e.get("ship") or "") == ship for e in [*(game.station_acts or []), *game.inputs]
    ):
        gone = {"id": ship, "name": _name(hull), "gone": int(game.clock.tick)}
        game.ships_gone = [*(game.ships_gone or []), gone]


def keep_on_the_game(hull: Any, station: str, leavings: Any) -> None:
    """Leavings of a station aboard the hull, kept on the game."""
    from freesail.world.hulls import world_of

    game = world_of(hull)
    said = station_and_ship(station, _name(hull), [_name(h) for h in [*game.hulls.values(), hull]])
    kept = [{"station": said, "leaving": dict(vars(left))} for left in leavings]
    if kept:
        game.leavings_kept = [*(game.leavings_kept or []), *kept]


def given_back(world: Any) -> None:
    """A ship put back by the guard is not gone, and has her leavings again."""
    if world.ships_gone:
        world.ships_gone = [g for g in world.ships_gone if g["gone"] <= world.clock.tick] or None
    if world.leavings_kept:
        world.leavings_kept = _less_those_there(world, world.leavings_kept) or None


def _less_those_there(world: Any, kept: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Of leavings kept on the game, those no station has, and those whose question was put again
    and answered since where the station's has no answer: the answer is in no record of the
    station's, and with the kept one let go the question was put once more, at the next load if
    not at this. (Of the two the rule of seating reads the kept.)"""
    from freesail.agents.harness import harnesses_of, leavings_on

    there = {_key(x): x.asked for _hull, h in harnesses_of(world) for x in leavings_on(h)}
    return [
        k
        for k in kept
        if (key := _key_of(k["leaving"])) not in there
        or (k["leaving"].get("asked") and not there[key])
    ]


def _key_of(leaving: dict[str, Any]) -> Key:
    from freesail.agents.agent import Leaving

    return _key(Leaving(**leaving))


def _there_in_play(data: dict[str, Any], ship: str, name: str, until: int) -> bool:
    """Whether the save says that a ship of that number and name was there in play after a tick:
    by the record of her going; or, in a save from before that record was kept, where it knows
    her name otherwise (she was followed once), by what a station aboard her did later."""
    gone = [g for g in data.get("ships_gone") or [] if (str(g["id"]), g["name"]) == (ship, name)]
    if gone:
        return any(int(g["gone"]) > until for g in gone)
    return names_now(data).get(ship) == name and any(
        str(a.get("ship") or "") == ship and int(a["tick"]) > until
        for a in data.get("station_acts") or []
    )


def _begun_anew(world: Any, *journals: Any) -> None:
    """The person at an emptied seat has a journal with nothing in it, so that whoever takes the
    seat next is not handed another's notes as the station's own. It is put in the old one's
    place and not only taken away: a second person of that name is found by the first's
    (`journal._book`)."""
    from freesail.agents.journal import Journal

    books = getattr(world, "person_journals", None) or {}
    for who, book in list(books.items()):
        if any(book is j for j in journals):
            books[who] = Journal(book.station, book.hull)
            books[who].person = book.person


def _not_to_be_held(
    world: Any, data: dict[str, Any], until: int
) -> list[tuple[str, str, dict[str, Any], Any]]:
    """The stations of ships the save has not at its end, seated in the replay all the same, let
    go: (her number, the station, its part of a save, its journal). The save has a part for
    every ship with a station held; one who has not was done with in play, and nobody was at her
    watch. Another ship has her number here, or she outlived the play. A load to an earlier
    tick, which the save's end does not speak for, lets them go where the log has parted by
    then; but not aboard one the save knows by her name to have been there in play later than
    that, who is herself."""
    from freesail.core.replay import log_parting

    first, end = world.first_hull, int(data["end_tick"])
    if until < end and log_parting(data, first.log, until, until, end)[1] is None:
        return []
    known = {str(b.get("id") or "") for k in ("hulls", "hull_logs") for b in data.get(k) or []}
    out = []
    for ship, hull in world.hulls.items():
        if hull is first or ship in known or ship.startswith(f"{first.id}:"):
            continue
        if _there_in_play(data, ship, _name(hull), until):
            continue
        for name, h in list((hull.__dict__.get("agents") or {}).items()):
            if h._home is not None:  # (a visitor is his own ship's)
                continue
            # one who had left already goes with the rest: his journal is no more this ship's
            # than another's, and his leaving is said of the ship it was from
            seat = h.save()
            if not h.agent.released:
                h._release("the save has not her ship")
            del hull.agents[name]
            notes = (hull.__dict__.get("agent_journals") or {}).pop(name, None)
            _begun_anew(world, notes, h.journal)
            out.append((ship, name, seat, notes.save() if notes is not None else None))
    return out


def _leavings_not_there(world: Any, data: dict[str, Any], until: int) -> list[dict[str, Any]]:
    """Every leaving in the save's record to `until`, and every one for good whenever it was made,
    that no station of the game has now: those its stations' acts say (or their transcripts, of a
    station whose acts are in no record), those the replay kept as it let a ship go, and those the
    save kept on the game already, with what was answered since."""
    from freesail.core.acts import decode

    names = names_of(data)
    away = data.get("left_out") or []
    known = [*names.values(), *(str(b.get("name") or "") for b in away)]
    known += [_name(h) for h in world.hulls.values()]

    def aboard(ship: str, i: int) -> str:
        # her name whose act it was, where an earlier load left out one of the same number
        gone = next((b for b in away if b["id"] == ship and i < int(b["acts"])), None)
        return str((gone or {}).get("name") or names.get(ship, ""))

    found: dict[Key, dict[str, Any]] = {}
    for i, a in enumerate(data.get("station_acts") or []):
        state = a.get("state") or (a.get("seated") or {}).get("state") or {}
        if "agent.leavings" not in state:
            continue
        said = station_and_ship(
            str(a.get("station") or ""), aboard(str(a.get("ship") or ""), i), known
        )
        for left in decode(state["agent.leavings"]) or ():
            found[_key(left)] = {"station": said, "leaving": dict(vars(left))}
    for ship, record in _seatings(data):
        if not record.get("acts"):
            said = station_and_ship(_station_of(record), names.get(ship, ""), known)
            for left in _for_good_in(data, record):
                found.setdefault(_key(left), {"station": said, "leaving": dict(vars(left))})
    for k in [*(world.leavings_kept or []), *(data.get("leavings_kept") or [])]:
        found[_key_of(k["leaving"])] = {**k, "leaving": dict(k["leaving"])}
    # (an act later than `until` says of one asked again since what was not answered by then)
    return _less_those_there(world, [k for key, k in found.items() if key[1] <= until or key[3]])


def _seatings(data: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """The save's part of each station, with the number of the ship it was first seated on."""
    blocks = [("", data), *((str(b.get("id") or ""), b) for b in data.get("hulls") or [])]
    return [(ship, r) for ship, b in blocks for r in b.get("agents") or []]


def _station_of(record: dict[str, Any]) -> str:
    return str((record.get("station") or {}).get("name") or "")


def _entries_of(record: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """A station's transcript, each entry with whose it is: the model of the first seating, and
    of each since."""
    who = str(record.get("first_model_name") or record.get("model_name") or "")
    out = []
    for e in record.get("transcript") or []:
        if e.get("door") == "reseat":
            who = str(e.get("reason") or "")
        out.append((who, e))
    return out


def _for_good_in(data: dict[str, Any], record: dict[str, Any]) -> list[Any]:
    """The leavings for good in a station's transcript."""
    from freesail.agents.agent import OPTED_OUT, Leaving
    from freesail.agents.consent import leaving_in
    from freesail.agents.model import Reply
    from freesail.core.replay import stamp_at

    out = []
    for who, e in _entries_of(record):
        if e.get("door") in ("leave", "left_after"):
            reason, how, final = str(e.get("reason") or ""), str(e.get("by") or ""), e.get("final")
        elif "reply" in e and (left := leaving_in(Reply.from_dict(e["reply"]))) is not None:
            reason, how, final = left
        else:
            continue
        if final:
            tick = int(e.get("tick") or 0)
            at = stamp_at(data, tick)
            out.append(Leaving(who, OPTED_OUT, tick, at, reason=reason, final=True, by=how))
    return out


def _held_on_past(record: dict[str, Any] | None, identity: str, until: int, left: int) -> bool:
    """Whether the save shows that a model which held this station at the tick `until` held it still
    after the tick at which it left the game for good from another: by a reply it gave there
    after that, or by holding it at the save's end."""
    if record is None:
        return False
    who = identity
    for by, e in _entries_of(record):
        tick = int(e.get("tick") or 0)
        if tick <= until:
            continue
        if by != identity:
            return False
        if tick > left and "reply" in e:
            return True
        who = by
    return who == identity and str(record.get("state") or "") != "released"


def held_to(world: Any, data: dict[str, Any], until: int) -> list[str]:
    """The leavings for good that the save has and that lie after the tick it was loaded to, held to
    in the game handed over: each model is barred, and the station it held at that tick is empty,
    left there by the road a door takes, so that the next save has an ordinary leaving. One that
    the model held on at past its leaving from another is its still, as in play. And one that lies
    no later, and is kept on the game because the replay did not make it, where the model is at
    that very station still. The words for whoever loads it, a line each. Done when all else of the
    load is, the log compared with the save's: what this writes in it is no part of the play."""
    from freesail.agents.harness import (
        CONSENT_FINAL_KIND,
        harnesses_of,
        record_final_at_consent,
    )

    later: dict[str, tuple[str, dict[str, Any], bool]] = {}  # the last of each model's
    kept = [(str(k["station"]), dict(k["leaving"]), False) for k in world.leavings_kept or []]
    for e in data.get("inputs") or []:
        line = e.get("line") or {}
        said = line.get("data") or {}
        if line.get("kind") == CONSENT_FINAL_KIND and said.get("final"):
            at = {"tick": int(e["tick"]), "reason": said.get("reason"), "by": said.get("how")}
            at |= {"identity": said.get("identity"), "stamp": said.get("stamp"), "final": True}
            kept.append((str(said.get("station") or ""), at, True))
    for one in sorted(kept, key=lambda k: int(k[1]["tick"])):
        if one[1]["final"] and (int(one[1]["tick"]) > until or not one[2]):
            later[str(one[1]["identity"])] = one
    if not later:
        return []
    records = {
        str(r.get("ident") or f"{s or 'the ship'}/{_station_of(r)}"): r for s, r in _seatings(data)
    }
    names = [_name(h) for h in world.hulls.values()]
    words = []
    for identity, (asked_for, left, at_the_question) in later.items():
        emptied, to_come = [], int(left["tick"]) > until
        for hull, h in harnesses_of(world):
            if h.agent.released or not h.started or h.model_name != identity:
                continue
            if not to_come:
                if station_and_ship(h.station.name, _name(hull), names) != asked_for:
                    continue
            elif _held_on_past(records.get(str(h.ident)), identity, until, int(left["tick"])):
                continue
            saver, h.save_fn = h.save_fn, lambda *_: None
            try:
                h.door_act("leave", str(left["reason"] or ""), str(left["by"] or ""), final=True)
            finally:
                h.save_fn = saver
            of = "" if hull is world.first_hull else _name(hull)
            emptied.append(station_and_ship(h.station.name, of, names))
        if emptied:
            # it is barred by its leaving there, and that is the one record of it
            world.leavings_kept = [
                k
                for k in world.leavings_kept or []
                if k["leaving"]["identity"] != identity
                or (int(k["leaving"]["tick"]) <= until and k["leaving"] != left)
            ] or None
        elif not to_come:
            continue  # its station is empty already
        elif at_the_question:
            record_final_at_consent(
                world,
                asked_for,
                identity,
                str(left["by"] or ""),
                str(left["reason"] or ""),
                stamp=str(left["stamp"] or ""),
            )
        words.append(_held_to_words(identity, str(left["stamp"] or ""), emptied, to_come))
    return words


def _held_to_words(identity: str, stamp: str, emptied: list[str], to_come: bool) -> str:
    when = f" at {stamp}" if stamp else ""
    said = (
        f"{identity or 'A model'} left this game for good{when}"
        f"{', which is after the moment loaded' if to_come else ''}. "
        "That is held to: it is not seated again in this game."
    )
    then = "at this moment" if to_come else "still in the replay"
    for station in emptied:
        said += (
            f" The {station}'s station, which it held {then}, is empty: another model may "
            "take it, or you."
        )
    return said


def leavings_of(world: Any) -> list[tuple[str, Any]]:
    """The leavings kept on the game, as (the station it was at, the leaving): one aboard the
    game's first ship without her name, as a leaving on her station is said."""
    from freesail.agents.agent import Leaving
    from freesail.world.hulls import world_of

    game = world_of(world)
    kept = getattr(game, "leavings_kept", None) or []
    hers = station_and_ship("", _name(getattr(game, "first_hull", None)), [])
    return [(str(k["station"]).removesuffix(hers), Leaving(**k["leaving"])) for k in kept]
