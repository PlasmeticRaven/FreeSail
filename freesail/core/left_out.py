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
  (`keep_leavings`)."""

from __future__ import annotations

import dataclasses
import math
from typing import Any

__all__ = [
    "NOT_THERE",
    "aboard_one_away",
    "begin",
    "end",
    "follows",
    "given_back",
    "inputs_aboard",
    "keep_leavings",
    "keep_on_the_game",
    "leavings_of",
    "manned_anew",
    "names_of",
    "passed_over",
]

NOT_THERE = "a ship of the save is not there in the replay"  # the loader's words are longer
LEFT = "_ships_left_out"  # on a replaying World: each ship's id, and how much is passed over
LET_GO = "_ships_let_go"  # on a replaying World: the ids of those it had and is done with
NAMED = "_ships_named"  # on a replaying World: each ship's id in the save, and her name there
AWAY = "_followed_away"  # on a replaying World: the ship followed in play that is not there
HAND = (LEFT, LET_GO, NAMED, AWAY)  # what a replay keeps so while it runs, and no save
BLOCK = ("id", "name", "agents", "agent_journals", "standing_orders", "stations")


def begin(world: Any, data: dict[str, Any]) -> None:
    """The ships the save's own replay left out, for this one to leave out as far as it did."""
    left: dict[str, tuple[float, float]] = {}
    for b in data.get("left_out") or []:
        acts, inputs = left.get(str(b["id"]), (0, 0))
        left[str(b["id"])] = (max(acts, int(b["acts"])), max(inputs, int(b["inputs"])))
    world.__dict__[LEFT] = left
    # one whose number an earlier load left out: past that, the number is the ship's who has it
    # in the game played on, and hers alone is the name asked for
    named, now = names_of(data), names_of({k: data.get(k) for k in ("hulls", "hull_logs")})
    world.__dict__[NAMED] = {s: n for s, n in named.items() if s not in left} | now


def names_of(data: dict[str, Any]) -> dict[str, str]:
    """Each other ship's name in a save by her number: from her own part of it, else the
    scenario, what an earlier load left out, or the line of her being followed."""
    out: dict[str, str] = {}
    lines = [e.get("line") or {} for e in data.get("inputs") or []]
    followed = [ln.get("data") or {} for ln in lines if ln.get("kind") == "driver.follow"]
    parts = [b for k in ("hulls", "hull_logs") for b in data.get(k) or []]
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
    named = (world.__dict__.get(NAMED) or {}).get(ship)
    return not named or not _name(hull) or _name(hull) == named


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
    if not away or entry.get("ship"):
        return False
    line = entry.get("line") or {}
    seat = str(line.get("kind") or "").startswith("seat.") or (line.get("data") or {}).get("seat")
    if not ("order" in entry or "binding" in entry or seat):
        return False
    if at >= world.__dict__[LEFT].get(away, (0, 0))[1]:
        # past what an earlier load left out: the game played on, following another
        del world.__dict__[AWAY]
        return False
    return True


def inputs_aboard(data: dict[str, Any], ship: str, until: int) -> tuple[list[dict[str, Any]], bool]:
    """The save's inputs to a tick that were a ship's, those given while she was followed among
    them, and whether she was followed then. What an earlier load left out under her number was
    another's."""
    hers, followed = [], ""
    before = max(
        (int(b["inputs"]) for b in data.get("left_out") or [] if b["id"] == ship), default=0
    )
    for i, e in enumerate(data.get("inputs") or []):
        if int(e.get("tick") or 0) > until:
            break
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
    out = {"id": ship} | {k: found[k] for k in BLOCK if k in found}
    out["agents"] = [
        {**r, "transcript": _to(r.get("transcript"), until)} for r in out.get("agents") or []
    ]
    journals = out.get("agent_journals") or {}
    out["agent_journals"] = {n: _to(entries, until) for n, entries in journals.items()}
    return out


