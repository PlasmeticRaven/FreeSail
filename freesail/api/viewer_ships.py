"""The ships in sight, served for the WebGL view to draw (package 135, step 6).

The WebGL pilot's route (`GET /api/pilot/ships`, `freesail/ui/pilot_ships.py` at 409042f) moved
into the game's snapshot as `ships`, under the rule of the lead's nudges 165 and 203: what can be
seen is drawn where it truly lies from her, and nothing served pairs an identity the chart knows
(a ship's name not yet made out among them) with its true offset from her.

What is served of each, the nearest first:
- only the sails the lookout has in sight (`the strangers`), and of them the nearest so many
  (`most_served`): the player's setting (`view.ships_most`), else as many as the world may keep
  at full detail, and never fewer than the pilot page's four. The page draws every ship served,
  so that this is the one limit (the owner, 2026-12-22; it was four here and four in the page);
- where she truly lies from her, in her own axes: `at`, metres ahead and to starboard, and
  `range_m`; her heading less hers and her heel. A ship seen is seen (rule 1);
- `key`, the key the doors serve her under everywhere else (`sail_keys.key_of`: her sighting by
  this hull's lookout), never her id: a vessel's id is often her name (the naval cruise's
  `lark`), and her name is served only as the lookout has made it out (`name`, the reading's
  own), with her `made_out` level. It is set here and not left to the door (`sail_keys.served`,
  which passes a key as it is), so that no reader of the snapshot has her id beside her true
  place;
- what the deck can see of her (`snap`, in the snapshot's own shape): her sails and spars, her
  guns as an eye sees them (housed or run out, never loaded nor their count: nudge 291) and the
  rounds she fires as they are fired, her shot holes, the apparent wind at her; her lines within
  `LINES_M` (the pilot's distance, the lead's nudge 203); her flags once the lookout has made out
  her colours (`COLOURS_MADE_OUT`: a nation not yet made out is in no answer, nudge 365); her
  lights and her night signals as she shows them, with neither their book nor their meaning
  (the lead's ruling 8: reading a signal is a station's work with its book);
- her length and her roll's period as an eye times it (`ROLL_TIMED_S`) and as she was built
  (`_as_built`: nothing of the water in her), for riding the drawn sea.

Every one of these is held one level down and to the last by an exact table (`SEEN` for the
snapshot, `DRAWN` for her drawing; the lead's nudge 334, must 1): what is drawn from is served,
and what only her own people have of her, in her books or by sounding a spar, is not. Her guns'
calibres and names, her tons, her draught, her stability, what a spar will bear and how badly it
is hurt are the lookout's to make out and a prize's to be told.

Never a place on the globe: no latitude or longitude, no port, berth or destination of hers, no
words but those of what she shows. Her drawing is served by her key while she is in sight
(`graph_of`). A ship awake is read from her hull as her own snapshot reads her; a ship asleep
from a copy of her ship loaded from her file and set by her far body's word, as the pilot's
(`_Copies`). Nothing of the world is changed; the copies are kept beside the World, never in it.
"""

from __future__ import annotations

import dataclasses
import math
import weakref
from types import SimpleNamespace
from typing import Any

from freesail.api import queries, sail_keys, viewer_flags, viewer_guns
from freesail.ship.schema import PORT_X_M

# Her roll as an eye with a watch has it, to the half second: to the hundredth it gave back the
# stability her drawing leaves out (T = 2 pi k / sqrt(g GM), her beam being drawn).
ROLL_TIMED_S = 0.5
SHIPS_LEAST = 4  # served with no number set, however low the cap (the pilot page's four)
# The most drawn in a picture given to a model (`ui.painter`), whatever the player's setting: as
# many as may be at full detail, and never more than these (the owner, 2026-12-23, V-g59)
SHIPS_PICTURED = 12
# her lines within this (the pilot's distance, nudge 203), and as far her oars and her guns'
# carriages' paint
LINES_M = 1_500.0
# her flags and hoists from the level at which the lookout has made out her colours, and at no
# distance of the view's own (`Lookout.made_out`; the lead's nudge 365: within the pilot's 4,000 m
# the page had a cutter's tricolour while her people had "a cutter", her colours not made out)
COLOURS_MADE_OUT = 2
# her shot holes within this, as her lines are (the lead's nudge 291, should (a): her state by
# distance; a hole a foot across is not seen from a mile and more, judgement)
HOLES_M = LINES_M

