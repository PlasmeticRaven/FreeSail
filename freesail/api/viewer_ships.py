"""The ships in sight, served for the WebGL view to draw (package 135, step 6).

The WebGL pilot's route (`GET /api/pilot/ships`, `freesail/ui/pilot_ships.py` at 409042f) moved
into the game's snapshot as `ships`, under the rule of the lead's nudges 165 and 203: what can be
seen is drawn where it truly lies from her, and nothing served pairs an identity the chart knows
(a ship's name not yet made out among them) with its true offset from her.

What is served of each, the nearest first:
- only the sails the lookout has in sight (`the strangers`), and of them the nearest
  `SHIPS_SERVED`, the most the page draws (the pilot's page's `SHIPS_MAX`);
- where she truly lies from her, in her own axes: `at`, metres ahead and to starboard, and
  `range_m`; her heading less hers and her heel. A ship seen is seen (rule 1);
- `key`, a key of her own for this World, drawn at random when she is first served, never her
  id: a vessel's id is often her name (the naval cruise's `lark`), and her name is served only
  as the lookout has made it out (`name`, the reading's own), with her `made_out` level;
- what the deck can see of her (`snap`, in the snapshot's own shape): her sails and spars, her
  guns and the rounds they fired, her shot holes, the apparent wind at her; her lines within
  `LINES_M` and her flags within `FLAGS_M` (the pilot's distances, the lead's nudge 203); her
  lights and her night signals as she shows them, with neither their book nor their meaning
  (the lead's ruling 8: reading a signal is a station's work with its book);
- her length and natural roll period, for riding the drawn sea.

Never a place on the globe: no latitude or longitude, no port, berth or destination of hers, no
words but those of what she shows. Her drawing is served by her key while she is in sight
(`graph_of`). A ship awake is read from her hull as her own snapshot reads her; a ship asleep
from a copy of her ship loaded from her file and set by her far body's word, as the pilot's
(`_Copies`). Nothing of the world is changed; the keys and copies are kept beside the World,
never in it.
"""

from __future__ import annotations

import math
import secrets
import weakref
from types import SimpleNamespace
from typing import Any

from freesail.api import queries, viewer_flags, viewer_guns

SHIPS_SERVED = 4  # the pilot page's SHIPS_MAX: the nearest four are drawn, and served
LINES_M = 1_500.0  # her lines within this (the pilot's distance, nudge 203)
FLAGS_M = 4_000.0  # her flags and hoists within this (the pilot's distance, nudge 203)

_KEYS: weakref.WeakKeyDictionary[Any, dict[str, str]] = weakref.WeakKeyDictionary()
_COPIES: weakref.WeakKeyDictionary[Any, _Copies] = weakref.WeakKeyDictionary()


def key_of(world: Any, vessel_id: str) -> str:
    """The key of hers that this World serves, drawn once, at random: `sail-` and eight hex
    digits. The same vessel is the same key for as long as the World lives."""
    keys = _KEYS.setdefault(world, {})
    key = keys.get(vessel_id)
    if key is None:
        taken = set(keys.values())
        key = f"sail-{secrets.token_hex(4)}"
        while key in taken:
            key = f"sail-{secrets.token_hex(4)}"
        keys[vessel_id] = key
    return key


def _vessel_of_key(world: Any, key: str) -> str | None:
    for vid, k in (_KEYS.get(world) or {}).items():
        if k == key:
            return vid
    return None


def _heading_rad(body: Any) -> float:
    """A body's heading in radians from north: her readings' where she has them."""
    try:
        return float(body.readings["heading"])
    except Exception:  # noqa: BLE001 - a far body has no readings
        return math.radians(float(getattr(body, "heading_deg", 0.0) or 0.0))


def relative_place(own_pos: Any, own_heading: float, pos: Any) -> tuple[list[float], float]:
    """Where `pos` lies from `own_pos`, in her own axes: [ahead, starboard] in metres, and the
    distance; by the great circle's bearing and distance (`geo`), as the pilot's."""
    from freesail.world.geo import bearing_and_distance

    bearing, dist = bearing_and_distance(own_pos, pos)
    rel = math.radians(bearing) - own_heading
    return [dist * math.cos(rel), dist * math.sin(rel)], dist


