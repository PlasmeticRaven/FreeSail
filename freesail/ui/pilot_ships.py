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


def own_sea(world: Any, origin: Any = None) -> dict[str, Any] | None:
    """The sea about her and her motion as the engine has them (experiment (h), the owner's
    V-g27 and V-g29), which the game's snapshot gives only as words and two angles: the wind
    sea's and the swell's heights (m), bearings (radians true, from) and periods (s); her roll,
    pitch and heave as `physics.motion` keeps them (the heavier rolls of the watch, no phase),
    her natural roll period and her waterline length; the battery's order to fire on the roll
    ("up", "down" or None); the game's seed; and her run from where the game began (`run_m`:
    metres north and east, by the coast's flat measure) and her way over the ground (`run_ms`:
    metres a second north and east, her leeway and the stream's set with her headway), read
    only to keep the drawn waves fixed in the water as she sails through them. None without
    the sea."""
    sea, motion = getattr(world, "sea", None), getattr(world, "motion", None)
    if sea is None or motion is None:
        return None
    r, m = sea.reading(), motion.reading()
    extra = getattr(getattr(world, "ship", None), "extra", None)
    battery = extra.get("battery") if isinstance(extra, dict) else None
    own_pos = getattr(world, "position", None)
    run = None
    if origin is not None and own_pos is not None:
        run = [
            round((own_pos.lat_deg - origin.lat_deg) * M_PER_DEG, 2),
            round(
                (own_pos.lon_deg - origin.lon_deg)
                * M_PER_DEG
                * math.cos(math.radians(origin.lat_deg)),
                2,
            ),
        ]
    return {
        "seed": getattr(world, "seed", 0),
        "run_ms": _ground_way(getattr(world, "ship", None)),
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
        "run_m": run,
    }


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


def ships_in_sight(world: Any, far: FarCopies, origin: Any = None) -> dict[str, Any]:
    """`GET /api/pilot/ships`: each sail in sight and the coast's place, from her truth; and
    the sea and her motion (`own.sea`, experiment (h)), `origin` where the game began."""
    own_pos = getattr(world, "position", None)
    out: dict[str, Any] = {"tick": world.clock.tick, "ships": [], "coast": None}
    out["own"] = own_lights(world)
    out["own"]["sea"] = own_sea(world, origin)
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
    far = FarCopies()
    with driver.lock:
        start = getattr(driver.world, "position", None)
        origin = SimpleNamespace(lat_deg=start.lat_deg, lon_deg=start.lon_deg) if start else None

    @router.get("/api/pilot/ships")
    def pilot_ships() -> dict[str, Any]:
        with driver.lock:
            return ships_in_sight(driver.world, far, origin)

    @router.get("/api/pilot/ships/{vessel_id}/graph")
    def pilot_ship_graph(vessel_id: str) -> dict[str, Any]:
        with driver.lock:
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
