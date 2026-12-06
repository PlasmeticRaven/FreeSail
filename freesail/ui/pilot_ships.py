"""The WebGL pilot's ships in sight (package 90, experiment (e); on the pilot's branch alone,
never merged).

The browser game's server (`freesail.ui.server`) with one more flag, `--pilot-ships`, under
which the page is also served what the deck can see of each sail in sight and where she truly
lies from the ship followed (the owner's V-g16 and V-g17: "If the player could see another
ship with their eyes, or the land, ... I don't have a problem with the 'true position' being
represented"):

- `GET /api/pilot/ships`: each sail in sight, as the lookout lists her (`the strangers`, by her
  vessel's id), nearest first: what the glass has made out of her (`made_out`, the lookout's
  level); her true place from the ship followed in the followed ship's own axes (`at`: metres
  ahead and to starboard, and `range_m`); her heading less the followed ship's (`heading`,
  radians) and her heel; her lights (her locker's `lights`); and `snap`, what of her the deck can
  see, in the shape of the game's own snapshot (`queries.snapshot`), for the page's skeleton:
  her sails set and their yards braced, her lines, her guns and the rounds they have fired, her
  shot holes, her colours and the signals she flies, and the apparent wind at her; and her night
  signals (`signals`: below). And the coast's true place from her: the metres north and east from
  her to the middle of the pilot's piece of coast (`client/coast-cartagena.json`'s box), where it
  is within `COAST_REACH_M`. And the followed ship's own lights and night signals (`own`,
  experiment (g), the owner's V-g21), which the game's snapshot leaves out.
- A ship's night signals: each signal of the night's book, the fog's, and the private signal and
  its reply, that she has made and not hauled down, with the words of what is shown or fired
  (`Entry.show`, `Entry.fire`, the private table's), its book, its meaning, when it was made and
  when it breaks out (`signals`); the page draws what the words show, on the game's clock. The
  viewer's ruling of 2026-11-11 served no ship's signals but the followed ship's own; this serves
  the others' too, as V-g16 and V-g21 ask, on the pilot's branch alone.
- `GET /api/pilot/ships/{id}/graph`: her drawing (`queries.ship_graph`), once.

What the page is served of her:
- A ship awake (her hull's physics running: within `ships.NEAR_DETAIL_NM` and kept crewed) is
  read from her hull as the followed ship's snapshot reads hers.
- A ship asleep, or with no hull, has no rig of her own in the world: a copy of her ship is
  loaded from her file here (kept per vessel) and her sail set on it by the far body's word
  (`crews._set_sail`'s rule, the promotion's), trimmed to the wind at her heading; unheeled, her
  guns housed, her hull whole. Nothing of the world is changed.

Never the followed ship's position: the page is given each thing's place from her, in her own
axes, and no latitude or longitude of hers, nor any other ship's. All of it is read under the
driver's lock.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from fastapi import APIRouter, HTTPException

from freesail.api import queries, viewer_flags, viewer_guns
from freesail.evolutions.scripts import lateens_shifting
from freesail.physics.integrate import water_velocity
from freesail.physics.motion import Particulars
from freesail.ship.graph import Ship
from freesail.ui.server import (
    CLIENT_DIR,
    Driver,
    create_app,
    elsewhere_words,
    prepare_game,
    say_to_terminal,
    server_parser,
)

PILOT_FLAG = "--pilot-ships"
# the pilot's piece of coast, whose middle the coast's place is served from (V-g17)
COAST_FILE = "coast-cartagena.json"
COAST_REACH_M = 60_000.0  # judgement: the coast's middle served within about 32 miles
M_PER_DEG = 111_120.0  # the page's own flat measure (`shipgl.js`'s M_PER_DEG)


def _heading_rad(body: Any) -> float:
    """A body's heading in radians from north: her readings' where she has them."""
    try:
        return float(body.readings["heading"])
    except Exception:  # noqa: BLE001 - a far body has no readings
        return math.radians(float(getattr(body, "heading_deg", 0.0) or 0.0))


def relative_place(own_pos: Any, own_heading: float, pos: Any) -> tuple[list[float], float]:
    """Where `pos` lies from `own_pos`, in the followed ship's own axes: [ahead, starboard] in
    metres, and the distance; by the great circle's bearing and distance (`geo`)."""
    from freesail.world.geo import bearing_and_distance

    bearing, dist = bearing_and_distance(own_pos, pos)
    rel = math.radians(bearing) - own_heading
    return [dist * math.cos(rel), dist * math.sin(rel)], dist


