"""Package 135, step 6: the ships in sight served for the WebGL view (`api.viewer_ships`).

Each sail the lookout has in sight is served where she truly lies from her, in her own axes,
while she is seen; under a key of her own for the World, never her id (often her name); her
name only as the lookout has made it out; her lines and flags within the pilot's distances; her
night signals as she shows them, with neither their book nor their meaning; the nearest four.
One out of sight is not served, nor is her drawing.
"""

from __future__ import annotations

import json
import math
from typing import Any

from freesail import units
from freesail.api import queries, sail_keys, viewer_ships
from freesail.world.geo import bearing_and_distance, destination
from freesail.world.signals import Hoist, vessel_locker
from tests.test_brains import put, world_at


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
    # this test changed, and seen at a gate
    assert set(graph) == viewer_ships.DRAWING_FIELDS - ({"boats"} - set(graph)), sorted(graph)
    assert all(set(b) == viewer_ships.DRAWN_BOAT_FIELDS for b in graph.get("boats", []))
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


def test_her_lines_and_flags_are_served_within_the_pilots_distances():
    near, _ = _with_a_cutter(6.0)  # 1,111 m
    mid, _ = _with_a_cutter(18.0)  # 3,334 m
    far, _ = _with_a_cutter(30.0)  # 5,556 m
    for w in (near, mid, far):
        w.run(60)
    (n,), (m,), (f,) = (viewer_ships.ships(w) for w in (near, mid, far))
    assert n["range_m"] <= viewer_ships.LINES_M and n["snap"]["lines"]
    assert m["range_m"] > viewer_ships.LINES_M and m["snap"]["lines"] == []
    assert m["range_m"] <= viewer_ships.FLAGS_M and m["snap"]["flags"]
    assert f["range_m"] > viewer_ships.FLAGS_M
    assert f["snap"]["flags"] == f["snap"]["hoists"] == f["snap"]["dressed"] == []
    # her sails and spars at every distance in sight
    assert all(x["snap"]["sails"] and x["snap"]["spars"] for x in (n, m, f))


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


def test_the_nearest_four_are_served_nearest_first():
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
    served = viewer_ships.ships(w)
    assert len(served) == viewer_ships.SHIPS_SERVED == 4
    ranges = [s["range_m"] for s in served]
    assert ranges == sorted(ranges) and ranges[-1] < 20.0 * units.CABLE
    assert len({s["key"] for s in served}) == 4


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
        assert guns and all(set(g) <= set(viewer_ships.SEEN_GUN_FIELDS) for g in guns), guns[0]
        assert all("state" in g for g in guns)
        assert all(set(r) == set(viewer_ships.SEEN_ROUND_FIELDS) for r in s["snap"]["rounds"])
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
    seen = viewer_ships._seen_guns(books)
    assert seen["guns"] == [{"id": "g1", "state": "run out", "shut": False}]
    assert seen["rounds"] == [{"gun": "g1", "tick": 90, "moment": 0.25}]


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
        seen = viewer_ships._seen(w, ship, snap, (6.0 if near else 18.0) * 185.2)
        assert bool(seen["damage"]["holes"]) is near