_COPIES: weakref.WeakKeyDictionary[Any, _Copies] = weakref.WeakKeyDictionary()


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


# What an eye sees of another ship as she sails, field by field to the last (the lead's nudges 291
# and 334): a None is served as it stands, a table is the exact set within, in a list or alone.
# - Her guns: each housed, run out or cast loose, its port shut by the sea, a pivot's training;
#   never whether it is loaded, how many rounds it has fired, nor the tick of its last: those are
#   her gunner's books.
# - A round she fires is seen as it is fired: her rounds of the last half minute, each its gun, its
#   tick, its moment and the size of its smoke (`smoke`), and not whether it was a signal's (a
#   blank and a shotted round look alike) nor its charge.
# - Her spars: standing, wrecked or sent down; never how sound (`condition`), which her carpenter
#   sounds for.
# - A hoist by its place and its flags; never its key, which begins with who made it: her id.
SEEN: dict[str, Any] = {
    "ship": {"heading": None, "heel": None, "tack": None},
    "wind": {"apparent_angle": None, "apparent_speed": None, "mean_speed": None},
    "sails": dict.fromkeys(
        ("id", "class", "state", "reefs", "backed", "shivering", "sheet_angle", "lug_side")
        + ("yard_lowered", "shifting", "sheet_side")
    ),
    "spars": dict.fromkeys(("id", "class", "state", "brace_angle", "rigged_out")),
    "lines": dict.fromkeys(("id", "class", "state", "hauled")),
    "guns": dict.fromkeys(("id", "state", "shut", "train_deg")),
    "carriages": None,
    "rounds": dict.fromkeys(("gun", "tick", "moment", "smoke")),
    "damage": {"holes": dict.fromkeys(("side", "x_m", "z_m", "diameter_m", "plugged"))},
    "flags": dict.fromkeys(("place", "name", "nation", "words", "drawing")),
    "hoists": {
        "place": None,
        "words": None,
        "flags": dict.fromkeys(("name", "words", "drawing")),
    },
    "dressed": None,
    "lights": None,
    "night_signals": dict.fromkeys(("shown", "since", "breaks_out")),
    # a boat's oars, as an eye has them: how many, out or laid in, and pulling
    "oars": dict.fromkeys(("number", "out", "manned", "stroke")),
}


def only(value: Any, fields: Any) -> Any:
    """`value` by the exact table `fields` (`SEEN`, `DRAWN`): a mapping cut to the table's own
    keys and each of them by its own table, a list one by one; None serves it as it stands."""
    if fields is None or value is None:
        return value
    if isinstance(value, dict):
        return {k: only(value[k], within) for k, within in fields.items() if k in value}
    return [only(v, fields) for v in value]


def _smoke(ship: Any, gun_id: str) -> float:
    """The size of a round's smoke as an eye has it, against a charge of six pounds', to a tenth:
    the page's own plume (the cube root of the charge, `projection.js`), and no charge."""
    from freesail.ship.parts import filed_charge_lb

    gun = ship.guns.get(gun_id)
    if gun is None:
        return 1.0
    charges = getattr(getattr(ship, "fit_spec", None), "charges", None)
    return round((filed_charge_lb(charges, gun.kind, gun.pounder) / 6.0) ** (1.0 / 3.0), 1)