def coast_place(own_pos: Any, client_dir: Path = CLIENT_DIR) -> dict[str, float] | None:
    """The metres north and east from her true position to the middle of the pilot's piece of
    coast, by the page's own flat measure, within COAST_REACH_M; None without the file."""
    try:
        box = json.loads((Path(client_dir) / COAST_FILE).read_text(encoding="utf-8"))["box"]
    except Exception:  # noqa: BLE001 - no coast to place
        return None
    lat = (float(box["south"]) + float(box["north"])) / 2.0
    lon = (float(box["west"]) + float(box["east"])) / 2.0
    north = (lat - own_pos.lat_deg) * M_PER_DEG
    east = (lon - own_pos.lon_deg) * M_PER_DEG * math.cos(math.radians(own_pos.lat_deg))
    if math.hypot(north, east) > COAST_REACH_M:
        return None
    return {"north_m": round(north, 1), "east_m": round(east, 1)}


def _locker(vessel: Any) -> Any:
    """Her signal locker as it stands, never made (`signals.vessel_locker` makes one on the
    vessel); for a vessel with none, one of her colours alone, kept by nobody."""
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


# the books whose signals are shown by lights, fires, rockets or guns (`Hoist.shown`)
NIGHT_BOOKS = ("night", "fog", "private", "reply")


def night_signals(locker: Any) -> list[dict[str, Any]]:
    """A locker's night signals made and not hauled down (`Locker.flying`), each with the words
    of what is shown or fired, its book and meaning, when it was made and when it breaks out;
    a private signal or its reply only when shown by lights or fire (by day it is flags, served
    as flags). The locker is read, never made; one bent on and never run up is left out."""
    from freesail.world.signals import NOT_YET

    out: list[dict[str, Any]] = []
    for h in getattr(locker, "flying", None) or ():
        if h.book not in NIGHT_BOOKS or not h.shown or h.down is not None:
            continue
        if h.breaks_out >= NOT_YET:
            continue
        low = h.shown.lower()
        if h.book in ("private", "reply") and "light" not in low and "false fire" not in low:
            continue
        out.append(
            {
                "key": h.key,
                "book": h.book,
                "shown": h.shown,
                "meaning": h.meaning,
                "since": h.since,
                "breaks_out": h.breaks_out,
            }
        )
    return out


def own_lights(world: Any) -> dict[str, Any]:
    """The followed ship's own lights and night signals, from her locker as it stands (never
    made: a ship that has never had one shows none)."""
    extra = getattr(getattr(world, "ship", None), "extra", None)
    locker = extra.get("signals") if isinstance(extra, dict) else None
    return {
        "lights": str(getattr(locker, "lights", "none") or "none"),
        "signals": night_signals(locker),
    }


# The drawn sea's trains carried from asking to asking (experiment (h), mended for the owner's
# V-g36): each train's height, period and bearing eased toward the served over SEA_EASE_S of
# the game's time (judgement: the engine moves the wind sea once a game minute, by a little); a
# swell within CROSS_SEA_RAD of the wind sea the same water, the greater drawn alone, as the
# engine counts it (the page's own rule before, now here so that the change is eased too). The
# page carries each train on between askings by the same rule (`ShipGL.trainsAt`), so that each
# asking finds the page where the server has come to: SEA_NODES and SEA_WEIGHTS are the five
# points of Gauss and Legendre over which both sum her run, and must match the page's.
SEA_EASE_S = 20.0
CROSS_SEA_RAD = math.radians(5 * 11.25)
SEA_TRAINS = ("sea", "swell")
SEA_PERIOD_S = 8.0  # a train's period before any is served (judgement; its height is nil then)
SEA_MOTION = ("roll_deg", "heave_m", "roll_period_s")  # her motion as the engine serves it
_GL_X, _GL_W = (0.9061798459386640, 0.5384693101056831), (0.2369268850561891, 0.4786286704993665)
SEA_NODES = (-_GL_X[0], -_GL_X[1], 0.0, _GL_X[1], _GL_X[0])
SEA_WEIGHTS = (_GL_W[0], _GL_W[1], 0.5688888888888889, _GL_W[1], _GL_W[0])


