"""Guns fired in sight or hearing of a third ship (package 139, item 2).

The owner's rule (note 44, 17 December 2026): "Guns being fired anywhere in sight or
perception a notable event." Until this package a near round was written on the shooter's
log and the target's, and the far "sound of guns" on the player's ship's alone: a frigate's
captain four cables from a quarter of an hour of broadsides wrote "no gun fired that I
saw" (note 21 of 10 December), because the game told her nothing.

**What is written, and where.** On the log of every ship that keeps a lookout and is
neither the shooter nor the target (a crewed ship, the player's, and a ship at far detail
whose station is held), when a ship fires:

- `lookout.firing`, notable, when a ship **opens** (her first shot at that mark, or her
  first after the firing had ceased): who fires on whom **as far as this ship's people
  have made each out at their last look and no further**: "The sixty-four on the larboard
  bow has opened fire on the razee right ahead."; "The sail on the starboard beam is
  firing; her mark is not in sight."; "The brig on the lee bow is under fire from guns to
  the SE, not in sight."; "Guns to the SE, nothing in sight." (by night "The flashes of
  guns ..."). Inside the close-aboard mile (`lookout.SHORE_CLOSE_ABOARD_NM`, the mile of
  the land close aboard) the opening is `lookout.firing_close`, which wakes a sleeper
  (`knowledge.REACH`); beyond it a sleeper is his officer's to call.
- `lookout.firing`, routine, once a minute while it **goes on**, with the shot of the
  minute: the lines a station that asked for every line of it is woken by, and that the
  floor's bound counts (`agents.floor`).
- `lookout.firing`, notable, when it has **ceased**: no shot for `CEASED_S` (a far round's
  pair, which fires every three minutes, for `FAR_CEASED_S`).

**In sight** is the lookout's own: the sail as his last look had her (`Lookout.
sail_in_sight`, the words and the level his look made her out to), never a distance of
this module's. **In hearing** is the far action's own two distances (`far_action.
GUNS_HEARD_NM`, and `FLASHES_SEEN_NM` by night), read from there.

Ships are named as this ship's lookout names them, in the line and in its data: no id of
the game's is written. The shooter's and the target's own lines are theirs and are not
doubled here. The state (which pair was last heard firing, by this ship) is the lookout's
own (`Lookout._firing`), plain data, so a checkpoint holds it.
"""

from __future__ import annotations

from typing import Any

from freesail import units
from freesail.core.events import Severity

__all__ = ["CEASED_S", "FAR_CEASED_S", "FIRING", "FIRING_CLOSE", "minute", "note"]

FIRING = "lookout.firing"
FIRING_CLOSE = "lookout.firing_close"

# The firing has ceased when no shot of the pair has been seen or heard for this long
# (judgement: a frigate's broadside is 104 s with her full company, truth 7-135, and a
# short-handed one twice that, 208 s; five minutes without a gun is a lull a lookout would
# call, and is longer than the slowest ship's round, so that she is not said to cease and
# to open again at each).
CEASED_S = 300
# A far round's pair fires once every three minutes (`far_action.FAR_ROUND_S`): two rounds
# missed and a minute.
FAR_CEASED_S = 420


def _own_id(hull: Any) -> str:
    from freesail.combat.action import _own_id as own

    return own(hull)


def _witnesses(world: Any) -> list[Any]:
    """Every hull that keeps a lookout and writes a log a seat or a player reads: a ship
    awake (crewed, or the player's), and a ship at far detail whose station is held."""
    hulls = getattr(world, "hulls", None) or {}
    out = []
    for hull in hulls.values():
        if getattr(hull, "lookout", None) is None:
            continue
        if not getattr(hull, "awake", True) and not (hull.__dict__.get("agents") or {}):
            continue
        out.append(hull)
    return out


def _vessel(world: Any, vessel_id: str) -> Any:
    vessels = getattr(world, "vessels", None)
    try:
        return vessels.get(vessel_id)
    except Exception:  # noqa: BLE001
        return None


def _lower(words: str) -> str:
    return words[:1].lower() + words[1:]


def _perceived(hull: Any, firer: Any, target: Any) -> dict[str, Any] | None:
    """What this ship's people perceive of `firer` firing on `target`: each as the lookout's
    last look had her (None where she was not in sight), the bearing of the guns in points,
    whether it is night, and whether the guns are inside the close-aboard mile; None when
    the shooter is neither in sight nor in hearing."""
    from freesail.combat.far_action import FLASHES_SEEN_NM, GUNS_HEARD_NM
    from freesail.world.geo import bearing_and_distance
    from freesail.world.lookout import SHORE_CLOSE_ABOARD_NM

    here = getattr(hull, "position", None)
    if here is None or firer is None:
        return None
    lookout = hull.lookout
    seen_firer = lookout.sail_in_sight(str(firer.id))
    seen_target = lookout.sail_in_sight(str(target.id)) if target is not None else None
    bearing, d = bearing_and_distance(here, firer.position)
    nm = d / units.NAUTICAL_MILE
    night = str(getattr(hull, "daylight", "day") or "day") == "night"
    if seen_firer is None and nm > (FLASHES_SEEN_NM if night else GUNS_HEARD_NM):
        return None
    return {
        "firer": seen_firer,
        "target": seen_target,
        "point": units.point_name(units.deg_to_rad(bearing)),
        "night": night,
        "close": nm <= SHORE_CLOSE_ABOARD_NM,
    }


