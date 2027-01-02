"""Read-only state queries for views and agents: the snapshot and the ship graph.

`snapshot(world)` is the state a view redraws from (spec §9.4): the clock,
the hull's motion, the wind, every sail, spar and line, the evolutions in
progress, and the watch (`crew`, spec M3 §5.2; None for a ship without a
crew). The crew's lines for the console's `state` and its `muster` are here
too (`watch_lines`, `sail_set_line`, `muster_lines`).

`ship_graph(ship)` is what a view *builds* from once: every
spar with its class, position and dimensions, every sail with its roles
and area, the hull's dimensions, groups and aliases. Both are plain
dictionaries of SI numbers; the client converts for display.

Neither function changes anything. Both work on a World whose ship is the
milestone 0 point ship (no parts): the part lists are then empty.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from freesail import units
from freesail.api import readings, viewer_flags, viewer_guns, viewer_sea, viewer_ships
from freesail.core.world import World
from freesail.crew import bill
from freesail.crew.model import Crew, Station, Watch
from freesail.evolutions.scripts import lateens_shifting
from freesail.physics import her_wake
from freesail.physics.oars import SWEEPS, oars_of, sweeps_carried
from freesail.physics.sails import SAIL_CLASSES
from freesail.ship.form import stations as drawn_stations
from freesail.ship.graph import Ship
from freesail.ship.parts import Line, Sail, SailState, Spar, booms, sail_room
from freesail.ship.schema import (
    DRAWN_WITHIN,
    PROFILE_KEYS,
    STERN_KEYS,
    HullForm,
    HullProfile,
)
from freesail.world import stands
from freesail.world.boats import boat_place, boats_in_tow_now, served_boats


def weather_block(world: World) -> dict[str, Any]:
    """The instruments' weather: the glass in inches, its tendency's words, the sky with
    its signs, the weather and the visibility, each None where not to be had, with the
    words the registry gives for that (`readings.reading_words`)."""
    r = world.readings
    tendency = r["tendency"]
    sky = r["sky"]
    visibility = r["visibility"]
    sea = r["sea"]
    motion = r["motion"]
    return {
        "glass_in": r["glass"],
        "tendency": tendency["words"] if tendency else None,
        "tendency_words": r.words("tendency"),
        "glass_words": r.words("glass"),
        "sky": sky["words"] if sky else None,
        "signs": sky["signs"] if sky else None,
        "weather": r["weather"],
        "visibility": visibility["words"] if visibility else None,
        "visibility_miles": visibility["miles"] if visibility else None,
        "sky_words": r.words("sky"),
        # the sea and the motion (spec M5 §4): the words, and the numbers behind them
        "sea": sea["words"] if sea else None,
        "sea_from": sea["from"] if sea else None,
        "sea_height_m": sea["height_m"] if sea else None,
        "sea_words": r.words("sea"),
        "motion": motion["words"] if motion else None,
        "roll_deg": motion["roll_deg"] if motion else None,
        "pitch_deg": motion["pitch_deg"] if motion else None,
    }


def weather_lines(world: World) -> list[str]:
    """The console's `state` line for the weather, when the scenario keeps one: 'The
    glass 29.72, falling; overcast, drizzle; a few miles.'"""
    out = []
    r = world.readings
    if getattr(world, "conditions", None) is not None:
        parts = []
        if r["glass"] is not None:
            tendency = r["tendency"]
            words = f", {tendency['words']}" if tendency else ""
            parts.append(f"The glass {r['glass']:.2f}{words}")
        else:
            parts.append("No glass aboard")
        parts.append(r.words("sky") + ", " + r.words("weather"))
        parts.append(r.words("visibility"))
        out.append("; ".join(parts) + ".")
    if getattr(world, "sea", None) is not None:
        # the sea and the motion (spec M5 §4): 'A heavy sea from the north-westward;
        # rolling heavily.'
        from freesail.world.sea import quarter_words

        sea = r["sea"]
        words = sea["words"]
        if "from" not in words:
            words += f" from {quarter_words(sea['from'])}"
        out.append(f"{words[:1].upper()}{words[1:]}; {r.words('motion')}.")
    return out


def lookout_lines(world: World) -> list[str]:
    """The console's `state` line for the lookout (spec M5 §12), when the scenario has a
    chart: 'In sight: the Lizard bearing N by E, distant four leagues.' or 'Nothing in
    sight.'; nothing without a chart."""
    r = world.readings
    if getattr(world, "lookout", None) is None:
        return []
    sight = r["in_sight"]
    if not sight or not sight["count"]:
        return ["Nothing in sight."]
    return [f"In sight: {sight['words']}."]