def _bearing_between(a: float, b: float) -> float:
    return math.atan2(math.sin(a - b), math.cos(a - b))


def _train_targets(served: dict[str, float]) -> dict[str, dict[str, float | None]]:
    """Each train's height, period and bearing as served, the crossing rule applied."""
    m = {name: max(float(served[f"{name}_m"] or 0.0), 0.0) for name in SEA_TRAINS}
    crossing = abs(_bearing_between(served["swell_from"], served["sea_from"])) > CROSS_SEA_RAD
    if not crossing:
        m["sea" if m["swell"] > m["sea"] else "swell"] = 0.0
    out: dict[str, dict[str, float | None]] = {}
    for name in SEA_TRAINS:
        period = float(served[f"{name}_period_s"] or 0.0)
        out[name] = {
            "m": m[name],
            "period_s": period if period > 0 else None,
            "from": float(served[f"{name}_from"] or 0.0),
        }
    return out


def train_carried(tr: dict[str, float], tau: float, way: tuple[float, float]) -> dict[str, float]:
    """A train `tr` carried on `tau` seconds of the game's time at her way over the ground `way`
    (m/s north and east), as the page carries it (`ShipGL.trainsAt`, the same rule): its height
    (`m`), period and bearing (`from`) eased toward their targets (`m_to`, `period_to`,
    `from_to`) by e = exp(-tau / ease_s); its peak frequency summed over the time (`omega`), in
    closed form; and its square summed along her way, along the train's bearing (`p`) and
    across it (`q`), over the five points."""
    big_e, vn, ve = tr["ease_s"], way[0], way[1]
    e = math.exp(-tau / big_e)
    t_to, d_per = tr["period_to"], tr["period_s"] - tr["period_to"]
    turn = _bearing_between(tr["from_to"], tr["from"])
    out = dict(tr)
    out["omega"] = tr["omega"] + (2 * math.pi / t_to) * (
        tau + big_e * math.log((t_to + d_per * e) / (t_to + d_per))
    )
    p, q = tr["p"], tr["q"]
    for x, w in zip(SEA_NODES, SEA_WEIGHTS, strict=True):
        s = tau * (1 + x) / 2
        es = math.exp(-s / big_e)
        wp = 2 * math.pi / (t_to + d_per * es)
        f = tr["from"] + turn * (1 - es)
        k = w * tau / 2 * wp * wp
        p += k * (math.cos(f) * vn + math.sin(f) * ve)
        q += k * (math.cos(f) * ve - math.sin(f) * vn)
    out["p"], out["q"] = p, q
    out["m"] = tr["m_to"] + (tr["m"] - tr["m_to"]) * e
    out["period_s"] = t_to + d_per * e
    out["from"] = (tr["from"] + turn * (1 - e)) % (2 * math.pi)
    return out


