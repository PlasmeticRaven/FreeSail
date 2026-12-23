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

import math
from typing import Any

__all__ = [
    "NOT_THERE",
    "begin",
    "end",
    "given_back",
    "keep_leavings",
    "leavings_of",
    "passed_over",
]

NOT_THERE = "a ship of the save is not there in the replay"  # the loader's words are longer
LEFT = "_ships_left_out"  # on a replaying World: each ship's id, and how much is passed over
BLOCK = ("id", "name", "agents", "agent_journals", "standing_orders", "stations")


def begin(world: Any, data: dict[str, Any]) -> None:
    """The ships the save's own replay left out, for this one to leave out as far as it did."""
    left: dict[str, tuple[float, float]] = {}
    for b in data.get("left_out") or []:
        acts, inputs = left.get(str(b["id"]), (0, 0))
        left[str(b["id"])] = (max(acts, int(b["acts"])), max(inputs, int(b["inputs"])))
    world.__dict__[LEFT] = left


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
        target_of(world, {"ship": ship})
    except NotOnTheSea:
        left[ship] = (math.inf, math.inf)
        note_parting(game, tick, NOT_THERE, "", ship, sure=True)
        return True
    return False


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


def _key(left: Any) -> tuple[str, int, str]:
    return str(left.identity), int(left.tick), str(left.how)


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
    names = [_name(h) for h in [*game.hulls.values(), hull]]
    kept = [
        {"station": _station_said(str(name), _name(hull), names), "leaving": dict(vars(left))}
        for name, h in (hull.__dict__.get("agents") or {}).items()
        for left in leavings_on(h)
    ]
    if kept:
        game.leavings_kept = [*(game.leavings_kept or []), *kept]


def given_back(world: Any) -> None:
    """The leavings kept on the game, less those a station has again."""
    if world.leavings_kept:
        there = _on_stations(world)
        world.leavings_kept = [
            k for k in world.leavings_kept if _key_of(k["leaving"]) not in there
        ] or None


def _on_stations(world: Any) -> set[tuple[str, int, str]]:
    from freesail.agents.harness import harnesses_of, leavings_on

    return {_key(x) for _hull, h in harnesses_of(world) for x in leavings_on(h)}


def _key_of(leaving: dict[str, Any]) -> tuple[str, int, str]:
    from freesail.agents.agent import Leaving

    return _key(Leaving(**leaving))


def _leavings_not_there(world: Any, data: dict[str, Any], until: int) -> list[dict[str, Any]]:
    """Every leaving in the save's record to `until` that no station of the game has now: those
    its stations' acts say, those the replay kept as it let a ship go, and those the save kept on
    the game already, with what was answered since."""
    from freesail.core.acts import decode

    blocks = [*(data.get("hulls") or []), *(data.get("left_out") or [])]
    names = {str(b.get("id") or ""): str(b.get("name") or "") for b in blocks}
    known = [*names.values(), *(_name(h) for h in world.hulls.values())]
    found: dict[tuple[str, int, str], dict[str, Any]] = {}
    for a in data.get("station_acts") or []:
        state = a.get("state") or (a.get("seated") or {}).get("state") or {}
        if "agent.leavings" not in state or int(a.get("tick") or 0) > until:
            continue
        said = _station_said(
            str(a.get("station") or ""), names.get(str(a.get("ship") or ""), ""), known
        )
        for left in decode(state["agent.leavings"]) or ():
            found[_key(left)] = {"station": said, "leaving": dict(vars(left))}
    for k in [*(world.leavings_kept or []), *(data.get("leavings_kept") or [])]:
        found[_key_of(k["leaving"])] = {**k, "leaving": dict(k["leaving"])}
    there = _on_stations(world)
    return [k for key, k in found.items() if key not in there and key[1] <= until]


def leavings_of(world: Any) -> list[tuple[str, Any]]:
    """The leavings kept on the game, as (the station it was at, the leaving)."""
    from freesail.agents.agent import Leaving
    from freesail.world.hulls import world_of

    kept = getattr(world_of(world), "leavings_kept", None) or []
    return [(str(k["station"]), Leaving(**k["leaving"])) for k in kept]