def chart_block(world: World) -> dict[str, Any] | None:
    """The captain's chart for the browser (spec M5 §17, the first half; package 32):
    the region, its bounds, the coast as polylines of [lon, lat], the features with
    their kind, name and position (a light with its dates), and the attribution the
    game shows. Built once and fetched once (`/api/chart`); None without a chart. The
    truth's depth tiles are never in it."""
    chart = getattr(world, "chart", None)
    if chart is None:
        return None
    south, north, west, east = chart.bounds
    return {
        "region": chart.region,
        "title": chart.spec.get("title", chart.region),
        "bounds": {"south": south, "north": north, "west": west, "east": east},
        "coast": chart.coast_lines(),
        "features": [
            {
                "id": f.id,
                "kind": f.kind,
                "name": f.name,
                "lat_deg": f.lat_deg,
                "lon_deg": f.lon_deg,
                **({"lit": dict(f.lit)} if f.lit else {}),
                **({"marks": list(f.marks), "bearing_deg": f.bearing_deg} if f.marks else {}),
            }
            for f in chart.features.values()
        ],
        "attribution": chart.attribution(),
    }


def reckoning_block(world: World) -> dict[str, Any] | None:
    """The reckoning for the captain's chart (spec M5 §17; package 33a): what
    `world.reckoning.Navigation.to_dict` gives, through the registry's own reading of the
    position by account so that the chart and a rule read one account; None on the plane."""
    nav = getattr(world, "navigation", None)
    if nav is None:
        return None
    if getattr(world, "is_observer", False):
        # the observer's view (package 82, item 1): the chart is drawn about the view's
        # own place, which is the truth and no account; nothing of a reckoning's
        pos = world.position
        return {
            "lat_deg": round(pos.lat_deg, 5),
            "lon_deg": round(pos.lon_deg, 5),
            "words": getattr(world, "view_words", "the observer's view"),
            "uncertainty": "",
            "ellipse": None,
            "track": [],
            "noons": [],
            "bearings": [],
            "soundings": [],
            "run_since_noon_nm": 0.0,
            "course_made_good_deg": None,
            "view": True,
        }
    block = nav.to_dict()
    reading = world.readings["reckoning"]
    if reading is not None:
        block["lat_deg"] = round(reading["lat_deg"], 5)
        block["lon_deg"] = round(reading["lon_deg"], 5)
        block["words"] = reading["words"]
    return block


def reckoning_lines(world: World) -> list[str]:
    """The console's `state` lines for the reckoning (spec M5 §15): the position by
    account with the master's doubt, and the last cast; nothing on the plane."""
    r = world.readings
    if getattr(world, "navigation", None) is None or r["reckoning_uncertainty"] is None:
        return []  # nothing on the plane, nothing at the observer's view (package 82)
    where = r.words("reckoning")
    out = [f"{where[:1].upper()}{where[1:]}. {r['reckoning_uncertainty']['words']}"]
    if r["depth"] is not None:
        out.append(f"The last cast: {r.words('depth')}; {r.words('ground')}.")
    return out


def _spar_state(s: Spar) -> str:
    if s.wrecked and s.sent_down:
        return "cleared"  # carried away, its wreck cleared: on deck or over the side (30b)
    if s.wrecked:
        return "wrecked"
    if s.sent_down:
        return "sent_down"
    return "sound"


def _sail_state(s: Sail) -> str:
    return "wrecked" if s.wrecked else s.state.value


def sweeps_block(ship: Any) -> dict[str, Any] | None:
    """A ship's own sweeps for the views, in the shape of a boat's oars, with the men to each:
    half of them a side. None for a ship that carries none as she is fitted, and for a boat."""
    carried = sweeps_carried(ship)
    if not carried:
        return None
    sweeps = ship.extra.get(SWEEPS)
    return {
        "number": carried,
        "out": bool(sweeps is not None and sweeps.out),
        "manned": int(sweeps.manned) if sweeps is not None else 0,
        "stroke": float(sweeps.stroke) if sweeps is not None else 0.0,
        "hours": round(float(sweeps.hours), 2) if sweeps is not None else 0.0,
        "men_each": int(ship.spec.sweeps.men_each),
    }


def oars_block(ship: Any) -> dict[str, Any] | None:
    """A boat's oars for the views: how many, out or laid in, the men at them, their stroke, and
    the hours they have pulled; None for a ship."""
    oars = oars_of(ship)
    if oars is None:
        return None
    return {
        "number": int(oars.number),
        "out": bool(oars.out),
        "manned": int(oars.manned),
        "stroke": float(oars.stroke),
        "hours": round(float(oars.hours), 2),
    }