class SeaCarry:
    """One game's drawn sea (the owner's V-g36): each train's height (`m`), period and bearing
    (`from`) eased toward the served (`m_to`, `period_to`, `from_to`), and three sums from which
    the page has each of its waves' phase at her middle (`ShipGL.wavesOf`, `trainsAt`): the
    train's peak frequency summed over the game's time (`omega`, radians), and its square
    summed along her way over the ground, along the train's bearing and across it (`p`, `q`);
    and her heavier roll, her heave and her roll period (`motion`: SEA_MOTION, each with its
    target `<name>_to`), to which the page scales her motion, eased by the same rule. Each
    asking carries every train and her motion on from the asking before by that asking's
    targets and way (`train_carried`), as the page carries them between askings, then takes the
    new served values as its targets: a new asking takes up where the page had come to, and a
    change of the sea or of her motion moves the drawn sea and her rolling a little at a time,
    never at once. Nothing is counted from where or when the game began, and nothing of her
    place."""

    def __init__(self) -> None:
        self.tick: int | None = None
        self.way = (0.0, 0.0)
        self.trains: dict[str, dict[str, float]] = {}
        self.motion: dict[str, float] = {}

    def carried(
        self, tick: int, served: dict[str, float], way: list[float] | None
    ) -> dict[str, Any]:
        targets = _train_targets(served)
        if self.tick is None or tick < self.tick:
            self.trains = {}
            for name, t in targets.items():
                m, per, frm = float(t["m"] or 0.0), t["period_s"] or SEA_PERIOD_S, t["from"]
                self.trains[name] = {"m": m, "period_s": per, "from": float(frm or 0.0)}
                self.trains[name].update(ease_s=SEA_EASE_S, omega=0.0, p=0.0, q=0.0)
            self.motion = {name: float(served[name]) for name in SEA_MOTION}
            self.motion["ease_s"] = SEA_EASE_S
        else:
            dt = float(tick - self.tick)
            for name, tr in self.trains.items():
                self.trains[name] = train_carried(tr, dt, self.way)
            e = math.exp(-dt / SEA_EASE_S)
            for name in SEA_MOTION:
                to = self.motion[f"{name}_to"]
                self.motion[name] = to + (self.motion[name] - to) * e
        for name, tr in self.trains.items():
            t = targets[name]
            tr["m_to"] = float(t["m"] or 0.0)
            tr["period_to"] = t["period_s"] or tr["period_s"]
            tr["from_to"] = float(t["from"] or 0.0)
        for name in SEA_MOTION:
            self.motion[f"{name}_to"] = float(served[name])
        self.tick = tick
        self.way = (float(way[0]), float(way[1])) if way else (0.0, 0.0)
        return {
            "trains": {name: dict(tr) for name, tr in self.trains.items()},
            "motion": dict(self.motion),
        }


def own_sea(world: Any, carry: SeaCarry | None = None) -> dict[str, Any] | None:
    """The sea about her and her motion as the engine has them (experiment (h), the owner's
    V-g27 and V-g29), which the game's snapshot gives only as words and two angles: the wind
    sea's and the swell's heights (m), bearings (radians true, from) and periods (s); her roll,
    pitch and heave as `physics.motion` keeps them (the heavier rolls of the watch, no phase),
    her natural roll period and her waterline length; the battery's order to fire on the roll
    ("up", "down" or None); the game's seed; her way over the ground (`run_ms`: metres a second
    north and east, her leeway and the stream's set with her headway); and the trains and her
    motion as this game's `carry` has them (`trains`, `motion`, the owner's V-g36), from which
    the page draws the waves fixed in the water as she sails through them, and her motion on
    them. None without the sea."""
    sea, motion = getattr(world, "sea", None), getattr(world, "motion", None)
    if sea is None or motion is None:
        return None
    r, m = sea.reading(), motion.reading()
    extra = getattr(getattr(world, "ship", None), "extra", None)
    battery = extra.get("battery") if isinstance(extra, dict) else None
    way = _ground_way(getattr(world, "ship", None))
    out: dict[str, Any] = {
        "seed": getattr(world, "seed", 0),
        "run_ms": way,
        "words": r.words,
        "height_m": round(r.height_m, 2),
        "sea_m": round(r.sea_m, 2),
        "sea_from": r.sea_from_rad,
        "sea_period_s": round(sea.sea_period_s, 2),
        "swell_m": round(r.swell_m, 2),
        "swell_from": r.swell_from_rad,
        "swell_period_s": round(r.swell_period_s, 2),
        "roll_deg": round(m.roll_deg, 2),
        "pitch_deg": round(m.pitch_deg, 2),
        "heave_m": round(m.heave_m, 2),
        "roll_period_s": round(m.roll_period_s, 2),
        "length_m": round(motion.particulars.length_m, 2),
        "roll_doctrine": getattr(battery, "roll_doctrine", None),
    }
    if carry is not None:
        served = {
            "sea_m": r.sea_m,
            "sea_from": r.sea_from_rad,
            "sea_period_s": sea.sea_period_s,
            "swell_m": r.swell_m,
            "swell_from": r.swell_from_rad,
            "swell_period_s": r.swell_period_s,
            "roll_deg": m.roll_deg,
            "heave_m": m.heave_m,
            "roll_period_s": m.roll_period_s,
        }
        out.update(carry.carried(world.clock.tick, served, way))
    return out