def _locker(vessel: Any) -> Any:
    """Her signal locker as it stands, never made; for a vessel with none, one of her colours
    alone, kept by nobody (the pilot's)."""
    from freesail.world.signals import Colours, Locker

    locker = getattr(vessel, "signals", None)
    if locker is not None:
        return locker
    return Locker(
        colours=Colours(
            state="shown" if getattr(vessel, "shows_colours", True) else "none",
            nation=str(getattr(vessel, "nation", "") or ""),
            adjective=str(getattr(vessel, "nation_adjective", "") or ""),
            flag=str(getattr(vessel, "flag", "") or ""),
        )
    )


def shown_signals(ship: Any) -> list[dict[str, Any]]:
    """Her night signals as she shows them: `viewer_flags.night_signals`, the words of what is
    shown or fired and when, with neither the book nor the meaning (the lead's ruling 8)."""
    return [
        {k: v for k, v in s.items() if k not in ("book", "meaning", "key")}
        for s in viewer_flags.night_signals(ship)
    ]


def _sails(ship: Any, state_of: Any) -> list[dict[str, Any]]:
    from freesail.evolutions.scripts import lateens_shifting

    shifting = lateens_shifting(ship)
    return [
        {
            "id": s.id,
            "class": s.cls,
            "state": state_of(s),
            "reefs": s.reefs,
            "backed": s.backed,
            "shivering": s.shivering,
            "sheet_angle": s.sheet_angle,
            "lug_side": queries._lug_side(ship, s),
            **queries._only_when_true(s, "yard_lowered"),
            **({"shifting": True} if s.id in shifting else {}),
            **queries._settee_sheet_side(ship, s),
        }
        for s in ship.sails.values()
    ]


def _rig(ship: Any, state_of: Any, near: bool) -> dict[str, Any]:
    """Her sails, spars and (within `LINES_M`) lines, in the snapshot's shape (the pilot's)."""
    return {
        "sails": _sails(ship, state_of),
        "spars": [
            {
                "id": s.id,
                "class": s.cls,
                "state": queries._spar_state(s),
                "condition": s.condition,
                "brace_angle": s.brace_angle,
                "rigged_out": s.rigged_out,
            }
            for s in ship.spars.values()
        ],
        "lines": [
            {"id": ln.id, "class": ln.cls, "state": ln.state.value, "hauled": ln.hauled}
            for ln in ship.lines.values()
        ]
        if near
        else [],
    }


def _seen(world: Any, ship: Any, snap: dict[str, Any], range_m: float) -> dict[str, Any]:
    """Her flags within `FLAGS_M`, and her lights and night signals, as she shows them."""
    near = range_m <= FLAGS_M
    snap["flags"] = viewer_flags.flags(world, ship) if near else []
    snap["hoists"] = viewer_flags.hoists(world, ship) if near else []
    snap["dressed"] = viewer_flags.dressed(world, ship) if near else []
    snap["lights"] = viewer_flags.lights(ship)
    snap["night_signals"] = shown_signals(ship)
    return snap


def _awake_snap(world: Any, hull: Any, range_m: float) -> dict[str, Any]:
    """What the deck can see of a ship awake, from her hull, in the snapshot's shape."""
    ship = hull.ship
    r = hull.readings
    out: dict[str, Any] = {
        "ship": {"heading": r["heading"], "heel": r["heel"], "tack": ship.dyn.tack},
        "wind": {
            "apparent_angle": r["apparent_wind_angle"],
            "apparent_speed": r["apparent_wind_speed"],
            "mean_speed": world.wind.speed,
        },
    }
    out.update(_rig(ship, lambda s: r.value("sail", s.id)["state"], range_m <= LINES_M))
    action = queries._action_entries(hull, ship)
    for k in ("guns", "rounds", "damage"):
        out[k] = action[k]
    return _seen(world, ship, out, range_m)