def knowledge_block(world: World) -> dict[str, Any]:
    """The player's knowledge where he stands (package 65, step 4; decision 59; the
    design's §11): `place` (his place in words, or "everything" for the owner's eye and
    under `knowledge: all`), `hidden` (the readings rows not to be had there, each with
    the words for where it is), `words` (the one sentence the sample says for them)."""
    from freesail.world import knowledge

    senses = knowledge.players_senses(world)
    if senses.everything:
        return {"place": "everything", "everything": True, "hidden": [], "words": ""}
    rows = knowledge.rows_elsewhere(senses, world)
    return {
        "place": senses.words(),
        "everything": False,
        # the deck's: the sails, the yards and the work in hand, seen on deck and aloft
        "deck": senses.has(knowledge.DECK) or senses.has(knowledge.ALOFT),
        "hidden": [{"id": r.id, "where": knowledge.where_words(r)} for r in rows],
        "words": knowledge.elsewhere_words(rows, senses) or "",
    }


def snapshot(world: World, ships_most: int | None = None) -> dict[str, Any]:
    """The state a view redraws from. SI units; see spec §9.4. `ships_most` is the most ships in
    sight served for the WebGL view, None for the world's own number (`viewer_ships.most_served`).

    The instrument values (the wind, the apparent wind, the heading, the speed, the
    leeway, the heel, the helm, the bell, each sail's state and every part's strain)
    come through the readings registry (`World.readings`, spec M4 §2), the same view a
    standing order tests and an agent asks for. The shape the client sees is unchanged.
    """
    ship = world.ship
    wind = world.wind
    r = world.readings
    out: dict[str, Any] = {
        "tick": world.clock.tick,
        "ship_time": world.clock.ship_time.isoformat(),
        "stamp": world.clock.stamp(),
        "bell": dict(r["time"]),
        "wind": {
            "true_from": r["true_wind_from"],
            "true_speed": r["true_wind_speed"],
            "mean_speed": wind.speed,
            "gust_factor": wind.gust_factor,
            "squall": bool(getattr(wind, "in_squall", False)),
        },
        # the weather's readings (spec M5 §5), through the registry: None where the ship
        # has no glass or the scenario keeps no sky
        "weather": weather_block(world),
        # the sun in her sky (package 135, step 3): its true bearing from her and its
        # altitude, as of the clock's last whole minute, to a whole degree and a tenth (the
        # lead's ruling, nudge 237; `World.sun_served`); nothing else of the sun
        "sun": world.sun_served(),
        # the lookout's reading (spec M5 §12), None without a chart
        "lookout": r["in_sight"],
        # the other sail in sight (spec M5 §25, package 36): each by her bearing and her
        # distance by estimation with what has been made out, for the captain's chart to
        # draw at that bearing and distance from the account; never her position
        "strangers": r["strangers"],
        # the ships in sight as the WebGL view draws them (package 135, step 6): the nearest
        # so many, each where she truly lies from her while she is seen, under a key of her own,
        # her name only as made out (`viewer_ships`); none on the plane or for an observer
        "ships": viewer_ships.ships(world, ships_most),
        # the seaway as the WebGL view draws it (package 135, step 8): each wave by its phase at
        # her middle, modulo a turn, carried by her way through the water, and her motion's
        # served values (`viewer_sea`); never her way over the ground; None without the sea
        "seaway": viewer_sea.seaway(world),
        # the captain's chart (spec M5 §17, package 33a): the reckoned position brought up
        # to now and its ellipse, the track by account, the noons, the bearings taken, the
        # soundings with their ground, the master; None on the plane. The truth's position
        # is not in the snapshot: it is in the save and the tests only
        # (`world.reckoning.Navigation.to_dict`).
        "reckoning": reckoning_block(world),
        # what the player's person has where he stands (package 65, step 4; decision 59):
        # the rows not to be had there, each with where it is, for the instruments pane
        "knowledge": knowledge_block(world),
        # package 135 (the deck view's places): where the player stands in the ship shown, for the
        # view from her deck; None where the ship is not seen from it, or he is in another
        "stand": stands.at_the_page(world),
        # package 135 (the frigate's trial): the way she has come through the water, metres about
        # herself, for the WebGL view to draw her wake along; only for a ship drawn with one, and
        # only where it is known (`physics.her_wake`)
        **her_wake.served(ship, world.clock.tick),
    }
    # On the sphere the ship's plane metres from the start are the truth's track, and the
    # chart is drawn about the reckoning; they leave the snapshot with the position.
    on_the_sphere = getattr(world, "position", None) is not None
    if getattr(world, "is_observer", False):
        # the observer's world with no hull followed (package 82, item 1): the page draws
        # the chart's view with no ship on it until one is followed
        out["observer"] = True
    if not isinstance(ship, Ship):
        st = ship.state()
        out["ship"] = {
            "name": "no ship followed" if out.get("observer") else st.get("name", "point"),
            "x": None if on_the_sphere else st.get("x", 0.0),
            "y": None if on_the_sphere else st.get("y", 0.0),
            "heading": r["heading"],
            "speed_through_water": r["speed"],
            "leeway": r["leeway"],
            "heel": r["heel"],
            "rudder": r["helm"],
            "weather_helm": 0.0,
            "tack": "starboard",
            "helm_mode": "heading",
            "target_heading": r["course"],
        }
        out["wind"]["apparent_angle"] = r["apparent_wind_angle"]
        out["wind"]["apparent_speed"] = r["apparent_wind_speed"]
        out["sails"] = []
        out["spars"] = []
        out["lines"] = []
        out["evolutions_in_progress"] = []
        out["crew"] = None
        out["agents"] = agents_state(world)
        return out

    d = ship.dyn
    out["ship"] = {
        "name": ship.name,
        "x": None if on_the_sphere else d.x,
        "y": None if on_the_sphere else d.y,
        "heading": r["heading"],
        "speed_through_water": r["speed"],
        "leeway": r["leeway"],
        "heel": r["heel"],
        "rudder": r["helm"],
        "weather_helm": d.weather_helm,
        "tack": d.tack,
        "helm_mode": d.helm_mode.value,
        "target_heading": d.target_heading,
        # an anchor down, or aground: her speed through the water is the stream's past her, and
        # the page carries the land by none of it (package 135, step 9); only while she is
        **({"held": True} if _held_to_the_ground(ship) else {}),
    }
    out["wind"]["apparent_angle"] = r["apparent_wind_angle"]
    out["wind"]["apparent_speed"] = r["apparent_wind_speed"]
    oars = oars_block(ship)  # package 82: a boat's oars, drawn from her thwarts by the view
    if oars is not None:
        out["oars"] = oars
    sweeps = sweeps_block(ship)  # package 90, A7: a ship's own, never a boat's oars
    if sweeps is not None:
        out["sweeps"] = sweeps
    served = served_boats(ship)
    if served:
        # package 90, the lead's nudge 88, item 1: whether each boat is in tow now
        # (`boats.keep_in_tow`'s rule); and her place, for every ship with a boat (the owner's
        # T-h of 2026-12-05; Design-Package90-Boat.md §2.5, item 1): aboard, in tow, away or
        # lost. Left out for a ship with no boat.
        in_tow = boats_in_tow_now(world)
        out["boats"] = [
            {"id": b.id, "in_tow": b.id in in_tow, "place": boat_place(world, b, in_tow)}
            for b in served
        ]
    shifting = lateens_shifting(ship)
    out["sails"] = [
        {
            "id": s.id,
            "class": s.cls,
            "state": r.value("sail", s.id)["state"],
            "reefs": s.reefs,
            "area_effective": s.area_effective_m2,
            "thrust": s.thrust_kn,
            "side": s.side_force_kn,
            "strain_ratio": r.value("strain", s.id),
            "backed": s.backed,
            "shivering": s.shivering,  # a studding sail too near the wind (spec 3b §7)
            "sheet_angle": s.sheet_angle,
            "lug_side": _lug_side(ship, s),  # package 57: a lug drawn on its side of the mast
            # package 75: a settee's yard lowered on deck to be dipped, only while it is
            **_only_when_true(s, "yard_lowered"),
            # package 90, the lead's nudge 88, item 2: a whole lateen's yard peaked up and its
            # car passed round its mast, only while its change is in hand (served before only
            # `in_the_gear`, as a lateen brailed up is)
            **({"shifting": True} if s.id in shifting else {}),
            # package 98, step 3: a settee's sheet held over to windward, the side it holds the
            # cloth to, only while it is (the viewer drew every settee to leeward)
            **_settee_sheet_side(ship, s),
        }
        for s in ship.sails.values()
    ]
    out["spars"] = [
        {
            "id": s.id,
            "class": s.cls,
            "state": _spar_state(s),
            "condition": s.condition,
            "strain_ratio": r.value("strain", s.id),
            "brace_angle": s.brace_angle,
            "rigged_out": s.rigged_out,  # studding sail booms, a driver's boom; true for the rest
        }
        for s in ship.spars.values()
    ]
    out["lines"] = [
        {
            "id": ln.id,
            "class": ln.cls,
            "state": ln.state.value,
            "strain_ratio": r.value("strain", ln.id),
            "hauled": ln.hauled,
        }
        for ln in ship.lines.values()
    ]
    runner = ship.extra.get("evolutions")
    out["evolutions_in_progress"] = list(runner.in_progress()) if runner is not None else []
    out["crew"] = crew_state(world)
    out["agents"] = agents_state(world)
    out.update(_action_entries(world, ship))
    return out