def end(world: Any, data: dict[str, Any], by_acts: bool) -> None:
    """The replay at its end: what it left out, and the leavings it has not, kept on the game."""
    until = int(world.clock.tick)
    for key in (LET_GO, NAMED, AWAY):
        world.__dict__.pop(key, None)
    left = world.__dict__.pop(LEFT, None) or {}
    here = {s for s, (n, _i) in left.items() if n == math.inf}
    record = world.station_acts
    if left and not by_acts and record is not None:
        # (a replay by the acts has put each in the record as it passed it over)
        hers = [
            dict(a)
            for i, a in enumerate(data.get("station_acts") or [])
            if i < left.get(str(a.get("ship") or ""), (0, 0))[0] and int(a["tick"]) <= until
        ]
        record[:] = sorted(
            [*record, *hers], key=lambda a: (int(a["tick"]), int(a.get("after_inputs") or 0))
        )
    acts, inputs = len(record or ()), len(world.inputs)
    kept = [
        {**b, "acts": min(int(b["acts"]), acts), "inputs": min(int(b["inputs"]), inputs)}
        for b in data.get("left_out") or []
    ]
    kept += [{**_block(data, s, until), "acts": acts, "inputs": inputs} for s in sorted(here)]
    world.left_out = kept or None
    world.leavings_kept = _leavings_not_there(world, data, until) or None


Key = tuple[str, int, str, bool]


def _key(left: Any) -> Key:
    return str(left.identity), int(left.tick), str(left.how), bool(left.final)


def _station_said(station: str, ship: str, names: Any) -> str:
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
    for name, h in (hull.__dict__.get("agents") or {}).items():
        keep_on_the_game(hull, str(name), leavings_on(h))


def keep_on_the_game(hull: Any, station: str, leavings: Any) -> None:
    """Leavings of a station aboard the hull, kept on the game."""
    from freesail.world.hulls import world_of

    game = world_of(hull)
    said = _station_said(station, _name(hull), [_name(h) for h in [*game.hulls.values(), hull]])
    kept = [{"station": said, "leaving": dict(vars(left))} for left in leavings]
    if kept:
        game.leavings_kept = [*(game.leavings_kept or []), *kept]


def given_back(world: Any) -> None:
    """The leavings kept on the game, less those a station has again."""
    if world.leavings_kept:
        world.leavings_kept = _less_those_there(world, world.leavings_kept) or None


def _less_those_there(world: Any, kept: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Of leavings kept on the game, those no station has. One that a station has is let go,
    and what was answered to the question put again since is given to the station's, or the
    question was put once more."""
    from freesail.agents.harness import harnesses_of, leavings_on

    said = {_key_of(k["leaving"]): str(k["leaving"].get("asked") or "") for k in kept}
    there: set[Key] = set()
    for _hull, h in harnesses_of(world):
        there |= {_key(x) for x in leavings_on(h)}
        mine = h.agent.leavings
        if any(said.get(_key(x)) and not x.asked for x in mine):
            h.agent.leavings = tuple(
                dataclasses.replace(x, asked=x.asked or said.get(_key(x), "")) for x in mine
            )
    return [k for k in kept if _key_of(k["leaving"]) not in there]


def _key_of(leaving: dict[str, Any]) -> Key:
    from freesail.agents.agent import Leaving

    return _key(Leaving(**leaving))


def _leavings_not_there(world: Any, data: dict[str, Any], until: int) -> list[dict[str, Any]]:
    """Every leaving in the save's record to `until` that no station of the game has now: those
    its stations' acts say, those the replay kept as it let a ship go, and those the save kept on
    the game already, with what was answered since."""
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
        if "agent.leavings" not in state or int(a.get("tick") or 0) > until:
            continue
        said = _station_said(
            str(a.get("station") or ""), aboard(str(a.get("ship") or ""), i), known
        )
        for left in decode(state["agent.leavings"]) or ():
            found[_key(left)] = {"station": said, "leaving": dict(vars(left))}
    for k in [*(world.leavings_kept or []), *(data.get("leavings_kept") or [])]:
        found[_key_of(k["leaving"])] = {**k, "leaving": dict(k["leaving"])}
    return _less_those_there(world, [k for key, k in found.items() if key[1] <= until])


def leavings_of(world: Any) -> list[tuple[str, Any]]:
    """The leavings kept on the game, as (the station it was at, the leaving)."""
    from freesail.agents.agent import Leaving
    from freesail.world.hulls import world_of

    kept = getattr(world_of(world), "leavings_kept", None) or []
    return [(str(k["station"]), Leaving(**k["leaving"])) for k in kept]