def _ground_way(ship: Any) -> list[float] | None:
    """Her way over the ground, metres a second north and east, as the world's dealings take
    it (`Dealings._ground_velocity`): her headway and leeway in the water and the water's own
    set; None for a body without them."""
    dyn = getattr(ship, "dyn", None)
    if dyn is None:
        return None
    wx, wy = water_velocity(ship)
    ex, ey = math.sin(dyn.heading), math.cos(dyn.heading)
    return [round(dyn.u * ey - dyn.v * ex + wy, 4), round(dyn.u * ex + dyn.v * ey + wx, 4)]


def _sails(ship: Ship, state_of: Any) -> list[dict[str, Any]]:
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


def _rig(ship: Ship, state_of: Any) -> dict[str, Any]:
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
        ],
    }


def awake_snap(world: Any, hull: Any) -> dict[str, Any]:
    """What the deck can see of a ship awake, from her hull, in the snapshot's shape."""
    ship = hull.ship
    r = hull.readings
    out: dict[str, Any] = {
        "tick": world.clock.tick,
        "ship": {
            "name": ship.name,
            "heading": r["heading"],
            "heel": r["heel"],
            "tack": ship.dyn.tack,
        },
        "wind": {
            "apparent_angle": r["apparent_wind_angle"],
            "apparent_speed": r["apparent_wind_speed"],
            "mean_speed": world.wind.speed,
        },
    }
    out.update(_rig(ship, lambda s: r.value("sail", s.id)["state"]))
    out.update(queries._action_entries(hull, ship))
    return out