def _action_entries(world: World, ship: Ship) -> dict[str, Any]:
    """The viewer's action (package 81; docs/design/Design-ViewerAction.md §4, §5, §7, §12):
    each gun's state with its port shut by the sea and its rounds fired; the shot holes as the
    damage report gives them; the flags that fly. Read from the state the readings `the guns`
    and `the damage` read (the battery's shut ports, the damage keeper's holes) and the colours'
    locker, where the ship keeps them, and never made: a snapshot writes nothing of the world."""
    from freesail.world import signals

    extra = ship.extra if isinstance(getattr(ship, "extra", None), dict) else {}
    battery = extra.get("battery")
    shut = getattr(battery, "_shut", ()) if battery is not None else ()
    keeper = extra.get("damage")
    holes = [
        {
            "side": h.get("side", "starboard"),
            "x_m": float(h.get("x_m", 0.0)),
            "z_m": float(h.get("z_m", 0.0)),
            "diameter_m": float(h.get("diameter_m", 0.0)),
            "plugged": h.get("plugged") is not None,
        }
        for h in (getattr(keeper, "holes", None) or [])
    ]
    return {
        "guns": viewer_guns.snapshot_guns(
            ship.guns.values(),
            shut,
            getattr(battery, "fired_tick", None),
            signals.signal_guns_out(ship, int(world.clock.tick)),
        ),
        **viewer_guns.carriages(ship),
        # package 135 (step 4): her rounds of the last half minute, each at its moment
        "rounds": viewer_guns.snapshot_rounds(battery, int(world.clock.tick)),
        "damage": {"holes": holes},
        "flags": viewer_flags.flags(world, ship),
        # package 102 (step 3): the signals flying on her, at their places, flag by flag
        "hoists": viewer_flags.hoists(world, ship),
        # package 102 (step 4): her flags hung while she is dressed
        "dressed": viewer_flags.dressed(world, ship),
        # package 135 (step 3): her lights and her night signals, as her locker holds them
        "lights": viewer_flags.lights(ship),
        "night_signals": viewer_flags.night_signals(ship),
    }