def _seen(
    world: Any, ship: Any, snap: dict[str, Any], range_m: float, made_out: int
) -> dict[str, Any]:
    """What an eye sees of her, by `SEEN`: her flags once her colours are made out
    (`COLOURS_MADE_OUT`); the paint of her guns' carriages by how near she is, as her lines and her
    oars are, whether or not her ensign has been read (`LINES_M`; the lead's nudge 983), and said in
    no words; and her lights and night signals, as she shows them; each round with the size of its
    smoke."""
    snap["rounds"] = [{**r, "smoke": _smoke(ship, r["gun"])} for r in snap.get("rounds", [])]
    if range_m > HOLES_M:
        # her shot holes, and whether plugged, only within the near band (should (a))
        snap["damage"] = {"holes": []}
    read = made_out >= COLOURS_MADE_OUT
    snap["flags"] = viewer_flags.flags(world, ship) if read else []
    snap["hoists"] = viewer_flags.hoists(world, ship) if read else []
    snap["dressed"] = viewer_flags.dressed(world, ship) if read else []
    snap.pop("carriages", None)
    snap.update(viewer_guns.carriages(ship) if range_m <= LINES_M else {})
    snap["lights"] = viewer_flags.lights(ship)
    snap["night_signals"] = viewer_flags.night_signals(ship)
    return only(snap, SEEN)


def _awake_snap(world: Any, hull: Any, range_m: float, made_out: int) -> dict[str, Any]:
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
    # her oars are as thin as her lines, and are made out as far
    oars = queries.oars_block(ship) if range_m <= LINES_M else None
    if oars is not None:
        out["oars"] = oars
    return _seen(world, ship, out, range_m, made_out)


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

    def snap(self, world: Any, vessel: Any, range_m: float, made_out: int) -> dict[str, Any] | None:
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
        # her flags as her far body flies them, read by her copy's rig while it is made and taken
        # out after (the register of stores into an `extra`, carried fault 142: the copy is of no
        # world and is in no checkpoint, and keeps nothing of one snapshot for the next)
        ship.extra["signals"] = _locker(vessel)
        try:
            out: dict[str, Any] = {
                "ship": {
                    "heading": heading,
                    "heel": 0.0,
                    "tack": "starboard" if theta >= 0.0 else "larboard",
                },
                "wind": {
                    "apparent_angle": float(
                        getattr(ship.dyn, "apparent_wind_angle", theta) or theta
                    ),
                    "apparent_speed": float(world.wind.speed),
                    "mean_speed": float(world.wind.speed),
                },
            }
            out.update(_rig(ship, queries._sail_state, range_m <= LINES_M))
            _guns_as_made_out(world, vessel, ship)
            out["guns"] = viewer_guns.snapshot_guns(ship.guns.values(), ())
            out["rounds"] = []
            out["damage"] = {"holes": []}
            return _seen(world, ship, out, range_m, made_out)
        finally:
            ship.extra.pop("signals", None)


def _guns_as_made_out(world: Any, vessel: Any, ship: Any) -> None:
    """A far ship's copy's guns as the lookout has made them out (the lead's nudge 291, should
    (b): the copy showed them housed after the lookout said she ran them out): run out on the
    side she shows us once he has said so (`Lookout._making_ready`), else housed."""
    from freesail.world.geo import bearing_and_distance

    said = (getattr(getattr(world, "lookout", None), "_ready_said", None) or {}).get(
        f"sail:{vessel.id}"
    ) or {}
    out = said.get("guns") is True
    side = None
    if out and getattr(world, "position", None) is not None:
        to_us, _d = bearing_and_distance(vessel.position, world.position)
        off = (to_us - float(vessel.heading_deg) + 180.0) % 360.0 - 180.0
        side = "starboard" if off > 0 else "larboard"
    for g in ship.guns.values():
        shown = out and getattr(g, "side", None) in (side, None)
        g.cast_loose = g.run_out = shown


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