class FarCopies:
    """A copy of each far ship's rig, loaded from her file once (`loader.load_ship`) and set
    by her far body's word at each asking; the world's own ships never touched."""

    def __init__(self) -> None:
        self.ships: dict[str, Ship] = {}

    def ship_of(self, vessel: Any) -> Ship | None:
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

    def snap(self, world: Any, vessel: Any) -> dict[str, Any] | None:
        """What the deck can see of a far ship: her copy's sail set by her far body's word
        (`crews._set_sail`, at the promotion's rule), trimmed to the wind at her heading."""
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
            "tick": world.clock.tick,
            "ship": {
                "name": ship.name,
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
        out.update(_rig(ship, queries._sail_state))
        out["guns"] = viewer_guns.snapshot_guns(ship.guns.values(), ())
        out["damage"] = {"holes": []}
        out["flags"] = viewer_flags.flags(world, ship)
        out["hoists"] = viewer_flags.hoists(world, ship)
        out["dressed"] = viewer_flags.dressed(world, ship)
        return out


def ships_in_sight(world: Any, far: FarCopies, carry: SeaCarry | None = None) -> dict[str, Any]:
    """`GET /api/pilot/ships`: each sail in sight and the coast's place, from her truth; and
    the sea and her motion (`own.sea`, experiment (h)), its trains carried by this game's
    `carry`."""
    own_pos = getattr(world, "position", None)
    out: dict[str, Any] = {"tick": world.clock.tick, "ships": [], "coast": None}
    out["own"] = own_lights(world)
    out["own"]["sea"] = own_sea(world, carry)
    if own_pos is None:
        return out  # on the plane: no sphere to place them on
    own_heading = _heading_rad(world)
    out["coast"] = coast_place(own_pos)
    vessels = getattr(world, "vessels", None)
    items = (world.readings["strangers"] or {}).get("items", [])
    for item in items:
        vessel = vessels.get(item["id"]) if vessels is not None else None
        if vessel is None or getattr(vessel, "position", None) is None:
            continue
        hull = getattr(vessel, "crew", None)
        awake = hull is not None and getattr(hull, "awake", False)
        snap = awake_snap(world, hull) if awake else far.snap(world, vessel)
        if snap is None:
            continue
        at, dist = relative_place(own_pos, own_heading, hull.position if awake else vessel.position)
        body = hull.ship if awake else far.ship_of(vessel)
        particulars = Particulars.of(body) if body is not None else Particulars()
        out["ships"].append(
            {
                "id": vessel.id,
                "made_out": item.get("made_out", 0),
                "detail": vessel.detail,
                "awake": bool(awake),
                "at": [round(at[0], 2), round(at[1], 2)],
                "range_m": round(dist, 1),
                "heading": snap["ship"]["heading"] - own_heading,
                "heel": snap["ship"]["heel"],
                "lights": str(getattr(_locker(vessel), "lights", "none") or "none"),
                "signals": night_signals(getattr(vessel, "signals", None)),
                "snap": snap,
                # her natural roll period and length, for riding the drawn sea (experiment (h))
                "roll_period_s": round(particulars.roll_period_s, 2),
                "length_m": round(particulars.length_m, 2),
            }
        )
    return out


def ship_graph_of(world: Any, far: FarCopies, vessel_id: str) -> dict[str, Any] | None:
    """`GET /api/pilot/ships/{id}/graph`: her drawing, from her hull's ship or her copy."""
    vessels = getattr(world, "vessels", None)
    vessel = vessels.get(vessel_id) if vessels is not None else None
    if vessel is None:
        return None
    hull = getattr(vessel, "crew", None)
    ship = hull.ship if hull is not None and getattr(hull, "awake", False) else far.ship_of(vessel)
    return queries.ship_graph(ship) if ship is not None else None


def ships_routes(driver: Driver) -> APIRouter:
    """The pilot's routes, read under the driver's lock."""
    router = APIRouter()
    # this game's own, made anew for each game the server plays (the harbour's new games, and
    # a save loaded): the far ships' copies and the drawn sea (the owner's V-g36)
    games: dict[str, Any] = {"world": None, "far": None, "sea": None}

    def this_game() -> tuple[FarCopies, SeaCarry]:
        if games["world"] is not driver.world:
            games.update(world=driver.world, far=FarCopies(), sea=SeaCarry())
        return games["far"], games["sea"]

    @router.get("/api/pilot/ships")
    def pilot_ships() -> dict[str, Any]:
        with driver.lock:
            far, sea = this_game()
            return ships_in_sight(driver.world, far, sea)

    @router.get("/api/pilot/ships/{vessel_id}/graph")
    def pilot_ship_graph(vessel_id: str) -> dict[str, Any]:
        with driver.lock:
            far, _sea = this_game()
            graph = ship_graph_of(driver.world, far, vessel_id)
        if graph is None:
            raise HTTPException(status_code=404, detail="no such ship in sight")
        return graph

    return router


def main(argv: list[str] | None = None) -> int:
    """The game's server as `freesail.ui.server.main` starts it, with the pilot's routes
    when `--pilot-ships` is given."""
    ap = server_parser("FreeSail local server, with the WebGL pilot's ships in sight")
    ap.add_argument(PILOT_FLAG, action="store_true", help="serve the ships in sight (pilot)")
    args = ap.parse_args(argv)

    import uvicorn

    world = prepare_game(args)
    driver = Driver(
        world,
        compression=args.time,
        lockstep=args.lockstep,
        ease_on_station=args.ease_on_station,
        free_running=args.free_running,
    )
    app = create_app(
        driver,
        game=f"FreeSail's browser game (freesail.ui.pilot_ships on port {args.port})",
        consent_records=args.consent_records,
        saves_dir=args.saves,
        say=say_to_terminal,
        hosts=(args.host,),
    )
    if args.pilot_ships:
        app.include_router(ships_routes(driver))
    app.state.harbour.game_url = f"http://localhost:{args.port}"
    print(f"FreeSail server (the pilot's ships). Seed {world.seed}. Port {args.port}.")
    for line in elsewhere_words(app.state.guard, args.host, args.port, "/"):
        print(line)
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")
    return 0


if __name__ == "__main__":
    sys.exit(main())