def agents_state(world: World) -> list[dict[str, Any]]:
    """The agents at their stations (spec M4 §11): station, state, last sampled, and the
    question a pause puts to the human. Empty when none is stationed."""
    return [agent.snapshot() for agent in world.agents.values()]


def _channel_entry(channel: Any) -> dict[str, Any]:
    """A channel's figures, its deadeyes' own places only where her file has them."""
    return {k: v for k, v in asdict(channel).items() if v is not None}


def _spar_entry(s: Spar, tops: dict[str, Any], channels: dict[str, Any]) -> dict[str, Any]:
    top = tops.get(s.id)  # a lower mast's, from her file (package 135): none where she has none
    channel = channels.get(s.id)  # and its channel (the frigate's trial)
    return {
        "id": s.id,
        "class": s.cls,
        "x_m": s.x_m,
        "height_m": s.height_m,
        "length_m": s.length_m,
        "parent": s.parent,
        "side": s.side,
        "brace_angle": s.brace_angle,
        "brace_limit": s.brace_limit,
        "rake": s.rake,
        "rating_kn": s.rating_kn,
        "rigged_out": s.rigged_out,  # studding sail booms, a driver's boom; true for the rest
        **({"top": asdict(top)} if top is not None else {}),
        **({"channel": _channel_entry(channel)} if channel is not None else {}),
    }


def _sail_entry(s: Sail) -> dict[str, Any]:
    # the reef factor by `Sail.curve_class` (package 75: the gaff's for a lateen cut at the
    # mast, as the physics will take it from the engine's lateen step; else its own class)
    cls = SAIL_CLASSES.get(s.curve_class)
    return {
        "id": s.id,
        "class": s.cls,
        "roles": dict(s.roles),
        "area_m2": s.area_m2,
        "x_m": s.x_m,
        "centre_height_m": s.centre_height_m,
        "reef_bands": s.reef_bands,
        "reef_factor": cls.reef_factor if cls is not None else 0.0,
        "side": s.side,
        "state": _sail_state(s),
        "reefs": s.reefs,
        "sheet_angle": s.sheet_angle,
        # package 57: the drawing's lug on its side, the flying sail sent down, the cut
        "dipping": s.dipping,
        "flying": s.flying,
        "sheeted_to": s.sheeted_to,
        "corners_m": _corners_of(s),
        # package 75: a settee and a lateen cut at the mast, each only where the file says
        **_only_when_true(s, "settee", "cut_at_mast"),
    }


def _settee_sheet_side(ship: Any, s: Sail) -> dict[str, str]:
    """`{"sheet_side": "starboard"|"larboard"}` for a settee whose one sheet is held over to
    windward (`evolutions.trim.read_sheet`: hung in stays, or hauled to windward by order),
    else nothing: a settee to leeward is as the snapshot always served it."""
    if not getattr(s, "settee", False):
        return {}
    from freesail.evolutions.trim import read_sheet

    try:
        r = read_sheet(ship, s)
    except Exception:  # noqa: BLE001  (a ship without the trim's lines reads no side)
        return {}
    if not r.held_to_windward or r.side is None:
        return {}
    return {"sheet_side": "starboard" if r.side > 0 else "larboard"}