def _guns(p: dict[str, Any]) -> str:
    return "the flashes of guns" if p["night"] else "guns"


def _opening(p: dict[str, Any]) -> str:
    firer, target = p["firer"], p["target"]
    if firer and target:
        return f"{firer} has opened fire on {_lower(target)}."
    if firer:
        return f"{firer} is firing; her mark is not in sight."
    if target:
        return f"{target} is under fire from {_guns(p)} to the {p['point']}, not in sight."
    guns = _guns(p)
    return f"{guns[:1].upper()}{guns[1:]} to the {p['point']}, nothing in sight."


def _going_on(p: dict[str, Any], shots: int) -> str:
    firer, target = p["firer"], p["target"]
    n = f": {shots} shot in the minute" if shots > 0 else ""
    if firer and target:
        return f"{firer} still fires on {_lower(target)}{n}."
    if firer:
        return f"{firer} still fires{n}."
    if target:
        return f"{target} is still under fire from {_guns(p)} to the {p['point']}{n}."
    guns = _guns(p)
    return f"{guns[:1].upper()}{guns[1:]} to the {p['point']} still{n}."


def _ceased(p: dict[str, Any]) -> str:
    if p["firer"]:
        return f"{p['firer']} has ceased firing."
    return f"The guns to the {p['point']} have ceased."


def _data(p: dict[str, Any], phase: str, shots: int = 0) -> dict[str, Any]:
    data: dict[str, Any] = {
        "phase": phase,
        "firer": p["firer"],
        "target": p["target"],
        "bearing": p["point"],
    }
    if p["night"]:
        data["night"] = True
    if shots:
        data["shots"] = shots
    return data


def note(world: Any, firer_id: str, target_id: str, tick: int, shots: int = 1, far: bool = False):
    """A ship has fired at a mark this tick (`combat.action._fired_on`, a near round; `combat.
    far_action`, a far one): each third ship that sees or hears it says the opening now, and
    counts the shot for its minute's line. `far`: a far round's, whose pair fires every three
    minutes; the player's ship has the far action's own "sound of guns" for it and is told
    here only where her lookout has the shooter or the mark in sight."""
    firer = _vessel(world, str(firer_id))
    target = _vessel(world, str(target_id))
    if firer is None:
        return
    from freesail.world.hulls import players_id

    key = f"{firer_id}>{target_id}"
    silence = FAR_CEASED_S if far else CEASED_S
    try:
        players = players_id(world)
    except Exception:  # noqa: BLE001
        players = ""
    for hull in _witnesses(world):
        own = _own_id(hull)
        if own in (str(firer_id), str(target_id)):
            continue  # her own action is her own log's
        p = _perceived(hull, firer, target)
        if p is None:
            continue
        if far and own == players and not (p["firer"] or p["target"]):
            continue  # the far action's "sound of guns" is hers already
        state = hull.lookout.firing_state()
        st = state.get(key)
        if st is not None and tick - int(st["last"]) <= silence:
            st["last"] = tick
            st["shots"] = int(st["shots"]) + int(shots)
            continue
        text = _opening(p)
        state[key] = {"last": tick, "shots": 0, "said": tick, "far": bool(far)}
        hull.record(
            Severity.NOTABLE, FIRING_CLOSE if p["close"] else FIRING, text, data=_data(p, "opens")
        )


def minute(hull: Any) -> None:
    """Once a minute on a ship that keeps a lookout: the firing she has seen or heard that
    goes on, in a routine line with the minute's shot; and the firing that has ceased, in
    a notable one."""
    lookout = getattr(hull, "lookout", None)
    state = lookout.firing_state() if lookout is not None else None
    if not state:
        return
    world = hull
    tick = int(hull.clock.tick)
    for key in list(state):
        st = state[key]
        firer_id, _, target_id = key.partition(">")
        firer, target = _vessel(world, firer_id), _vessel(world, target_id)
        p = _perceived(hull, firer, target) if firer is not None else None
        silence = FAR_CEASED_S if st.get("far") else CEASED_S
        if tick - int(st["last"]) > silence:
            del state[key]
            if p is not None:  # gone out of sight and hearing meanwhile: nothing to say
                hull.record(Severity.NOTABLE, FIRING, _ceased(p), data=_data(p, "ceased"))
            continue
        shots = int(st["shots"])
        if shots <= 0 or p is None or int(st["said"]) == tick:
            continue
        st["shots"], st["said"] = 0, tick
        text = _going_on(p, 0 if st.get("far") else shots)
        hull.record(Severity.ROUTINE, FIRING, text, data=_data(p, "goes on", shots))