def _as_built(body: Any) -> Any:
    """What her roll is worked from: her beam, her length and the stability of her file, the same
    for every ship of her build and at every hour. As she floats it falls with the water loose in
    her, and half a centimetre of it moved the frigate's roll by its half second (nudge 365)."""
    from freesail.physics.motion import Particulars

    spec = getattr(getattr(body, "hull", None), "spec", None)
    if spec is None:
        return Particulars()
    return dataclasses.replace(Particulars.of(body), gm_m=float(spec.gm_m))


def most_served(world: Any, most: int | None = None) -> int:
    """The most ships served: `most` as it was set, else as many as this world may keep at full
    detail (`crews.most_at_full_detail`), and then never fewer than `SHIPS_LEAST`."""
    if most is not None:
        return max(0, int(most))
    from freesail.world.crews import most_at_full_detail

    return max(SHIPS_LEAST, most_at_full_detail(world))


def most_pictured(world: Any) -> int:
    """The most ships in a picture given to a model: the world's own number (`most_served` with none
    set), or `SHIPS_PICTURED`, whichever is lower."""
    return min(most_served(world), SHIPS_PICTURED)


def how_many_in_sight(world: Any) -> int:
    """How many sails the hull has in sight, those too many to be drawn among them."""
    if getattr(world, "position", None) is None or getattr(world, "is_observer", False):
        return 0
    return len(_in_sight(world))


def ships(world: Any, most: int | None = None) -> list[dict[str, Any]]:
    """The snapshot's `ships`: each sail in sight, the nearest `most_served`, as above; none on
    the plane, for an observer with no hull followed, or with no lookout."""
    own_pos = getattr(world, "position", None)
    if own_pos is None or getattr(world, "is_observer", False):
        return []
    own_heading = _heading_rad(world)
    out: list[dict[str, Any]] = []
    limit = most_served(world, most)
    for item, vessel in _in_sight(world):
        if len(out) >= limit:
            break
        hull = getattr(vessel, "crew", None)
        awake = hull is not None and getattr(hull, "awake", False)
        at, dist = relative_place(own_pos, own_heading, hull.position if awake else vessel.position)
        level = int(item.get("made_out", 0) or 0)
        if awake:
            snap = _awake_snap(world, hull, dist, level)
        else:
            snap = _copies(world).snap(world, vessel, dist, level)
        if snap is None:
            continue
        particulars = _as_built(hull.ship if awake else _copies(world).ship_of(vessel))
        entry: dict[str, Any] = {
            "key": sail_keys.key_of(world, vessel.id),
            "made_out": level,
            "at": [round(at[0], 1), round(at[1], 1)],
            "range_m": round(dist, 1),
            "heading": snap["ship"]["heading"] - own_heading,
            "heel": snap["ship"]["heel"],
            "snap": snap,
            "roll_period_s": round(particulars.roll_period_s / ROLL_TIMED_S) * ROLL_TIMED_S,
            "length_m": round(particulars.length_m, 2),
        }
        if item.get("name"):
            entry["name"] = str(item["name"])  # as the lookout has made it out (package 95)
        out.append(entry)
    return out