class _Copies:
    """A copy of each far ship's rig, loaded from her file once and set by her far body's word
    at each asking; the world's own ships never touched (the pilot's `FarCopies`)."""

    def __init__(self) -> None:
        self.ships: dict[str, Any] = {}

    def ship_of(self, vessel: Any) -> Any:
        from freesail.ship.loader import load_ship

        key = f"{vessel.id}|{vessel.ship_file}|{getattr(vessel, 'fit', '') or ''}"
        ship = self.ships.get(key)
        if ship is None:
            try:
                ship = load_ship(vessel.ship_file, fit=(getattr(vessel, "fit", "") or None))
            except Exception:  # noqa: BLE001 - a vessel with no ship file to draw
                return None
            self.ships[key] = ship
        return ship

    def snap(self, world: Any, vessel: Any, range_m: float) -> dict[str, Any] | None:
        """What the deck can see of a far ship: her copy's sail set by her far body's word
        (`crews._set_sail`, the promotion's rule), trimmed to the wind at her heading;
        unheeled, her guns housed, her hull whole."""
        from freesail.world.crews import _set_sail

        ship = self.ship_of(vessel)
        if ship is None:
            return None
        heading = math.radians(float(vessel.heading_deg))
        ship.dyn.heading = heading
        ship.dyn.u = float(vessel.speed_kn) * 1852.0 / 3600.0
        _set_sail(SimpleNamespace(ship=ship, wind=world.wind), str(vessel.sail_state))
        theta = math.atan2(
            math.sin(world.wind.direction_from - heading),
            math.cos(world.wind.direction_from - heading),
        )
        ship.extra["signals"] = _locker(vessel)
        out: dict[str, Any] = {
            "ship": {
                "heading": heading,
                "heel": 0.0,
                "tack": "starboard" if theta >= 0.0 else "larboard",
            },
            "wind": {
                "apparent_angle": float(getattr(ship.dyn, "apparent_wind_angle", theta) or theta),
                "apparent_speed": float(world.wind.speed),
                "mean_speed": float(world.wind.speed),
            },
        }
        out.update(_rig(ship, queries._sail_state, range_m <= LINES_M))
        out["guns"] = viewer_guns.snapshot_guns(ship.guns.values(), ())
        out["rounds"] = []
        out["damage"] = {"holes": []}
        return _seen(world, ship, out, range_m)


def _copies(world: Any) -> _Copies:
    copies = _COPIES.get(world)
    if copies is None:
        copies = _COPIES[world] = _Copies()
    return copies


def _in_sight(world: Any) -> list[tuple[dict[str, Any], Any]]:
    """The lookout's sails in sight with their vessels, nearest first (`the strangers`)."""
    vessels = getattr(world, "vessels", None)
    if vessels is None:
        return []
    try:
        items = (world.readings["strangers"] or {}).get("items", [])
    except Exception:  # noqa: BLE001 - a world with no lookout has none in sight
        return []
    out = []
    for item in items:
        vessel = vessels.get(item["id"])
        if vessel is not None and getattr(vessel, "position", None) is not None:
            out.append((item, vessel))
    return out


def ships(world: Any) -> list[dict[str, Any]]:
    """The snapshot's `ships`: each sail in sight, the nearest `SHIPS_SERVED`, as above; none on
    the plane, for an observer with no hull followed, or with no lookout."""
    own_pos = getattr(world, "position", None)
    if own_pos is None or getattr(world, "is_observer", False):
        return []
    own_heading = _heading_rad(world)
    out: list[dict[str, Any]] = []
    for item, vessel in _in_sight(world):
        if len(out) >= SHIPS_SERVED:
            break
        hull = getattr(vessel, "crew", None)
        awake = hull is not None and getattr(hull, "awake", False)
        at, dist = relative_place(own_pos, own_heading, hull.position if awake else vessel.position)
        snap = _awake_snap(world, hull, dist) if awake else _copies(world).snap(world, vessel, dist)
        if snap is None:
            continue
        body = hull.ship if awake else _copies(world).ship_of(vessel)
        from freesail.physics.motion import Particulars

        particulars = Particulars.of(body) if body is not None else Particulars()
        entry: dict[str, Any] = {
            "key": key_of(world, vessel.id),
            "made_out": int(item.get("made_out", 0) or 0),
            "at": [round(at[0], 1), round(at[1], 1)],
            "range_m": round(dist, 1),
            "heading": snap["ship"]["heading"] - own_heading,
            "heel": snap["ship"]["heel"],
            "snap": snap,
            "roll_period_s": round(particulars.roll_period_s, 2),
            "length_m": round(particulars.length_m, 2),
        }
        if item.get("name"):
            entry["name"] = str(item["name"])  # as the lookout has made it out (package 95)
        out.append(entry)
    return out


def graph_of(world: Any, key: str) -> dict[str, Any] | None:
    """Her drawing (`queries.ship_graph`) by the key this World serves her under, only while she
    is in sight; None for any other key."""
    vid = _vessel_of_key(world, key)
    if vid is None:
        return None
    for _item, vessel in _in_sight(world)[:SHIPS_SERVED]:
        if vessel.id != vid:
            continue
        hull = getattr(vessel, "crew", None)
        awake = hull is not None and getattr(hull, "awake", False)
        ship = hull.ship if awake else _copies(world).ship_of(vessel)
        return queries.ship_graph(ship) if ship is not None else None
    return None