def _held_to_the_ground(ship: Ship) -> bool:
    """Whether she has an anchor down or has taken the ground."""
    tackle = ship.extra.get("ground_tackle")
    return bool(ship.extra.get("aground") or (tackle is not None and tackle.at_anchor()))


def _only_when_true(s: Sail, *keys: str) -> dict[str, bool]:
    """Package 75's keys on a sail (docs/design/Design-ShipsEngineExtensions.md §6.4), each
    served as true where it holds and left out where it does not, so that the graph and the
    snapshot of a ship without them are as before them."""
    return {key: True for key in keys if getattr(s, key, False)}


def _corners_of(s: Sail) -> list[list[float]] | None:
    spec = getattr(s, "corners_m", None)
    return [[float(x), float(z)] for x, z in spec] if spec else None


def _lug_side(ship: Ship, s: Sail) -> str | None:
    """The side of its mast a lug lies on (package 43b), a lug topsail its lower lug's
    (package 57: its clew is sheeted to that lug's yard)."""
    host = ship.sails.get(s.sheeted_to) if s.sheeted_to else None
    return host.lug_side if host is not None else s.lug_side


def _line_entry(ln: Line) -> dict[str, Any]:
    # `hauled`: a bowline's hauled out or not (spec 3b §4), drawn faintly when it is (§8)
    return {
        "id": ln.id,
        "class": ln.cls,
        "of": ln.of,
        "side": ln.side,
        "state": ln.state.value,
        "hauled": ln.hauled,
    }


def _profile_entry(p: HullProfile) -> dict[str, Any]:
    """The hull's profile as her file gives it (package 75; docs/design/Build-Ships.md §5.1,
    §6), in plain lists in `PROFILE_KEYS`' order: each line a list of points, `decks_m`,
    `ports_m` and `port_size_m` mappings by deck word; from stage 0H the shape keys, the
    `form` and the `marks` as mappings in the file's form (§5.1). A line the file does not
    give is left out, as it is out of the file."""
    out: dict[str, Any] = {}
    for key in PROFILE_KEYS:
        value = getattr(p, key)
        if not value:
            continue
        if key in ("decks_m", "ports_m"):
            out[key] = {word: [list(pt) for pt in pts] for word, pts in value}
        elif key == "port_size_m":
            out[key] = {word: list(size) for word, size in value}
        elif key == "form":
            out[key] = _form_entry(value)
        elif key == "marks":
            out[key] = dict(value)
        else:
            out[key] = [list(pt) for pt in value]
    return out


def _form_entry(form: HullForm) -> dict[str, Any]:
    """The profile's `form` as her file gives it (stage 0H; Build-Ships.md §5.1): the fullness,
    the stern by its keys in the file's order and the head's word, each only where given."""
    out: dict[str, Any] = {}
    if form.fullness is not None:
        out["fullness"] = list(form.fullness)
    if form.stern is not None:
        stern: dict[str, Any] = {}
        for key in STERN_KEYS:
            value = getattr(form.stern, key)
            if value is None or value == ():
                continue
            if key in ("counter_hb_m", "galleries_m", "lights_m"):
                stern[key] = [list(pt) for pt in value]
            elif key == "transom_hb_m":
                stern[key] = list(value)
            else:
                stern[key] = value
        out["stern"] = stern
    if form.head is not None:
        out["head"] = form.head
    return out


def _station_entry(station: tuple[tuple[float, float, float], ...]) -> list[list[float]]:
    """A drawn station (`freesail.ship.form`) as plain lists of [x, z, hb], to the millimetre."""
    return [[round(c, 3) + 0.0 for c in pt] for pt in station]  # + 0.0: never a "-0.0"