# The fields of her drawing, exactly and to the last (the lead's nudges 291, must 1, and 334, must
# 1), as `SEEN`'s: the parts the page draws her from and their sizes in her own frame, nothing
# that names her and nothing out of her books. Her name is served only as the lookout has made it
# out, in the snapshot's `ships` (`name`); a far ship's copy carries her ship file's name, which
# is no name of hers at all (the naval cruise's Lark served as "Sherbourne").
# Left out: of her hull, what she weighs, her stability, her draught, the draughtsman's lines the
# drawn stations were made from and the marks of what was judged; of a spar, what it bears and how
# far it braces; of a gun, its name, its calibre by any word (`pounder`, `kind_words`, `bore_m`)
# and its charge. A gun's length and its outside at the breech and the muzzle are drawn from and
# stay, and its kind (the lead's ruling, nudge 334).
DRAWN: dict[str, Any] = {
    "hull": {
        **dict.fromkeys(("length_waterline_m", "beam_m", "deck_height_m", "stations")),
        "open": dict.fromkeys(("oars",)),
        "profile": {
            **dict.fromkeys(
                ("rail_m", "breadth_m", "stem_m", "stern_m", "wales_m", "channel_wales_m", "head_m")
                + ("head_top_m", "head_spar_m", "section_m", "decks_m", "ports_m", "port_size_m")
                + ("port_own_size_m",)
            ),
            "form": {
                "head": None,
                "stern": dict.fromkeys(
                    ("type", "knuckle_z_m", "transom_hb_m", "round_up_m", "lights_m", "galleries_m")
                ),
            },
        },
    },
    "spars": {
        **dict.fromkeys(
            ("id", "class", "x_m", "height_m", "length_m", "parent", "side", "brace_angle", "rake")
            + ("rigged_out",)
        ),
        "top": dict.fromkeys(("height_m", "breadth_m", "length_m")),
    },
    "sails": dict.fromkeys(
        ("id", "class", "roles", "area_m2", "x_m", "centre_height_m", "reef_bands", "reef_factor")
        + ("side", "state", "reefs", "sheet_angle", "dipping", "flying", "sheeted_to")
        + ("corners_m", "settee", "cut_at_mast")
    ),
    "lines": dict.fromkeys(("id", "class", "of", "side", "state", "hauled")),
    "guns": dict.fromkeys(
        ("id", "kind", "place", "side", "how", "x_m", "axis_z_m", "deck_z_m", "train_deg")
        + ("length_m", "breech_m", "muzzle_m")
    ),
    "ports": dict.fromkeys(("deck", "x_m", "sill_m", "width_m", "top_m", "guns")),
    "boats": dict.fromkeys(("id", "towed", "length_m")),
}


def drawing(ship: Any, range_m: float = 0.0) -> dict[str, Any]:
    """Her drawing as a page is served it: `queries.ship_graph` by `DRAWN`, her boats by their
    part and length alone (a boat's name is her ship's: "the Renard's launch"). Her ports of a size
    of their own are told from the rest of their deck's as far as her lines are (`LINES_M`; the
    lead's nudge 991), and beyond it every port of a deck is of its deck's size."""
    graph = only(queries.ship_graph(ship), DRAWN)
    return graph if range_m <= LINES_M else _ports_of_one_size(graph)


def _ports_of_one_size(graph: dict[str, Any]) -> dict[str, Any]:
    """Her drawing with no port told from the rest of its deck's: each that has a size of its own
    (`port_own_size_m`) at its deck's, and the size not said."""
    profile = (graph.get("hull") or {}).get("profile") or {}
    own = profile.pop("port_own_size_m", None) or {}
    sizes = profile.get("port_size_m") or {}
    for port in graph.get("ports") or ():
        if any(abs(x - port["x_m"]) <= PORT_X_M for x, _w, _d in own.get(port["deck"], ())):
            width, depth = sizes[port["deck"]]
            port["width_m"] = width
            port["top_m"] = round(min(port["top_m"], port["sill_m"] + depth), 3)
    return graph


def graph_of(world: Any, key: str, most: int | None = None) -> dict[str, Any] | None:
    """Her drawing (`drawing`) by the key she is served under, only while she is among the sails
    served (`most` as `ships` was given it); None for any other key, and where two of them answer
    to it."""
    near = _in_sight(world)[: most_served(world, most)]
    hers = [v for _item, v in near if sail_keys.key_of(world, v.id) == key]
    if len(hers) != 1:
        return None
    hull = getattr(hers[0], "crew", None)
    awake = hull is not None and getattr(hull, "awake", False)
    ship = hull.ship if awake else _copies(world).ship_of(hers[0])
    if ship is None:
        return None
    place = hull.position if awake else hers[0].position
    return drawing(ship, relative_place(world.position, 0.0, place)[1])
