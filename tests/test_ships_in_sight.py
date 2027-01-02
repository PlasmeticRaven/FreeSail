"""Package 135, step 6: the ships in sight served for the WebGL view (`api.viewer_ships`).

Each sail the lookout has in sight is served where she truly lies from her, in her own axes,
while she is seen; under a key of her own for the World, never her id (often her name); her
name only as the lookout has made it out, and her flags once he has made out her colours; her lines
within the pilot's distance; her night signals as she shows them, with neither their book nor their
meaning; the nearest so many, by the player's setting or the world's full-detail cap.
One out of sight is not served, nor is her drawing.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import pytest

from freesail import units
from freesail.api import queries, sail_keys, viewer_guns, viewer_ships
from freesail.world.geo import bearing_and_distance, destination
from freesail.world.ships import COLOURS_MADE_OUT_NM
from freesail.world.signals import Hoist, vessel_locker
from tests.test_brains import put, world_at
from tests.test_view_geometry import NODE, ROOT, run_js


def _with_a_cutter(cables: float, bearing_deg: float = 180.0, name: str = "Renard") -> tuple:
    """The King's frigate south of the Lizard at seed 7, with a French privateer cutter under
    British colours so many cables off on a true bearing from her (truth 7-143's)."""
    w = world_at(49.5, -5.5)
    w.run(60)
    off = destination(w.position, bearing_deg, cables * units.CABLE)
    v = put(
        w,
        "cutter",
        "france",
        {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg},
        "cruising off the Lizard within 10 miles",
        intent="cruise for prizes off the Lizard within 10 miles",
        colours="British",
        name=name,
    )
    return w, v


# What is served of another ship, to the last field: every path of her entry in the snapshot and
# of her drawing (the lead's nudge 334, must 1). A field added later is one of these changed, and
# seen at a gate. A part's own id, a mast's role or a deck's word is a key of the file's and no
# field: `roles`, `ports` and the decks are followed no further.
SERVED = frozenset(
    """key made_out at range_m heading heel roll_period_s length_m name
    snap.sweeps.number snap.sweeps.out snap.sweeps.manned snap.sweeps.stroke
    snap.ship.heading snap.ship.heel snap.ship.tack
    snap.wind.apparent_angle snap.wind.apparent_speed snap.wind.mean_speed
    snap.sails.id snap.sails.class snap.sails.state snap.sails.reefs snap.sails.backed
    snap.sails.shivering snap.sails.sheet_angle snap.sails.lug_side snap.sails.yard_lowered
    snap.sails.shifting snap.sails.sheet_side
    snap.spars.id snap.spars.class snap.spars.state snap.spars.brace_angle snap.spars.rigged_out
    snap.lines snap.lines.id snap.lines.class snap.lines.state snap.lines.hauled
    snap.guns snap.guns.id snap.guns.state snap.guns.shut snap.guns.train_deg snap.carriages
    snap.rounds snap.rounds.gun snap.rounds.tick snap.rounds.moment snap.rounds.smoke
    snap.damage.holes snap.damage.holes.side snap.damage.holes.x_m snap.damage.holes.z_m
    snap.damage.holes.diameter_m snap.damage.holes.plugged
    snap.flags snap.flags.place snap.flags.name snap.flags.nation snap.flags.words
    snap.flags.drawing
    snap.hoists snap.hoists.place snap.hoists.words snap.hoists.flags.name
    snap.hoists.flags.words snap.hoists.flags.drawing
    snap.dressed snap.lights
    snap.night_signals snap.night_signals.shown snap.night_signals.since
    snap.night_signals.breaks_out
    snap.oars.number snap.oars.out snap.oars.manned snap.oars.stroke""".split()
)
DRAWN = frozenset(
    """hull.length_waterline_m hull.beam_m hull.deck_height_m hull.stations hull.open.oars
    hull.bulkheads_m hull.cabin_m hull.wardroom_m hull.quarters_m
    hull.profile.rail_m hull.profile.breadth_m hull.profile.stem_m hull.profile.stern_m
    hull.profile.wales_m hull.profile.channel_wales_m hull.profile.head_m
    hull.profile.head_top_m hull.profile.head_spar_m hull.profile.section_m
    hull.profile.decks_m hull.profile.ports_m hull.profile.port_size_m
    hull.profile.form.head hull.profile.form.stern.type hull.profile.form.stern.knuckle_z_m
    hull.profile.form.stern.transom_hb_m hull.profile.form.stern.round_up_m
    hull.profile.form.stern.lights_m hull.profile.form.stern.galleries_m
    spars.id spars.class spars.x_m spars.height_m spars.length_m spars.parent spars.side
    spars.brace_angle spars.rake spars.rigged_out
    spars.top.height_m spars.top.breadth_m spars.top.length_m
    spars.channel.aft_m spars.channel.fore_m spars.channel.height_m spars.channel.shrouds
    spars.channel.backstays spars.channel.shroud_in spars.channel.topmast_shroud_in
    spars.channel.backstay_in spars.channel.deadeye_in spars.channel.at_m
    sails.id sails.class sails.roles sails.area_m2 sails.x_m sails.centre_height_m
    sails.reef_bands sails.reef_factor sails.side sails.state sails.reefs sails.sheet_angle
    sails.dipping sails.flying sails.sheeted_to sails.corners_m sails.settee sails.cut_at_mast
    lines.id lines.class lines.of lines.side lines.state lines.hauled
    guns guns.id guns.kind guns.place guns.side guns.how guns.x_m guns.axis_z_m guns.deck_z_m
    guns.train_deg guns.length_m guns.breech_m guns.muzzle_m
    ports ports.deck ports.x_m ports.sill_m ports.width_m ports.top_m ports.guns
    boats.id boats.towed boats.length_m""".split()
)
WITHIN = (
    "roles",
    "guns",
    "bulkheads_m",
    "cabin_m",
    "wardroom_m",
    "quarters_m",
    "decks_m",
    "ports_m",
    "port_size_m",
    "drawing",
    "dressed",
)


def paths(value: Any, at: str = "") -> set[str]:
    """Every field served, by its path; a list by what is in it, or by itself where it is empty
    or holds figures; those of `WITHIN` that are mappings are one field."""
    return {p for p, _ in served_leaves(value, at)}


def served_leaves(value: Any, at: str = "") -> list[tuple[str, Any]]:
    if isinstance(value, dict) and not (at and at.split(".")[-1] in WITHIN):
        return [
            leaf for k, v in value.items() for leaf in served_leaves(v, f"{at}.{k}" if at else k)
        ]
    if isinstance(value, list) and value and isinstance(value[0], dict):
        if at.split(".")[-1] not in ("drawing", "dressed"):
            return [
                leaf for v in value for k, x in v.items() for leaf in served_leaves(x, f"{at}.{k}")
            ]
    return [(at, value)]


def _strings(value: Any) -> list[str]:
    if isinstance(value, dict):
        return [s for k, v in value.items() for s in [str(k), *_strings(v)]]
    if isinstance(value, list):
        return [s for v in value for s in _strings(v)]
    return [value] if isinstance(value, str) else []


def test_a_ship_in_sight_is_served_where_she_truly_lies_from_her_under_a_key_of_her_own():
    w, v = _with_a_cutter(18.0)
    w.run(120)
    served = viewer_ships.ships(w)
    assert len(served) == 1
    s = served[0]
    assert s["key"].startswith("sail-") and len(s["key"]) == 13
    assert s["key"] == sail_keys.key_of(w, v.id)
    # where she truly lies, in her own axes, and her heading less hers
    bearing, dist = bearing_and_distance(w.position, v.position)
    rel = math.radians(bearing) - float(w.readings["heading"])
    assert abs(s["range_m"] - dist) <= 0.1
    assert abs(s["at"][0] - dist * math.cos(rel)) <= 0.1
    assert abs(s["at"][1] - dist * math.sin(rel)) <= 0.1
    assert abs(s["heading"] - (math.radians(v.heading_deg) - float(w.readings["heading"]))) < 1e-9
    # nothing served of her names her or her id while she is a stranger
    assert "name" not in s
    words = " ".join(_strings(s)).lower()
    assert "renard" not in words and v.id.lower() not in words
    assert "latitude" not in words and "lat_deg" not in words and "lon_deg" not in words
    # her drawing by her key while she is in sight; by no other key
    graph = viewer_ships.graph_of(w, s["key"])
    assert graph is not None and graph["sails"]
    assert viewer_ships.graph_of(w, "sail-00000000") is None
    # her drawing names her not at all, by the exact set of its fields (the lead's nudge 291,
    # must 1: it served "Renard", and a far ship's copy her file's name): a field added later is
    # this test's `DRAWN` changed, and seen at a gate
    assert paths(graph) <= DRAWN, paths(graph) - DRAWN
    assert set(graph) == {p.split(".")[0] for p in DRAWN} - ({"boats"} - set(graph))
    drawn = " ".join(_strings(graph)).lower()
    assert "renard" not in drawn and v.id.lower() not in drawn
    # the snapshot carries the same, and as the doors serve it the strangers' item is under that
    # key too: one key for one sail, wherever she is served (the lead's nudges 291 and 300)
    snap = queries.snapshot(w)
    assert [x["key"] for x in snap["ships"]] == [s["key"]]
    page = sail_keys.served(w, snap)
    assert page["ships"] == snap["ships"]
    assert [i["id"] for i in page["strangers"]["items"]] == [s["key"]]


def test_her_name_is_served_only_as_the_lookout_has_made_it_out():
    """Spoken within hail she gives a name (under false colours, a lie): the deck knows her by
    it, and so is the view served it; before, no name."""
    w, v = _with_a_cutter(2.0)
    w.run(60)
    assert "name" not in viewer_ships.ships(w)[0]
    said = w.submit("hail her")
    assert said.kind == "hail.answered", said.text
    w.run(60)
    item = next(i for i in w.readings.value("strangers")["items"] if i["id"] == v.id)
    s = viewer_ships.ships(w)[0]
    assert item["name"] and s["name"] == item["name"]
    assert "Renard" not in s["name"]  # the name she gave, as the deck has it


def test_a_ship_out_of_sight_is_not_served_nor_her_drawing():
    w, v = _with_a_cutter(25.0 * 10.0)  # 25 miles: hull down and beyond
    w.run(120)
    assert not w.readings.value("strangers")["items"]
    assert viewer_ships.ships(w) == []
    assert viewer_ships.graph_of(w, sail_keys.key_of(w, v.id)) is None


def test_her_lines_are_served_within_the_pilots_distance():
    near, _ = _with_a_cutter(6.0)  # 1,111 m
    mid, _ = _with_a_cutter(18.0)  # 3,334 m
    far, _ = _with_a_cutter(30.0)  # 5,556 m
    for w in (near, mid, far):
        w.run(60)
    (n,), (m,), (f,) = (viewer_ships.ships(w) for w in (near, mid, far))
    assert n["range_m"] <= viewer_ships.LINES_M and n["snap"]["lines"]
    assert m["range_m"] > viewer_ships.LINES_M and m["snap"]["lines"] == []
    # her sails and spars at every distance in sight
    assert all(x["snap"]["sails"] and x["snap"]["spars"] for x in (n, m, f))


@pytest.mark.parametrize("cables", (18.0, 19.8, 30.0))
def test_her_colours_are_served_when_the_lookout_has_made_them_out_and_not_before(cables):
    """Her flags are in the page's answer when her nation is in her people's, and never sooner (the
    lead's nudge 365): served within a distance of the view's own, 4,000 m, a cutter's colours were
    on the page at 3,867 m while the lookout, who reads them at two miles, had "a cutter". So with
    the plain eye at 3,334, 3,867 and 5,556 m; and once a glass has made them out they are served,
    at whatever distance. So with the signal she has flying, and with the flags she is dressed in:
    with neither up, one served at any distance passed here (the view's game-side reader)."""

    def seen(w, locker):
        locker.dressed = True  # her people undress her on a day their nation does not keep
        (s,), (item,) = viewer_ships.ships(w), w.readings.value("strangers")["items"]
        flown = s["snap"]["flags"]
        assert bool(flown) == (item["nation"] is not None) == (item["made_out"] >= 2), (s, item)
        for flags in ("hoists", "dressed"):
            assert bool(s["snap"][flags]) == bool(flown), (flags, s["range_m"])
        return bool(flown), s["range_m"]

    w, v = _with_a_cutter(cables)
    w.run(60)
    locker, tick = vessel_locker(v), w.clock.tick
    locker.flying.append(
        Hoist(book="numerary", meaning="", by=v.id, since=tick, breaks_out=tick, numbers=(16,))
    )
    read, off = seen(w, locker)
    assert read == (off <= COLOURS_MADE_OUT_NM * units.NAUTICAL_MILE), off
    w.submit("the glass on the sail")
    w.run(120)
    read, off = seen(w, locker)
    assert read, off


def test_her_night_signals_are_served_as_she_shows_them_with_no_book_meaning_or_key():
    w, v = _with_a_cutter(6.0)
    w.run(60)
    tick = w.clock.tick
    shown = "two lights at the mizzen peak"
    vessel_locker(v).flying.append(
        Hoist(book="night", meaning="to tack", by=v.id, since=tick, breaks_out=tick, shown=shown)
    )
    (s,) = viewer_ships.ships(w)
    assert s["snap"]["night_signals"] == [{"shown": shown, "since": tick, "breaks_out": tick}]
    assert "to tack" not in json.dumps(s) and v.id not in json.dumps(s)


def test_the_nearest_are_served_nearest_first_as_many_as_may_be_at_full_detail_or_as_set():
    """The owner's word of 2026-12-22: the view showed the nearest four whatever the cap. With no
    number set it is the full-detail cap in force with the hulls a model holds over it, and never
    fewer than four; a number set is that number, nought among them; and a ship's drawing is served
    to the same limit as she is."""
    from freesail.world import crews

    w, _ = _with_a_cutter(6.0)
    for i, cables in enumerate((14.0, 8.0, 20.0, 11.0)):
        off = destination(w.position, 60.0 * (i + 1), cables * units.CABLE)
        put(
            w,
            "merchant brig",
            "britain",
            {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg},
            "bound for Falmouth",
            intent="bound for Falmouth",
            name=f"Brig {i}",
        )
    w.run(120)
    assert len(w.readings.value("strangers")["items"]) == 5
    for crewed, most in (
        ({}, crews.CREWED_CAP + crews.HELD_OVER_CAP),
        ({"cap": 12}, 12 + crews.HELD_OVER_CAP),
        ({"cap": 1}, viewer_ships.SHIPS_LEAST),
        ({"cap": 0}, viewer_ships.SHIPS_LEAST),
    ):
        w.crewed_settings = crewed
        assert viewer_ships.most_served(w) == most, crewed
        served = viewer_ships.ships(w)
        assert len(served) == min(5, most), crewed
    assert viewer_ships.SHIPS_LEAST == 4 == len(served)
    ranges = [s["range_m"] for s in served]
    assert ranges == sorted(ranges) and ranges[-1] < 20.0 * units.CABLE
    assert len({s["key"] for s in served}) == 4
    w.crewed_settings = {"cap": 12}
    every = [s["key"] for s in viewer_ships.ships(w)]
    for most in (0, 2, 5, 9):
        keys = [s["key"] for s in queries.snapshot(w, most)["ships"]]
        assert keys == every[:most], most
        drawn = [k for k in every if viewer_ships.graph_of(w, k, most) is not None]
        assert drawn == keys, most


def test_none_are_served_on_the_plane():
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    w = make_world(7, "data/ships/frigate-36.yaml", Scenario())
    w.run(10)
    assert viewer_ships.ships(w) == [] and queries.snapshot(w)["ships"] == []


def test_her_guns_are_served_as_an_eye_sees_them_and_her_rounds_as_they_are_fired():
    """The lead's nudge 291, must 3: another ship's guns were served with whether each was loaded,
    its rounds fired and the tick of its last, at any range in sight (the Renard at 1,389 m, 9 of
    14 loaded). An eye sees a gun housed or run out and its port; a round as it is fired. Near
    (her hull awake) and far (her copy) alike; and the rounds' own fields."""
    for cables in (6.0, 30.0):
        w, _v = _with_a_cutter(cables)
        w.run(60)
        (s,) = viewer_ships.ships(w)
        guns = s["snap"]["guns"]
        assert guns and all(set(g) <= {"id", "state", "shut", "train_deg"} for g in guns), guns[0]
        assert all("state" in g for g in guns)
    books = {
        "guns": [
            {
                "id": "g1",
                "state": "run out",
                "loaded": True,
                "shut": False,
                "fired": 3,
                "last_fired_tick": 90,
            }
        ],
        "rounds": [{"gun": "g1", "tick": 90, "moment": 0.25, "signal": True}],
    }
    seen = viewer_ships.only(books, viewer_ships.SEEN)
    assert seen["guns"] == [{"id": "g1", "state": "run out", "shut": False}]
    assert seen["rounds"] == [{"gun": "g1", "tick": 90, "moment": 0.25}]


def test_a_round_she_fires_is_served_by_its_smoke_and_not_its_charge():
    """Nudge 334, must 1: her drawing leaves out her guns' charges, which tell their calibre; a
    round is seen as it is fired, so it carries the size of its smoke (the page's plume, the cube
    root of the charge against six pounds'), to a tenth."""
    from freesail.combat.guns import battery_of
    from freesail.ship.parts import filed_charge_lb

    w, v = _with_a_cutter(6.0)
    w.run(60)
    ship = v.crew.ship
    gun = next(g for g in ship.guns.values() if g.serves)
    battery_of(ship).signal_round(gun.id, w.clock.tick)
    (s,) = viewer_ships.ships(w)
    (fired,) = s["snap"]["rounds"]
    assert set(fired) == {"gun", "tick", "moment", "smoke"} and fired["gun"] == gun.id
    charge = filed_charge_lb(getattr(ship.fit_spec, "charges", None), gun.kind, gun.pounder)
    assert fired["smoke"] == round((charge / 6.0) ** (1 / 3), 1) != 1.0


def test_a_far_ships_guns_are_drawn_as_the_lookout_has_made_them_out():
    """Should (b): a far ship's copy showed her guns housed even after the lookout said she ran
    them out. The copy follows what he has made out (`Lookout._making_ready`'s record): run out
    on the side she shows us once he has said so, housed before."""
    w, v = _with_a_cutter(100.0)  # ten miles: beyond the crewed range, her far body's copy
    w.run(60)
    (s,) = viewer_ships.ships(w)
    assert v.crew is None and all(g["state"] == "secured" for g in s["snap"]["guns"])
    said = w.lookout.__dict__.setdefault("_ready_said", {})
    said.setdefault(f"sail:{v.id}", {})["guns"] = True
    (s,) = viewer_ships.ships(w)
    states = [g["state"] for g in s["snap"]["guns"]]
    assert "run out" in states and "secured" in states, states  # the side she shows us alone
    said[f"sail:{v.id}"]["guns"] = False
    (s,) = viewer_ships.ships(w)
    assert all(g["state"] == "secured" for g in s["snap"]["guns"])


def test_her_shot_holes_are_served_only_within_the_near_band():
    """Should (a): her state by distance, as her lines and flags already are: her shot holes only
    within `HOLES_M`."""
    for cables, near in ((6.0, True), (18.0, False)):
        w, v = _with_a_cutter(cables)
        w.run(60)
        snap = {"damage": {"holes": [{"at": [1.0, 2.0, 3.0], "plugged": False}]}, "guns": []}
        ship = viewer_ships._copies(w).ship_of(v)
        seen = viewer_ships._seen(w, ship, snap, (6.0 if near else 18.0) * 185.2, 2)
        assert bool(seen["damage"]["holes"]) is near


# ---------------------------------------------------------------------------
# What an eye sees, and nothing out of her books (the lead's nudge 334, must 1)
# ---------------------------------------------------------------------------


def test_what_is_served_of_another_ship_is_these_fields_to_the_last():
    """Another ship's guns came to the page by calibre, her tons, her stability and how sound a
    spar was, at miles off, the exact set of her drawing's fields being held at the top level
    alone. Every field is held here, whatever it lies within: of her entry in the snapshot, near
    (her hull awake, her lines, a hole, a hoist and a night signal) and far, and of her drawing."""
    seen: set[str] = set()
    for cables in (6.0, 30.0, 100.0):
        w, v = _with_a_cutter(cables)
        w.run(60)
        ship = getattr(v.crew, "ship", None)
        if ship is not None:
            ship.spars["main.mast" if "main.mast" in ship.spars else "mast"].condition = 61.5
        tick = w.clock.tick
        vessel_locker(v).flying.append(
            Hoist(book="night", meaning="to tack", by=v.id, since=tick, breaks_out=tick, shown="x")
        )
        (s,) = viewer_ships.ships(w)
        assert paths(s) <= SERVED, paths(s) - SERVED
        seen |= paths(s)
        graph = viewer_ships.graph_of(w, s["key"])
        assert paths(graph) <= DRAWN, paths(graph) - DRAWN
        assert "61.5" not in json.dumps(s)
    assert {"snap.lines.id", "snap.guns.state", "snap.flags.drawing"} <= seen
    # and by the tables they are served by, so that a field no scenario here shows is seen too
    assert _of_the_table(viewer_ships.DRAWN) == {p for p in DRAWN if p not in ("guns", "ports")}
    holding = {"snap." + p for p in _of_the_table(viewer_ships.SEEN)}
    assert holding == {
        p
        for p in SERVED
        if p.startswith("snap.") and not any(q.startswith(p + ".") for q in SERVED)
    }


def _of_the_table(fields: dict[str, Any], at: str = "") -> set[str]:
    return {
        leaf
        for k, within in fields.items()
        for leaf in ({f"{at}{k}"} if within is None else _of_the_table(within, f"{at}{k}."))
    }


# What an eye three miles off could tell a brig of war by from a merchant brig, or could not help
# seeing: how she lies and moves, what she has set, and the size and shape of her parts, her guns
# among them as pieces of iron so long and so thick.
AN_EYE_TELLS = frozenset(
    """key at range_m heading heel roll_period_s length_m
    snap.ship.heading snap.ship.heel snap.ship.tack
    snap.wind.apparent_angle snap.wind.apparent_speed snap.wind.mean_speed
    snap.sails.id snap.sails.class snap.sails.state snap.sails.reefs snap.sails.backed
    snap.sails.shivering snap.sails.sheet_angle snap.sails.lug_side
    snap.spars.id snap.spars.class snap.spars.state snap.spars.brace_angle snap.spars.rigged_out
    snap.guns.id snap.guns.state snap.guns.shut""".split()
) | {f"part.{p}" for p in DRAWN}


def test_a_brig_of_war_and_a_merchant_brig_are_served_alike_but_for_what_an_eye_could_tell():
    """The lookout has "a brig" of either, nearly three miles off (`made_out` 1), and so has the
    page: the same fields of both, the same words, and apart in nothing but what an eye could
    tell. (Before, eighteen guns by calibre of the one, four long 6-pounders of the other.)"""
    w = world_at(49.5, -5.5)
    w.run(60)
    for bearing, kind in ((180.0, "brig-sloop"), (0.0, "merchant brig")):
        off = destination(w.position, bearing, 28.0 * units.CABLE)
        at = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
        put(w, kind, "britain", at, "bound for Falmouth", intent="bound for Falmouth", name=kind)
    w.run(120)
    said = {}
    for (item, v), s in zip(viewer_ships._in_sight(w), viewer_ships.ships(w), strict=True):
        assert s["made_out"] == item["made_out"] == 1 and "name" not in s, item
        served = {**s, "part": viewer_ships.graph_of(w, s["key"])}
        assert "pounder" not in json.dumps(served)
        said[Path(v.ship_file).stem] = served_leaves(served)
    assert set(said) == {"brig", "merchant-brig"}
    war, trade = said["brig"], said["merchant-brig"]
    assert {p for p, _ in war} == {p for p, _ in trade}
    by_path = [
        {p: [v for q, v in leaves if q == p] for p in {p for p, _ in leaves}}
        for leaves in (war, trade)
    ]
    apart = {p for p in by_path[0] if by_path[0][p] != by_path[1][p]}
    assert apart <= AN_EYE_TELLS, apart - AN_EYE_TELLS
    assert "part.guns.x_m" in apart  # she has eighteen guns to draw, and the other four


def test_her_roll_is_served_as_an_eye_times_it_and_as_she_was_built():
    """Her roll's period to the hundredth gave back the stability her drawing leaves out (the
    period goes as her beam over the root of it); an eye with a watch has it to the half second.
    And it is worked from her file's own stability: with water loose in her she rolls slower, and
    half a centimetre of it lost turned the frigate's half second (the lead's nudge 365)."""
    from freesail.physics.motion import Particulars

    w, v = _with_a_cutter(6.0)
    w.run(60)
    (s,) = viewer_ships.ships(w)
    hull = v.crew.ship.hull
    dry = Particulars.of(v.crew.ship).roll_period_s
    assert hull.free_surface_m == 0.0
    assert s["roll_period_s"] * 2 == int(s["roll_period_s"] * 2)
    assert abs(s["roll_period_s"] - dry) <= 0.25
    v.crew.water.state.tons = 20.0
    w.run(60)
    wet = Particulars.of(v.crew.ship).roll_period_s
    assert hull.free_surface_m > 0.0 and wet > dry + 0.5, (dry, wet)  # she is far gone
    (flooded,) = viewer_ships.ships(w)
    assert flooded["roll_period_s"] == s["roll_period_s"]


# One of each rig's cut and each profile's keys; every file of them is the slow tier's
DRAWN_HERE = ("cutter", "frigate-36", "lugger", "tartane", "merchant-brig", "boat-launch-25")


@pytest.mark.skipif(NODE is None, reason="no Node to run the page's own drawing code")
@pytest.mark.parametrize("which", ["some", "every"])
def test_a_ship_is_drawn_from_what_is_served_of_her_as_from_her_whole_file(tmp_path, which):
    """What her drawing leaves out is drawn from nowhere: of every ship file, the page's own code
    makes the same figures from the cut drawing and snapshot as from the whole, but for their
    words (a gun of hers is "a gun"). A key the drawing comes to need later is seen here."""
    from freesail.ship.loader import load_ship

    files = sorted((ROOT / "data" / "ships").glob("*.yaml"))
    if which == "some":
        files = [f for f in files if f.stem in DRAWN_HERE]
    assert len(files) >= {"some": len(DRAWN_HERE), "every": 23}[which]
    whole, cut = {}, {}
    for f in files:
        ship = load_ship(str(f))
        snap = {
            "ship": {"heading": 0.0, "heel": 0.05, "tack": "starboard"},
            "wind": {"apparent_angle": 1.2, "apparent_speed": 8.0, "mean_speed": 8.0},
            **viewer_ships._rig(ship, queries._sail_state, True),
            "guns": viewer_guns.snapshot_guns(ship.guns.values(), ()),
        }
        for g in snap["guns"]:
            g["state"] = "run out"
        graph = queries.ship_graph(ship)
        whole[f.stem] = {"graph": graph, "snap": snap}
        cut[f.stem] = {
            "graph": viewer_ships.only(graph, viewer_ships.DRAWN),
            "snap": viewer_ships.only(snap, viewer_ships.SEEN),
        }
    apart = run_js(
        tmp_path,
        {"whole": whole, "cut": cut},
        """
        const bare = (k, v) => (k === "words" || k === "spec" ? undefined : v);
        const drawn = (x) => JSON.stringify(P.buildSkeleton(x.graph, x.snap).figures, bare);
        const out = { apart: [], said: [] };
        for (const n in d.whole) {
          if (drawn(d.whole[n]) !== drawn(d.cut[n])) out.apart.push(n);
          P.buildSkeleton(d.cut[n].graph, d.cut[n].snap).figures.forEach((f) => {
            if (f.kind === "gun" && out.said.indexOf(f.words) < 0) out.said.push(f.words);
          });
        }
        return out;
        """,
    )
    assert apart["apart"] == []
    assert apart["said"] == ["a gun: run out"]