def ship_graph(ship: Ship) -> dict[str, Any]:
    """Everything a drawing needs to build the ship once: parts, dimensions, roles.

    Spars carry their class, `x_m` (root spars only; a child spar stands at its
    parent's x), `height_m`, `length_m`, parent, side and brace angle, and a lower mast her
    `top` where she has one (package 135: its height, breadth and length). Sails
    carry class, roles, area, state, reefs, sheet angle and centre height.
    The hull carries its principal dimensions, and its profile where the file gives one
    (package 75: the side, the decks and the ports; absent otherwise), with the hull as drawn
    from it (stage 0H: `stations`, `freesail.ship.form`'s, the ends' closures first and last,
    each station's [x, z, hb] from its lowest point up to the rail). SI throughout.
    """
    h = ship.hull.spec
    hull: dict[str, Any] = {
        "length_waterline_m": h.length_waterline_m,
        "beam_m": h.beam_m,
        "draught_m": h.draught_m,
        "deck_height_m": h.deck_height_m,
        "displacement_kg": h.displacement_kg,
        "gm_m": h.gm_m,
        "clr_x_m": h.clr_x_m,
    }
    profile = getattr(h, "profile", None)
    if profile is not None:
        hull["profile"] = _profile_entry(profile)
        if ship.spec.oars is not None:
            # an open boat (package 82's hulls): her floor lies lower than the water round her,
            # and the view draws her boards, and a thwart to each pair of her oars
            hull["open"] = {"oars": int(ship.spec.oars.number)}
        hull["stations"] = [_station_entry(s) for s in drawn_stations(h)]
        walls = getattr(h, "bulkheads_m", None)  # package 135: only where her file says
        if walls is not None:
            hull["bulkheads_m"] = {deck: list(at) for deck, at in walls}
        for rooms in DRAWN_WITHIN[1:]:  # and her rooms (the trial's step 4), and her galleries
            given = getattr(h, rooms, None)
            if given is not None:
                hull[rooms] = {key: list(at) for key, at in given}
    # package 81 (Design-ViewerAction.md §7): each gun placed by the one rule, or why not, and
    # each port of the hull with the guns that stand in it; its charge the fit's (package 75,
    # SW-1)
    fit = getattr(ship, "fit_spec", None)
    action = viewer_guns.served(profile, ship.guns.values(), getattr(fit, "charges", None))
    tops = {s.id: s.top for s in ship.spec.spars if s.top is not None}
    channels = {s.id: s.channel for s in ship.spec.spars if s.channel is not None}
    return {
        "name": ship.name,
        "rig": ship.spec.rig,
        "hull": hull,
        "spars": [_spar_entry(s, tops, channels) for s in ship.spars.values()],
        "sails": [_sail_entry(s) for s in ship.sails.values()],
        "lines": [_line_entry(ln) for ln in ship.lines.values()],
        "groups": {g: list(m) for g, m in ship.groups.items()},
        "aliases": dict(ship.aliases),
        "guns": action["guns"],
        "ports": action["ports"],
        **_towed_entry(ship),
    }


def _towed_entry(ship: Ship) -> dict[str, Any]:
    """`{"boats": [...]}`, her boat by her id and name, whether she is towed astern as the graph
    is served (her `towed`, her place: a file's start, or veered astern since), and her length
    (package 90, the lead's nudge 88, item 1; her file's `length_ft`, in metres as the graph
    is): her errands' boat, which stands for all, for every ship with a boat, and any other her
    file tows (the owner's T-h of 2026-12-05; Design-Package90-Boat.md §2.5, item 1). Nothing
    for a ship with no boat."""
    boats = [
        {
            "id": b.id,
            "name": b.name,
            "towed": bool(getattr(b, "towed", False)),
            "length_m": units.feet_to_m(float(b.length_ft)),
        }
        for b in served_boats(ship)
    ]
    return {"boats": boats} if boats else {}


# ---------------------------------------------------------------------------
# The ship's company (spec M3 §5.2)
# ---------------------------------------------------------------------------

# Fatigue means are given to three places: finer than the eye can use, coarse enough that a
# snapshot does not change every tick for a hand standing idle. The constant lives with the
# readings (spec M4 §2), which the `hands on deck` reading and this snapshot share.
FATIGUE_DECIMALS = readings.FATIGUE_DECIMALS


def _crew(world: World) -> Crew | None:
    extra = getattr(world.ship, "extra", None) or {}
    crew = extra.get("crew")
    return crew if isinstance(crew, Crew) else None


def _at_work(world: World) -> list[dict[str, Any]]:
    """The work that holds hands now, in the order it was given: evolution, subject, hands,
    and the work in words for a view ('at the fore topsail', 'tacking ship')."""
    runner = (getattr(world.ship, "extra", None) or {}).get("evolutions")
    if runner is None:
        return []
    out = []
    for inst in list(runner.instances):
        got = inst.assignment.got if inst.assignment is not None else 0
        if got:
            entry = {"evolution": inst.evo.id, "subject": inst.subject_id, "hands": got}
            entry["words"] = _work_words(world, runner, inst)
            out.append(entry)
    return out


def crew_state(world: World) -> dict[str, Any] | None:
    """The watch for the snapshot: who has the deck, how many are there and at what, and
    how tired the deck and the watch below are. None when the ship has no crew."""
    crew = _crew(world)
    if crew is None:
        return None
    when = world.clock
    deck = bill.on_deck(crew, when)
    turned = sorted(
        {s.watch.value for s in crew.sailors if s.turned_up and s.watch is not Watch.NONE}
    )
    r = world.readings  # the hands' count and fatigue are readings (spec M4 §2)
    return {
        "watch_on_deck": bill.watch_on_deck(crew, when).value,
        "on_deck": r["hands_on_deck"]["count"],
        "idle": sum(1 for s in deck if s.at is None),
        "at_work": _at_work(world),
        "all_hands": crew.all_hands_called,
        "fatigue_mean_on_deck": r["hands_on_deck"]["fatigue"],
        "fatigue_mean_below": r["watch_below"]["fatigue"],
        "idlers_up": bill.idlers_up(when),
        "turned_up": turned,
    }


def _work_words(world: World, runner: Any, inst: Any) -> str:
    """'at the fore topsail', 'tacking ship', 'sending down topgallant masts', 'laying out the
    kedge': a part's work at its part, the ship's by the name the log gives the work in hand
    (`Runner.doing`), where this named it again from its id, 'laying out kedge' (the lead's (C8)
    of 2026-11-14: one place names the work)."""
    from freesail.evolutions.runner import part_name

    ship = world.ship
    if inst.subject_id in ship.parts:
        return f"at the {part_name(ship, inst.subject_id)}"
    return runner.doing(inst)


def watch_lines(world: World) -> list[str]:
    """The console's `state` lines for the crew (spec M3 §5.2): the watch on deck, and
    'All hands called' when they are. Empty for a ship without a crew."""
    crew = _crew(world)
    if crew is None:
        return []
    state = crew_state(world)
    assert state is not None
    work = state["at_work"]
    busy = sum(w["hands"] for w in work)
    line = f"Watch on deck: {state['watch_on_deck']}, {state['on_deck']} hands, "
    if work:
        parts = [f"{w['hands']} {w['words']}" for w in work]
        line += f"{busy} at work ({', '.join(parts)})"
    else:
        line += "none at work"
    extras: list[str] = []
    others = [w for w in state["turned_up"] if w != state["watch_on_deck"]]
    if others and not crew.all_hands_called:
        extras.append(f"the {' and '.join(others)} watch turned up")
    if crew.by_station[Station.IDLERS]:
        extras.append("idlers up" if state["idlers_up"] else "idlers below")
    line += "".join(f"; {e}" for e in extras) + "."
    lines = [line]
    routine = (getattr(world.ship, "extra", None) or {}).get("routine")
    if crew.all_hands_called:
        whose = getattr(crew, "all_hands_called_by", "") or "the captain's"
        by = f" by {whose} order" if crew.all_hands_called_by_order else ""
        lines.append(f"All hands called{by}.")
    elif getattr(routine, "calling", False):
        lines.append("All hands called; the watch below coming up.")
    return lines


def sail_set_line(ship: Any) -> str:
    """'Sail set: ...' with the states milestone 3 added: a goose-winged sail is listed
    with the set ones and says so; unbent sails and the spars sent down follow."""
    drawing = [
        s.id + (" (goose-winged)" if s.state is SailState.GOOSE_WINGED else "")
        for s in ship.sails.values()
        if s.is_set or (s.state is SailState.GOOSE_WINGED and not s.wrecked)
    ]
    line = "Sail set: " + (", ".join(drawing) if drawing else "none")
    unbent = [s.id for s in ship.sails.values() if s.state is SailState.UNBENT]
    if unbent:
        line += "; unbent: " + ", ".join(unbent)
    down = [
        s.id
        for s in ship.spars.values()
        if s.sent_down and not (s.parent and ship.spars[s.parent].sent_down)
    ]
    if down:
        line += "; sent down: " + ", ".join(down)
    return line


def muster_lines(world: World) -> list[str]:
    """The muster (spec M3 §5.1): the watch bill station by station, and the posts."""
    crew = _crew(world)
    if crew is None:
        return ["There is no ship's company mustered in this ship."]
    sail_room(world.ship)  # gives the crew its sail room for the muster's line (spec 3b §6.3)
    lines = crew.describe(world.clock)
    from freesail.world.transfer import passage_words

    passage = passage_words(world)
    if passage:
        # her men in her boat for another ship of his (package 60), in neither muster
        lines.append(passage)
    people = getattr(world, "people", None)
    if people is not None and getattr(people, "_built", False):
        # the named few in their places (spec M7b §14; package 53, truth 100): where each
        # is, by his state, as `the people` says it; once they are mustered, so that the
        # muster (a driver's query, never replayed) musters nobody
        lines.append(
            "The people's places: "
            + "; ".join(f"{p.name}, {people.state_words(p)}" for p in people.all)
            + "."
        )
    return lines


def sail_room_lines(world: World) -> list[str]:
    """The `the sail room` query (spec 3b §6.3): every sail in it, by kind of canvas."""
    return sail_room(world.ship).inventory_lines()


# The words of the `the booms` query (package 30b), as the console takes them; the ship
# takes the same words through the vocabulary (`the booms`, object `query`).
BOOMS_QUERIES = (
    "the booms",
    "booms",
    "the spare spars",
    "spare spars",
    "show the booms",
    "show the spare spars",
)


def booms_lines(world: World) -> list[str]:
    """The `the booms` query (package 30b): the spare spars aboard, by class, in the form
    of `the sail room`. A ship with no parts has none."""
    ship = world.ship
    if not hasattr(ship, "spars"):
        return ["There are no booms in this ship."]
    return booms(ship).inventory_lines()
