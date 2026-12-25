"""The rules-based captain in three layers (spec M6 §4; decision 40; package 40): the
intent read, the doctrine as data, the plan over the chart's tracks, the state machine
whose states are books loaded and unloaded by name, perception on the player's terms,
the rule of the road, the far-detail interface, and the floor under the player's ship."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

import pytest

from freesail.api.session import make_world
from freesail.core import replay as replay_mod
from freesail.core.world import Scenario
from freesail.standing import grammar as standing
from freesail.world import captains as C
from freesail.world.geo import Position, destination
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.ships import Vessel, vessel_from_spec

ROOT = Path(__file__).resolve().parents[1]
INTENT = "data/scenarios/merchant-intent.yaml"
MERCHANT = "data/scenarios/merchant-passage.yaml"
SCHOONER = "data/ships/topsail-schooner.yaml"
FRIGATE = "data/ships/frigate-36.yaml"
SHIPS = (FRIGATE, SCHOONER, "data/ships/cutter.yaml", "data/ships/brig.yaml")


def world_at(lat: float, lon: float, ship: str = SCHOONER, **kw):
    sc = Scenario(
        start_time=datetime(1805, 6, 12, 10, 0),
        wind_from_deg=270.0,
        wind_speed_kn=14.0,
        gustiness=0.0,
        variability=0.0,
        position={"lat_deg": lat, "lon_deg": lon},
        region="channel-west",
        ports=["falmouth", "plymouth", "brest"],
        **kw,
    )
    return make_world(7, ship, sc)


# -- intent ------------------------------------------------------------------------------


def test_an_intent_is_read_from_words_against_the_chart_and_the_ports_and_refused_otherwise():
    w = world_at(49.8, -5.2)
    trade = C.read_intent(w, "trade tin from Falmouth to Brest")
    assert (trade.kind, trade.cargo, trade.origin, trade.destination) == (
        "trade",
        "tin",
        "falmouth",
        "brest",
    )
    assert trade.tons is None and trade.words == "trade tin from Falmouth to Brest"
    forty = C.read_intent(w, "trade forty tons of tin from Falmouth to Brest")
    assert forty.tons == 40.0
    station = C.read_intent(w, "keep the station off Ushant within 15 miles")
    assert (station.kind, station.destination, station.radius_nm) == ("station", "ushant", 15.0)
    letter = C.read_intent(w, "carry this letter to Brest")
    assert (letter.kind, letter.destination) == ("letter", "brest")
    home = C.read_intent(w, "run home to Plymouth")
    assert (home.kind, home.destination) == ("home", "plymouth")
    bound = C.read_intent(w, "bound for 48 30 N 5 30 W")
    assert bound.kind == "passage" and bound.destination.startswith("48")
    with pytest.raises(ValueError, match="no intent a captain knows"):
        C.read_intent(w, "fish the Wolf's ground from Falmouth")
    with pytest.raises(ValueError, match="no place named 'Atlantis'"):
        C.read_intent(w, "run home to Atlantis")
    assert C.role_for(w, trade) == "merchant"
    assert C.role_for(w, station) == "kings-ship"
    assert C.role_for(w, letter) == "packet"
    assert C.role_for(world_at(49.8, -5.2, FRIGATE), home) == "kings-ship"


# -- doctrine as data -------------------------------------------------------------------


def test_every_doctrine_loads_with_sources_states_and_stimuli_the_captain_knows():
    """Each role's file gives thresholds with a source beside each figure, books for
    every state of the machine (engaging filled by package 70: the fighting book of spec
    M7 §10, four lines in every role's file, the fisherman's never loaded since her
    engage_nm is nought), and transitions whose states and stimuli the captain judges."""
    for role in C.ROLES:
        d = C.load_doctrine(role)
        assert d.role == role and d.thresholds and d.transitions
        for key, value in d.thresholds.items():
            assert d.sources.get(key), f"{role}: {key} has no source"
            assert isinstance(value, (int, float, str))
        for state in C.STATES:
            assert state in d.books, f"{role}: no book for {state}"
        assert len(d.books["engaging"]) >= 4, f"{role}: the fighting book"
        assert d.books["struck"] == ()  # the colours down: nothing to order but lying to
        for key in ("engage_nm", "engage_range_cables", "morale_start", "strike_below"):
            assert key in d.thresholds, f"{role}: {key}"
        for t in d.transitions:
            assert t.frm in C.STATES and t.to in C.STATES
            assert t.on in C.STIMULI, f"{role}: {t.on}"
            # package 75 (SW-4's reviews): a row's `unless` one stimulus or several (old: one)
            assert all(u in C.STIMULI for u in t.unless_any), f"{role}: {t.unless}"
    # the fisherman is package 43b's (the world's business), the privateer package 70's
    # (truth changed: her file exists now, a letter of marque cruising for prizes); a role
    # with no file is refused
    assert C.load_doctrine("privateer").role == "privateer"
    with pytest.raises(ValueError, match="no doctrine for the role 'pirate'"):
        C.load_doctrine("pirate")


def test_every_book_line_of_every_doctrine_parses_in_the_dialect_on_every_ship():
    """A state's book, its placeholders filled as the captain fills them, is standing
    orders the ship takes, on each of the four ships."""
    fills = {
        "mark": "the Lizard",
        "reached": "2",
        "station": "Ushant",
        "radius": "12",
        "radius_out": "20",
        "radius_in": "6",
        "port": "Brest",
        "road": "the road of Bertheaume",
        "anchorage": "the Bay of Brest",
        "anchorage_fathoms": "12",
        "cast_in": "larboard",
        "course_in": "E",
        "cast_out": "starboard",
        "course_out": "S by E",
    }
    for ship in SHIPS:
        w = world_at(49.8, -5.2, ship)
        fills["light_sail"] = w.captain._light_sail()
        fills["storm_topsail"] = w.captain._storm_topsail()
        for role in C.ROLES:
            d = C.load_doctrine(role)
            fills.update(d.thresholds)
            for state, lines in d.books.items():
                for line in lines:
                    text = line.format_map(fills)
                    rule = standing.parse_standing(w.ship, text)
                    assert rule.name, (role, state, line)


# -- the plan ---------------------------------------------------------------------------


def test_the_planner_joins_the_ports_tracks_and_the_common_track_by_the_iroise():
    """Falmouth to Brest: out by the port's `to_sea` track (the outer road steered to on
    the pilot's course and passed, the Manacles' and the Lizard's points), then the
    common track the features file names (the soundings south-west of Ushant, the
    Iroise), since the straight line from off the Lizard runs through the isles, then
    Brest's `from_sea` track to the road where the tide is waited for, and its `in`
    track through the Goulet to the Bay, where she comes to."""
    w = world_at(50.1631, -5.0345)
    intent = C.read_intent(w, "trade tin from Falmouth to Brest")
    planner = C.Planner(w)
    legs = planner.legs_for(intent, Position(50.1631, -5.0345), "falmouth")
    words = [lg.words for lg in legs]
    kinds = [lg.kind for lg in legs]
    assert words[:3] == ["Falmouth outer road", "50 00 N 4 57 W", "49 52 N 5 06 W"]
    assert kinds[:3] == ["out", "to", "to"]
    assert "the soundings seven leagues south-west of Ushant" in words
    assert "the Passage de l'Iroise" in words
    assert words.index("the soundings seven leagues south-west of Ushant") < words.index(
        "the Passage de l'Iroise"
    )
    assert kinds.count("road") == 1 and legs[kinds.index("road")].words == "the road of Bertheaume"
    assert kinds[-1] == "anchorage" and words[-1] == "the Bay of Brest"
    inner = legs[kinds.index("road") + 1 :]
    assert all(lg.reached_nm <= 0.5 for lg in inner)
    # the straight line from off the Lizard to the Iroise is not clear (the isles south
    # of Ushant), so the route takes the track; the open sea between is clear
    off_lizard = Position(49.8667, -5.1)
    iroise = w.chart.feature("iroise").position
    assert not planner.clear(off_lizard, iroise)
    soundings = w.chart.feature("soundings-off-ushant-near").position
    assert planner.clear(off_lizard, soundings) and planner.clear(soundings, iroise)
    assert planner.sea_route(off_lizard, iroise) == [
        ("the soundings seven leagues south-west of Ushant", soundings),
    ]
    assert planner.sea_route(off_lizard, soundings) == []
    tracks = C.load_tracks(w)
    assert [t.id for t in tracks] == ["channel-to-brest", "lizard-to-plymouth"]
    # a line that runs across the land is not clear, and a way round it is found: by a
    # track's marks, or a headland given an offing (a plain position to the tenth)
    behind = Position(50.05, -5.02)  # off Falmouth, inside the Manacles' line
    end = Position(49.95, -5.10)
    assert not planner.clear(behind, end)
    marks = planner.sea_route(behind, end)
    assert marks and all(isinstance(m[1], Position) for m in marks)
    plain = re.compile(r"^\d+ \d+\.\d [NS] \d+ \d+\.\d [EW]$")
    track_marks = {m[0] for t in tracks for m in t.marks}
    assert all(plain.match(m[0]) or m[0] in track_marks for m in marks)
    assert plain.match(C.plain_position(Position(48.275, -4.8)))
    assert C.plain_position(Position(48.275, -4.8)) == "48 16.5 N 4 48.0 W"


# White's eastern channel into Falmouth: a mark between the Black Rock and St Anthony's Head
# (the chart session's figures, carried fault 287), put on the port in memory. No port's file
# is changed here
CHANNEL = "50.1424 N 5.0250 W"
CARRICK = Position(50.1631, -5.0345)


def _marked(w, near: float | None):
    """Falmouth with the channel's mark in both her tracks, passed within `near` miles, or with
    nothing said of how near."""
    port = w.dealings.ports["falmouth"]
    port.tracks = port.tracks | {k: [CHANNEL, *port.tracks[k]] for k in ("in", "to_sea")}
    if near is not None:
        port.track_notes = {k: {"reached_nm": near} for k in ("in", "to_sea")}
    return port


def test_a_port_file_says_how_near_the_marks_of_its_channel_are_passed():
    """Carried faults 287 and 344: a file's `reached_nm` is how near the marks in the port's
    channel are passed, coming in and going out. Going out they are those short of the outer
    road, or short of the last, her mark at sea, where the track has no outer road; a far ship
    goes by them too. A file that says nothing is planned as it always was, and the marks at
    sea in any case."""
    from freesail.world.brains import _plan_of_legs

    def told(legs):
        return [(lg.words, lg.kind, lg.reached_nm) for lg in legs]

    w = world_at(CARRICK.lat_deg, CARRICK.lon_deg)
    planner = C.Planner(w)
    before = [planner._port_track(w.dealings.ports["falmouth"], k) for k in ("in", "to_sea")]
    assert told(before[0]) == [("Carrick Road", "anchorage", 0.5)]
    port = _marked(w, 0.2)
    inward, outward = (planner._port_track(port, k) for k in ("in", "to_sea"))
    assert told(inward) == [(CHANNEL, "to", 0.2), *told(before[0])]
    assert told(outward) == [(CHANNEL, "channel", 0.2), *told(before[1])]
    assert [lg.kind for lg in outward] == ["channel", "out", "to", "to"]
    far = _plan_of_legs(outward)
    assert far == [("to", outward[0].position, CHANNEL), *_plan_of_legs(before[1])]
    port.tracks = port.tracks | {"to_sea": [CHANNEL, "50 05 N 5 01 W", "50 00 N 4 57 W"]}
    assert [lg.reached_nm for lg in planner._port_track(port, "to_sea")] == [0.2, 0.2, 2.0]
    port.tracks = port.tracks | {"to_sea": ["carrick-road", CHANNEL, "50 05 N 5 01 W"]}
    berth_first = planner._port_track(port, "to_sea")
    assert [lg.kind for lg in berth_first] == ["channel", "channel", "to"]
    road = port.outer_road.feature_id  # as where the outer road is the berth itself (Bougie)
    port.tracks = port.tracks | {"to_sea": [road, CHANNEL, "50 00 N 4 57 W"]}
    road_first = planner._port_track(port, "to_sea")
    assert [lg.kind for lg in road_first] == ["out", "channel", "to"]
    port.track_notes = {}
    inward, outward = (planner._port_track(port, k) for k in ("in", "to_sea"))
    assert told(inward)[0] == (CHANNEL, "to", 0.4) and told(outward)[1] == (CHANNEL, "to", 2.0)


def _weighed_from_carrick_road(near: float | None, wind_deg: float = 270.0):
    """The schooner at anchor in Carrick Road at the ebb, her captain bound for Brest, the
    channel's mark in the port's file: her track until she is past the outer road or aground."""
    sc = Scenario(
        start_time=datetime(1805, 6, 12, 5, 0),
        wind_from_deg=wind_deg,
        wind_speed_kn=14.0,
        gustiness=0.0,
        variability=0.0,
        position={"lat_deg": CARRICK.lat_deg, "lon_deg": CARRICK.lon_deg},
        region="channel-west",
        ports=["falmouth", "plymouth", "brest"],
        ship_heading_deg=wind_deg,
    )
    w = make_world(7, SCHOONER, sc)
    _marked(w, near).pilot.course_out_deg = 158.0
    w.run(10)
    w.submit("let go the best bower")
    w.run(300)
    assert w.at_anchor
    w.captain.set_intent("bound for Brest")
    track = []
    for _ in range(600):
        w.run(10)
        track.append(w.position)
        if w.ship.extra.get("aground") or w.captain.leg_i >= 2:
            break
    return w, track


def test_a_captain_goes_out_by_the_channels_mark_and_not_over_the_rock():
    """Carried faults 287 and 344: she casts and stands out on the pilot's course; under way,
    she shapes her course for the mark, passes it within the file's fifth of a mile and leaves
    the Black Rock two cables off, and the outer road is shaped for when the line to it is
    clear. A file that says nothing of how near has her past the mark as she lies at her
    anchor, and her course shaped over the rock before she is under way: she strikes."""
    w, track = _weighed_from_carrick_road(0.2)
    rock = w.chart.find_feature("the Black Rock").position
    mark = w.captain.legs[0].position
    assert w.captain.leg_i == 2 and not w.ship.extra.get("aground")
    assert min(_nm(at, mark) for at in track) <= 0.2
    assert min(_nm(at, rock) for at in track) > 0.2
    under_way = next(e.tick for e in w.log if e.kind == "ship.under_way")
    shaped = [e for e in w.log if e.text.startswith("Shaped a course for")]
    assert shaped[0].tick >= under_way and "50° 09' N, 5° 02' W" in shaped[0].text
    road = next(e.text for e in shaped if "Falmouth outer road" in e.text)
    assert "crosses the Black Rock" not in road and "Black Rock within a cable" not in road

    w, track = _weighed_from_carrick_road(None)
    under_way = next(e.tick for e in w.log if e.kind == "ship.under_way")
    over = next(e for e in w.log if "crosses the Black Rock" in e.text)
    assert over.tick < under_way and "Falmouth outer road" in over.text
    assert w.ship.extra.get("aground")
    assert min(_nm(at, rock) for at in track) < 0.1


def test_past_the_channels_mark_she_stands_on_till_the_road_is_clear_of_the_rock():
    """Carried fault 344: abeam of the mark and set towards the rock, a captain does not turn
    for the outer road over it; he stands on, and turns where the line is clear. And a mark
    that has come to bear a point off the line she was laid on is shaped for again, and one
    she has run past, wider of it than the file says, is passed."""

    def off_the_mark(lon: float, lat: float = 50.1424):
        w = world_at(lat, lon, ship_heading_deg=158.0)
        port = _marked(w, 0.2)
        w.submit("set plain sail")
        w.run(1)
        captain = w.captain
        captain.legs, captain.leg_i = C.Planner(w)._port_track(port, "to_sea"), 0
        return w, captain, len(w.log)

    w, captain, n = off_the_mark(-5.0290)
    p = C.Perception.read(w)
    captain._leg_reached(captain.legs[0], p)
    assert captain.leg_i == 1 and captain._business["stands_on"]
    captain._passage(p, [], set())  # his next look: the line is foul yet
    assert captain._business["stands_on"]
    assert not [e for e in w.log[n:] if e.kind == "helm.set"]
    w, captain, n = off_the_mark(-5.0225)
    captain.leg_i, captain._business["stands_on"] = 1, True
    captain._passage(C.Perception.read(w), [], set())  # and here it is clear: she turns
    shaped = [e.text for e in w.log[n:] if e.kind == "helm.set"]
    assert len(shaped) == 1 and shaped[0].startswith("Shaped a course for Falmouth outer road")
    assert "stands_on" not in captain._business
    w, captain, n = off_the_mark(-5.0225)
    captain._leg_reached(captain.legs[0], C.Perception.read(w))
    assert captain.leg_i == 1 and "stands_on" not in captain._business
    shaped = [e.text for e in w.log[n:] if e.kind == "helm.set"]
    assert len(shaped) == 1 and shaped[0].startswith("Shaped a course for Falmouth outer road")

    w, captain, n = off_the_mark(-5.0225)
    leg, tick = captain.legs[0], w.clock.tick
    for line, off in ((275.0, False), (285.0, True)):
        captain._business["laid"] = {"tick": tick - 60, "line_deg": line, "allowing": {}}
        assert captain._off_the_channel(C.Perception.read(w), leg) is off
    captain._business["laid"]["tick"] = tick
    assert not captain._off_the_channel(C.Perception.read(w), leg)

    for lat, past in ((50.1500, False), (50.1360, True)):
        w, captain, _ = off_the_mark(-5.0180, lat)
        captain._plan_from, leg = CARRICK, captain.legs[0]
        assert captain._distance_by_account(leg) > leg.reached_nm
        assert captain._passed(leg) is past


def test_a_captain_comes_in_round_the_channels_mark_as_near_as_the_file_says():
    """Carried fault 287: from the outer road, the pilots all ashore, she stands for the mark
    and shapes her course for Carrick Road when she is within the file's fifth of a mile of
    it, clear of the Black Rock. (At the four cables of a file that says nothing she turns
    sooner, and her line passes the rock within a cable; by the file as it stands, with no
    mark, her line crosses it and she strikes.)"""
    w = world_at(50.1249, -5.035, ship_heading_deg=10.0)
    port = _marked(w, 0.2)
    w.dealings._tick_pilot = lambda *a, **k: None
    w.submit("set plain sail")
    captain = w.captain
    captain.set_intent("run home to Falmouth")
    w.run(301)
    planner = C.Planner(w)
    road = planner._port_track(port, "from_sea")[-1]
    captain.legs, captain.leg_i = [road, *planner._port_track(port, "in")], 1
    captain._reload_leg_book()
    captain._shape_leg()
    mark, rock = captain.legs[1].position, w.chart.find_feature("the Black Rock").position
    turned = None
    while not w.at_anchor and w.clock.tick < 2400:
        w.run(10)
        assert _nm(w.position, rock) > 0.25
        if turned is None and captain.leg_i == 2:
            turned = _nm(w.position, mark)
    assert w.at_anchor and turned is not None and turned <= 0.2
    lines = [e.text for e in w.log if e.text.startswith("Shaped a course for Carrick Road")]
    assert len(lines) == 1 and "the Black Rock within two cables" in lines[0], lines


def _channel(region: str, lat: float, lon: float):
    sc = Scenario(
        start_time=datetime(1805, 6, 12, 10, 0),
        wind_from_deg=270.0,
        wind_speed_kn=12.0,
        gustiness=0.0,
        variability=0.0,
        position={"lat_deg": lat, "lon_deg": lon},
        region=region,
        ports=[],
    )
    return make_world(7, FRIGATE, sc)


def _way(w, start: Position, end: Position) -> tuple[list[str], str]:
    """The marks the headland search lays between two points, and what the land's guard says
    of the way by them."""
    from freesail.world.ships import land_crossing

    marks = C.Planner(w)._round_headland(start, end)
    plan = [("to", p, words) for words, p in marks] + [("to", end, "the goal")]
    return [m[0] for m in marks], land_crossing(w, start, plan)


@pytest.mark.parametrize(
    "region, start, end, marks, refused",
    [
        # off Portland Bill: the guard passed the old plan, and she would have sailed it
        pytest.param(
            "channel-east",
            (50.5, 0.04),
            (50.52, -2.4),
            ["50 28.1 N 2 28.4 W"],
            "",
            id="sailed to and fro off Portland Bill",
        ),
        # off the Penmarks: refused by the leg between two later marks, and the first serves. The
        # place is package 147's (step 2b-ii), found on its chart by the old search itself, which
        # laid 47 45.8 N 4 25.6 W, then three more off the Raz in turn, and "crosses the land on
        # the leg to 48 03.9 N 4 43.2 W". Old, the case below, which its chart no longer has go to
        # and fro
        pytest.param(
            "biscay-north",
            (47.09, -3.09),
            (48.14, -4.91),
            ["47 45.8 N 4 25.6 W"],
            "",
            id="refused though the first mark serves",
        ),
        # the first place of that kind, on the chart before package 147: one mark, 48 01.3 N
        # 4 46.6 W, of two it went to and fro between. The isle of Sein is land now, and the search
        # ends of itself at the second, both wanted
        pytest.param(
            "biscay-north",
            (46.84, -3.34),
            (47.99, -4.84),
            ["48 01.7 N 4 46.7 W", "47 59.4 N 4 47.1 W"],
            "",
            id="by the isle of Sein",
        ),
        # Cornwall between: no mark serves, each is laid once, and the refusal stands
        pytest.param(
            "channel-west",
            (49.26, -4.26),
            (50.45, -5.35),
            ["50 05.8 N 5 03.0 W", "50 06.4 N 5 00.5 W"],
            "crosses the land on the leg to the goal",
            id="Cornwall in the way",
        ),
        # the two marks off Beniguet of the chart session's case, on the trunk's own chart: the
        # way to Morlaix's first mark from the Iroise. The leg to the first crosses the isle's
        # bank, which the search never tries (carried fault 170), so she is refused still. On
        # package 147's chart the first lies a cable off its old place, the second by St Matthew's
        # (old: 48 22.4 N 4 51.6 W and 48 21.2 N 4 52.7 W; the second 4 48.0 W before the harbours'
        # rule), and they do not alternate
        pytest.param(
            "channel-west",
            (48.0, -5.6),
            (48.75, -(3 + 52.8 / 60)),
            ["48 22.3 N 4 51.6 W", "48 25.3 N 4 47.9 W"],
            "crosses the land on the leg to 48 22.3 N 4 51.6 W",
            id="Beniguet, bound for Morlaix",
        ),
    ],
)
def test_fault_168_the_headland_search_does_not_go_to_and_fro(region, start, end, marks, refused):
    """Carried fault 168 (the chart session, 21 December): the search for a way round a
    headland stopped when a mark repeated at once and not when two alternated, so it laid the
    same two three times over and kept all six. Five places on the trunk's own chart. OLD:
    two marks in turn, three times over."""
    w = _channel(region, *start)
    assert _way(w, Position(*start), Position(*end)) == (marks, refused)


def test_fault_168_the_choice_among_the_marks_is_the_fewest_from_the_first_the_line_last():
    """The order of `_fewest_that_serve`, held on open water south of the Lizard, where every
    run of marks serves: one mark before two, and the straight line only where no mark does."""
    w = world_at(49.4, -5.4)
    planner = C.Planner(w)
    start, end = Position(49.4, -5.6), Position(49.4, -4.8)
    out = [("the first", Position(49.35, -5.4)), ("the second", Position(49.35, -5.2))]
    assert planner._fewest_that_serve(start, out, end) == out[:1]
    # a first mark on the land of Cornwall: no run of the marks serves, and the line does
    ashore = [("ashore", Position(50.3, -4.9)), out[1]]
    assert planner._fewest_that_serve(start, ashore, end) == []
    # and with the land across the line too, the whole of them, each once
    assert planner._fewest_that_serve(start, ashore, Position(50.75, -4.9)) == ashore


def test_fault_168_the_frigate_off_the_lizard_bound_among_the_rocks_of_beniguet():
    """The case that found the fault, kept on purpose: the goal truths 7-355, 7-356 and 7-366
    had, 48 20 N 4 50 W, from 49 48 N 5 18 W. On the trunk's chart of 21 December the search
    stopped here by chance, its one mark coming at once again; with the soundings taken to the
    datum it went to and fro between two, one of them behind Beniguet, and she was refused at
    her making. By any chart no mark is laid twice, and she has a way that keeps off the land."""
    w = world_at(49.8, -5.3)
    marks, refused = _way(w, Position(49.8, -5.3), Position(48 + 20 / 60, -(4 + 50 / 60)))
    assert marks and len(set(marks)) == len(marks), marks
    assert refused == "", (marks, refused)


# -- the captain holds the ship on an intent alone ---------------------------------------


# -- fault 135: a ship that has arrived in her destination port ---------------------------

CARRICK_BRIG = Position(50 + 9.5 / 60, -(5 + 2.5 / 60))  # test_ports' stranger, 50 09.5 N 5 02.5 W
FLY_LIES = Position(50 + 9.9 / 60, -(5 + 2.3 / 60))  # test_ship_changed's Fly, 50 09.9 N 5 02.3 W
FLY = (
    'ship: a merchant brig "Fly" of Britain at 50 09.9 N 5 02.3 W, bound for Falmouth, '
    "intent: bound for Falmouth"
)


def _nm(a: Position, b: Position) -> float:
    from freesail import units
    from freesail.world.geo import bearing_and_distance

    return bearing_and_distance(a, b)[1] / units.NAUTICAL_MILE


def _falmouth_plan(at: Position, departing: str = "", figures="hers"):
    """Her plan bound for Falmouth from `at`, with the schooner's figures for her berth
    (`figures="hers"`), none (`None`), or those given."""
    from freesail.world.regimes import figures_of_ship

    w = world_at(at.lat_deg, at.lon_deg)
    port = w.dealings.ports["falmouth"]
    intent = C.read_intent(w, "bound for Falmouth")
    fig = figures_of_ship(w.ship) if figures == "hers" else figures
    planner = C.Planner(w)
    return port, planner.legs_for(intent, at, departing, fig), planner.arrived(port, at, fig)


FALMOUTH_FROM_SEA = ["49 52 N 5 06 W", "50 00 N 4 57 W", "Falmouth outer road", "Carrick Road"]


def _the_trunks_plan(words: list[str]) -> None:
    """The plan as it always was: to sea by the Lizard's point and in by the outer road."""
    assert words[-4:] == FALMOUTH_FROM_SEA
    assert len(words) > 4  # a leg to seaward before the from-sea track


@pytest.mark.parametrize("where", ["the stranger", "the Fly"])
def test_fault_135_a_ship_arrived_in_carrick_road_is_planned_the_anchorage_alone(where):
    """Fault 135 (the chart session, 18 December; the lead's ruling of 18 December, 16:28,
    condition A): a ship bound for Falmouth with no departure, inside the anchorage's own
    ground (the half mile at which the arrival's anchorage leg counts as reached) and in
    water fit for her where she lies, has arrived: her plan is Carrick Road alone, and she
    comes to an anchor where she lies. The trunk's planner sailed her out by the Lizard's
    point and back by the outer road."""
    at = CARRICK_BRIG if where == "the stranger" else FLY_LIES
    port, legs, arrived = _falmouth_plan(at)
    assert _nm(at, port.anchorage.position) <= 0.5
    assert arrived
    assert [(lg.words, lg.kind, lg.reached_nm, lg.port) for lg in legs] == [
        ("Carrick Road", "anchorage", 0.5, "falmouth")
    ]


def test_fault_135_the_anchorage_ground_is_the_anchorage_legs_own_reached_distance():
    """The measure of A is the world's own: the inner track's anchorage leg, reached within
    half a mile (`Planner._port_track`), is the leg an arrived ship is given."""
    w = world_at(CARRICK_BRIG.lat_deg, CARRICK_BRIG.lon_deg)
    port = w.dealings.ports["falmouth"]
    planner = C.Planner(w)
    inner = planner._port_track(port, "in")
    assert inner[-1].kind == "anchorage" and inner[-1].reached_nm == 0.5
    assert planner._anchorage_leg(port) == inner[-1]


@pytest.mark.parametrize("side", ["within", "without"])
def test_fault_135_the_edge_of_the_rule_is_half_a_mile_from_the_anchorage(side):
    """The rule's edge from both sides, on the line from Carrick Road toward the outer
    road: twenty yards inside the half mile she has arrived; twenty yards outside it the
    plan is the trunk's, out by the Lizard's point and in (no direct joining: condition B
    is dropped, the lead's ruling, item 2)."""
    from freesail.world.geo import bearing_and_distance

    w = world_at(CARRICK_BRIG.lat_deg, CARRICK_BRIG.lon_deg)
    port = w.dealings.ports["falmouth"]
    toward, _ = bearing_and_distance(port.anchorage.position, port.outer_road.position)
    nm = 0.5 - 0.01 if side == "within" else 0.5 + 0.01
    at = destination(port.anchorage.position, toward, nm * 1852.0)
    _, legs, arrived = _falmouth_plan(at)
    words = [lg.words for lg in legs]
    if side == "within":
        assert arrived and words == ["Carrick Road"]
    else:
        assert not arrived
        _the_trunks_plan(words)


def test_fault_135_land_between_her_and_the_anchorage_is_not_arrived():
    """The lead's list of 18 December, 22:46 UTC (MAY 1): "arrived" is a straight half mile,
    and a ship within it across a point of land is not arrived; the plan is as it was. At
    Bougie, a third of a mile east of the anchorage's mark (bearing 100), in water fit for a
    brig and in the half mile, the line to the mark crosses the cape: not arrived. Without
    the land's test she was planned the anchorage alone, across the cape."""
    from freesail.world.regimes import BerthFigures

    sc = Scenario(
        start_time=datetime(1805, 6, 12, 10, 0),
        wind_from_deg=270.0,
        wind_speed_kn=14.0,
        gustiness=0.0,
        variability=0.0,
        position={"lat_deg": 36.75513, "lon_deg": 5.10825},
        region="sardinian-sea",
        ports=["bougie"],
    )
    w = make_world(7, SCHOONER, sc)
    port = w.dealings.ports["bougie"]
    at = Position(36.75513, 5.10825)
    brig = BerthFigures(draught_m=3.5, length_m=26.8, cable_m=219.456)
    planner = C.Planner(w)
    mark = planner._anchorage_leg(port).position
    assert _nm(at, mark) <= 0.5
    shore = w.chart.line_shore(at, mark, 0.0)
    assert shore is not None and shore[2]  # the cape lies between
    assert not planner.arrived(port, at, brig)
    legs = planner.legs_for(C.read_intent(w, "bound for Bougie"), at, "", brig)
    assert not planner.found_arrived and len(legs) > 1, [lg.words for lg in legs]


def test_fault_135_without_her_figures_her_water_is_unknown_and_the_plan_is_the_trunks():
    """A caller that gives the planner no figures of hers (a far brain, the passage laid
    by `ships.plan_for`) is given the plan as it always was: nothing is known of the water
    she lies in."""
    _, legs, arrived = _falmouth_plan(CARRICK_BRIG, figures=None)
    assert not arrived
    _the_trunks_plan([lg.words for lg in legs])


def test_fault_135_water_not_fit_for_her_where_she_lies_is_not_arrived():
    """Condition A's second half: where the chart gives her less than a fathom under her
    keel over her swinging circle at low water (`regimes.floats_on_her_circle`, the rule
    her berth is laid by), she has not arrived. A hull drawing twenty fathoms, by her
    planted figures, in Carrick Road's water; the plan is the trunk's."""
    from freesail.world.regimes import BerthFigures

    deep = BerthFigures(draught_m=36.6, length_m=30.0, cable_m=180.0)
    _, legs, arrived = _falmouth_plan(CARRICK_BRIG, figures=deep)
    assert not arrived
    _the_trunks_plan([lg.words for lg in legs])


@pytest.mark.parametrize("raised", [OSError, AttributeError, TypeError, ValueError, KeyError])
def test_fault_135_figures_that_cannot_be_read_are_unknown_to_both_who_ask(monkeypatch, raised):
    """The near captain and the far brain take the same failures as her figures unknown (the
    lead's readings of af57885a: the near captain's list wanted OSError and KeyError)."""
    from types import SimpleNamespace

    from freesail.world import brains, regimes

    def unread(*_a, **_k):
        raise raised("her figures")

    w = world_at(FLY_LIES.lat_deg, FLY_LIES.lon_deg)
    captain = C.Captain(w, "bound for Falmouth")
    assert captain._berth_figures() is not None
    monkeypatch.setattr(regimes, "figures_of_ship", unread)
    monkeypatch.setattr(regimes, "figures_of_file", unread)
    assert captain._berth_figures() is None
    assert brains.berth_figures_of(SimpleNamespace(ship_file=SCHOONER)) is None


def test_fault_135_a_ship_given_her_departure_is_planned_as_before():
    """`departing` is unchanged: a ship given her departure from Falmouth, bound for
    Falmouth, sails the port's track to sea and back in as before."""
    _, legs, arrived = _falmouth_plan(CARRICK_BRIG, departing="falmouth")
    words = [lg.words for lg in legs]
    assert words[0] == "Falmouth outer road" and legs[0].kind == "out"
    assert words[-4:] == FALMOUTH_FROM_SEA


def test_fault_135_a_ship_a_mile_outside_the_outer_road_sails_the_from_sea_track_as_before():
    """A ship a mile outside the outer road, bound for Falmouth, is planned as before: the
    from-sea track whole, the road where the tide is waited for, and the inner track."""
    w = world_at(CARRICK_BRIG.lat_deg, CARRICK_BRIG.lon_deg)
    port = w.dealings.ports["falmouth"]
    from freesail.world.geo import bearing_and_distance

    away, _ = bearing_and_distance(port.anchorage.position, port.outer_road.position)
    at = destination(port.outer_road.position, away, 1852.0)
    _, legs, arrived = _falmouth_plan(at)
    assert not arrived
    assert [lg.words for lg in legs][-4:] == FALMOUTH_FROM_SEA
    assert [lg.kind for lg in legs][-2:] == ["road", "anchorage"]


def _the_fly(wind: float):
    """The Fly put where test_ship_changed puts her, two cables off the Amazon at anchor in
    Carrick Road, bound for Falmouth, in the wind given (the Fly's own is 225, 12 knots)."""
    from tests.test_ports import CARRICK_ROAD, at_anchor_in
    from tests.test_ship_changed import _wo

    w = at_anchor_in(CARRICK_ROAD, wind=wind)
    _wo(w, FLY)
    return w, w.sea_vessels.find("Fly")


@pytest.mark.parametrize("wind", [225.0, 135.0, 0.0])
def test_fault_135_a_brig_where_the_fly_lies_comes_to_an_anchor_where_she_lies(wind):
    """Condition A sailed: the brig where the Fly lies, in the Fly's wind and in two others,
    is planned Carrick Road alone, comes to an anchor within the anchorage's half mile of
    where she lay when her captain planned, is brought up, and takes the ground nowhere."""
    w, fly = _the_fly(wind)
    lay = None
    while w.clock.tick < 2400:
        w.run(10)
        hull = w.hulls.get(str(fly.id))
        if lay is None and hull is not None and any(x.kind == "captain.plan" for x in hull.log):
            lay = fly.position
    hull = w.hulls[str(fly.id)]
    plans = [x.text for x in hull.log if x.kind == "captain.plan"]
    assert plans and plans[0].endswith("plan for bound for Falmouth: Carrick Road."), plans
    # where she lies, in the second her captain plans: no course shaped for the mark, the
    # order to come to an anchor given with the plan (the lead's reader, 18 December: with
    # the arrived branch's `_leg_reached` taken out she shaped for the mark and anchored a
    # tick later, and nothing here told the two apart)
    planned = next(x.tick for x in hull.log if x.kind == "captain.plan")
    ordered = [
        x.tick for x in hull.log if x.kind == "order.accepted" and "coming to an anchor" in x.text
    ]
    assert ordered and ordered[0] == planned, (planned, ordered)
    assert not [x.text for x in hull.log if x.kind == "helm.set" and "Carrick Road" in x.text]
    anchored = [x for x in hull.log if x.kind == "ship.anchored"]
    assert anchored and any(x.kind == "ship.brought_up" for x in hull.log)
    assert not [x.text for x in hull.log if x.kind == "ship.aground"]
    assert _nm(lay, fly.position) <= 0.5


def test_fault_135_the_fly_does_not_strike_the_lugo_coming_to_her_anchor():
    """The failure that stopped the mend's first hash (the push check on 3f1a709e): the Fly
    as test_ship_changed takes her up, the player's boat pulling for her, planned from a
    fifth of a mile off Carrick Road's mark, wore at tick 1084 to fetch it and struck the
    Lugo rock at 1141. She comes to an anchor where she lies and is brought up."""
    from tests.test_ship_changed import fly_given_at_falmouth

    w, fly = fly_given_at_falmouth()
    assert w.submit("go to the boat").kind == "person.aboard"
    assert w.submit("come alongside the Fly").kind == "boat.alongside"
    w.run(2400 - w.clock.tick)
    hull = w.hulls[str(fly.id)]
    assert not [x.text for x in hull.log if x.kind == "ship.aground"]
    assert any(x.kind == "ship.brought_up" for x in hull.log)


@pytest.fixture(scope="module")
def under_way():
    """The intent scenario run until she is under way for sea (the tin bought by the
    lighter, the ebb and the day serving) and the first leg shaped."""
    sf = load_scenario(INTENT)
    world = make_scenario_world(sf)
    begin(world, sf)
    world.run(19600)
    return world


def test_the_captain_buys_the_cargo_sails_on_the_ebb_and_every_doing_is_an_order(under_way):
    w = under_way
    cap = w.captain
    assert cap.active and cap.commands and cap.role == "merchant"
    assert cap.intent.words == "trade tin from Falmouth to Brest"
    log = w.log
    bought = [e for e in log if e.kind == "market.bought"]
    assert bought and bought[0].text.startswith("47 tons of tin hoisted in")
    bargain = [e for e in log if e.kind == "market.bargain"]
    assert bargain[0].actor == C.actor_for("in port")
    under = [e for e in log if e.kind == "ship.under_way"]
    assert under and "starboard tack" in under[0].text
    sailed = [e for e in log if e.kind == "order.accepted" and "getting under way" in e.text]
    assert len(sailed) == 1 and sailed[0].text.startswith(
        "By the captain, in port: getting under way"
    )
    assert "(the tide serves)" in sailed[0].text
    states = [e.data["state"] for e in log if e.kind == "captain.state"]
    assert states[:2] == ["in port", "on passage"]
    plan = [e for e in log if e.kind == "captain.plan"]
    assert (
        plan and "Falmouth outer road" in plan[0].text and "the Passage de l'Iroise" in plan[0].text
    )
    shaped = [e for e in log if e.kind == "helm.set" and C.state_of_actor(str(e.actor))]
    assert shaped and shaped[0].text.startswith("Shaped a course for 50° 00' N, 4° 57' W")
    assert shaped[0].data["place"].upper() == "50 00 N 4 57 W"  # the plain form the dialect reads
    # every doing of his is an order under the rules actor: none is journaled, none is
    # an input a replay would give again; the scenario's one order is
    actors = {e.actor for e in log if e.kind == "order.accepted"}
    assert C.actor_for("in port") in actors and C.actor_for("on passage") in actors
    assert [t for _, actor, t in w.journal if actor == "captain"] == ["let go the best bower"]
    assert all(not str(i.get("actor", "")).startswith("captain's rule") for i in w.inputs)
    # the state's book is loaded and listed as his
    listed = w.standing.book.lines()
    assert any("the book 'on passage'" in ln for ln in listed)
    assert w.standing.books_loaded() == ["on passage"]
    said = w.readings.words("captain")
    assert said.startswith(f"{cap.name}, merchant; the intent: trade tin from Falmouth to Brest")
    assert "nobody at the captain's station" in said and "the deck the captain's own" in said


def test_the_captains_run_replays_to_its_digest_and_a_checkpoint_holds_him(under_way, tmp_path):
    """His judgements are a function of the seed and the journal: a replay of the save
    makes them again, and a checkpoint carries him whole."""
    from freesail.api.session import ship_factory

    w = under_way
    data = w.save()
    copy = replay_mod.replay(data, ship_factory)
    assert copy.log.digest() == w.log.digest()
    assert copy.captain.state == w.captain.state and copy.captain.leg_i == w.captain.leg_i
    assert [lg.words for lg in copy.captain.legs] == [lg.words for lg in w.captain.legs]
    path = replay_mod.write_checkpoint(w, tmp_path / "captain.ckpt")
    _, c = replay_mod.read_checkpoint(path)
    assert c.captain.to_dict() == w.captain.to_dict()
    c.run(600)
    w.run(600)
    assert c.log.digest() == w.log.digest()


# -- perception on the player's terms ---------------------------------------------------


def test_nothing_in_captains_reads_the_worlds_truth_by_any_road():
    """37j's proof extended to the captain (truth 81's kin): two ships of one seed whose
    true places are four miles apart and whose accounts are one perceive alike and plan
    alike; and the module's source names no road to the truth."""
    source = (ROOT / "freesail" / "world" / "captains.py").read_text("utf-8")
    for road in (
        "world.position",
        ".ship.dyn",
        "world.vessels",
        "world.systems",
        "ship_x",
        "ship_y",
        "tide_state",
        "world.tide",
        "world.wind.",
        "chart.depth_at(",
        "elevation_at(",
    ):
        assert road not in source, road
    a, b = world_at(49.0, -6.5), world_at(49.05, -6.42)
    same = Position(49.02, -6.47)
    for w in (a, b):
        w.navigation.reckoning.set_position(same, 0, sigma_nm=1.0)
        w.run(120)
    pa, pb = C.Perception.read(a), C.Perception.read(b)
    # her own head and way are the ship's (two hulls on two latitudes differ at the
    # fourth decimal by the frame's arithmetic, as the readings' own proof allows)
    for p in (pa, pb):
        p.heading_deg = round(p.heading_deg, 1)
        p.speed_kn = round(p.speed_kn, 1)
    assert pa == pb
    intent = C.read_intent(a, "bound for Brest")
    legs_a = C.Planner(a).legs_for(intent, a.navigation.account_now())
    legs_b = C.Planner(b).legs_for(intent, b.navigation.account_now())
    assert [(lg.words, lg.kind) for lg in legs_a] == [(lg.words, lg.kind) for lg in legs_b]
    assert pa.tide_is("ebb") in (True, False)


# -- the books by name --------------------------------------------------------------------


def test_a_book_is_loaded_and_unloaded_by_name_and_the_players_own_rule_is_kept():
    w = world_at(49.8, -5.2)
    rt = w.standing
    given = w.submit('standing order "night routine": at sunset then take in the fore topgallant')
    assert given.kind == "standing.given"
    names = rt.load_book(
        "on passage",
        [
            'standing order "tend the sheets": every glass then trim the sheets',
            'standing order "night routine": at sunset then take in the jib',
            'standing order "bad": at the moon then do nothing',
        ],
        C.actor_for("on passage"),
    )
    assert names == ["tend the sheets"]
    kept = rt.book.get("night routine")
    assert kept.book == "" and "topgallant" in kept.actions[0]
    assert rt.book.get("tend the sheets").book == "on passage"
    assert rt.books_loaded() == ["on passage"]
    loaded = [e for e in w.log if e.kind == "standing.book_loaded"]
    assert loaded and loaded[0].text == "The book 'on passage' loaded: tend the sheets."
    refused = [e for e in w.log if e.kind == "order.rejected" and "The book 'on passage'" in e.text]
    assert len(refused) == 2
    assert any("the book 'on passage'" in ln for ln in rt.book.lines())
    gone = rt.unload_book("on passage", C.actor_for("on passage"))
    assert gone == ["tend the sheets"] and rt.book.get("tend the sheets") is None
    assert rt.book.get("night routine") is kept and rt.books_loaded() == []
    assert [e.text for e in w.log if e.kind == "standing.book_unloaded"] == [
        "The book 'on passage' unloaded: tend the sheets."
    ]
    assert rt.unload_book("on passage", C.actor_for("on passage")) == []


# -- the world order, the floor and the reading ------------------------------------------


def test_a_captain_world_order_gives_the_intent_and_a_book_scenario_keeps_its_captain_idle():
    w = world_at(50.1631, -5.0345)
    assert not w.captain.active and not w.captain.commands
    assert w.readings.words("captain").endswith(
        "; nobody at the captain's station; the deck the player's"
    )
    e = w.world_order("captain: intent bound for Plymouth")
    assert e.kind == "world.order" and "the captain's intent: bound for Plymouth" in e.text
    assert w.captain.active and w.captain.intent.kind == "passage"
    bad = w.world_order("captain: intent fish the Wolf")
    assert bad.kind == "world.order_refused" or "no intent" in bad.text
    # a scenario with a book names its captain and his book, and gives no judgement
    sf = load_scenario(MERCHANT)
    world = make_scenario_world(sf)
    begin(world, sf)
    world.run(1800)
    cap = world.captain
    assert not cap.active and list(cap.books) == ["data/scenarios/merchant-passage.orders"]
    assert cap.book_words() == "the scenario's book (merchant-passage.orders)"
    assert world.scenario.books == ["data/scenarios/merchant-passage.orders"]
    assert not any(str(e.actor).startswith("captain's rule") for e in world.log)
    assert cap.name.startswith("Mr ") and cap.name == world.people.captain.name


# -- the rule of the road ------------------------------------------------------------------


def test_the_rule_of_the_road_as_1805_had_it():
    wind = 270.0  # a westerly
    by_wind_starboard = C._tack_and_point(
        200.0, wind
    )  # heading SSW, the wind on the starboard side
    by_wind_larboard = C._tack_and_point(340.0, wind)
    running = C._tack_and_point(90.0, wind)
    assert by_wind_starboard == {"tack": "starboard", "point": "by the wind", "course_deg": 200.0}
    assert by_wind_larboard["tack"] == "larboard" and by_wind_larboard["point"] == "by the wind"
    assert running["point"] == "running"
    order, words = C._road_rule(by_wind_starboard, by_wind_larboard)
    assert order == "" and "we stand on" in words
    order, words = C._road_rule(by_wind_larboard, by_wind_starboard)
    assert order == "bear away two points" and "we give way under her stern" in words
    order, words = C._road_rule(running, by_wind_starboard)
    assert order == "bear away two points" and "we keep clear of her" in words
    order, words = C._road_rule(by_wind_starboard, running)
    assert order == "" and "she keeps clear" in words
    assert C._course_in_words("a brig, standing to the eastward (E), under plain sail") == 90.0
    assert C._course_in_words("a sail") is None


# -- the far-detail body as an interface -------------------------------------------------


def test_the_far_detail_body_resolves_on_passage_and_hove_to_and_refuses_the_rest():
    w = world_at(49.5, -5.5)
    v = vessel_from_spec(
        w,
        {
            "description": "merchant brig",
            "name": "Nancy",
            "nation": "britain",
            "position": "49 30 N 5 40 W",
            "goal": "bound for the Lizard",
        },
        1,
    )
    assert isinstance(v, Vessel) and v.state == "on passage"
    plan = list(v.plan)
    assert C.resolve_state(v, "hove to for weather") is True
    assert v.state == "hove to for weather" and v.plan[0][0] == "lie_to"
    v.tick(w, 60.0)
    assert v.sail_state == "lying to" and v.speed_kn == 0.0
    assert C.resolve_state(v, "on passage") is True
    assert v.state == "on passage" and v.plan == plan and v.saved_plan is None
    for state in ("chasing", "evading", "keeping station", "investigating a stranger"):
        assert C.resolve_state(v, state) is False and v.state == "on passage"
    with pytest.raises(ValueError):
        C.resolve_state(v, "fishing")
    # the recorded passages' vessels are on passage and their plans untouched
    sf = load_scenario(MERCHANT)
    world = make_scenario_world(sf)
    assert all(x.state == "on passage" and x.saved_plan is None for x in world.vessels.vessels)
    assert "state" not in world.vessels.to_dict()[0]  # nothing new in the pinned form
    _ = destination


def test_a_captain_under_way_with_no_sail_set_makes_plain_sail():
    """Package 43b, from package 44's regatta: the rules-based captain started under way
    with no sail set made none for a day. Entering on passage with none set he makes plain
    sail, as after weighing (the topsails alone over the doctrine's shortening line)."""
    w = world_at(49.8, -5.2)
    assert not any(s.is_set for s in w.ship.sails.values())
    w.world_order("captain: intent bound for Plymouth")
    w.run(360)  # his first judgement at five minutes
    made = [
        e
        for e in w.log
        if e.kind == "order.accepted" and "set plain sail" in e.data.get("order", "")
    ]
    assert made, [e.text for e in w.log if e.kind == "order.accepted"]
    w.run(1200)
    assert any(s.is_set for s in w.ship.sails.values())


# -- package 58b: the captain's sea sense, third pass ------------------------------------


def _on_a_leg(w, state: str = "on passage"):
    """The captain of `w` on a leg to the westward under his intent, his orders recorded
    and not given (the judgement's own unit, as the rules' tests read a rule)."""
    cap = w.captain
    cap.set_intent("bound for Plymouth")
    cap.state = state
    cap.legs = [C.Leg("49 00 N 6 00 W", Position(49.0, -6.0), "to", 2.0)]
    cap.leg_i = 0
    given: list[tuple[str, str]] = []

    def give(text: str, why: str = ""):
        given.append((text, why))
        return type("E", (), {"kind": "order.accepted", "data": {}})()

    cap.give = give
    return cap, given


def test_the_leg_is_laid_again_when_the_tide_turns_and_when_the_stream_sets_her_off_it():
    """Package 58b, item 1 (the Éclair's first cruise: the leg laid on the flood was held
    through the ebb into the narrows of the channel of Bas): the master's tide turned since
    the leg was laid has it laid again, ten minutes after the laying at the soonest; a
    stream he allows now that would carry her more than a cable off the line in the next
    glass, beyond what the course allowed, has it laid again a glass after; a stream as it
    was, or the captain's own set ordered, does not."""
    from types import SimpleNamespace

    w = world_at(49.5, -5.5)
    cap, _given = _on_a_leg(w)
    leg = cap.legs[0]
    allowing = {"by": "book", "knots": 1.0, "toward_deg": 45.0, "made_good": True}
    cap._business["laid"] = {"tick": 0, "line_deg": 270.0, "allowing": allowing}
    p = C.Perception(tick=700, tide_allowed=dict(allowing))
    assert cap._stream_changed(p, [], leg) == ""
    turn = SimpleNamespace(kind="reckoning.tide", tick=650, data={"turn": True, "flood": False})
    assert cap._stream_changed(p, [turn], leg) == "the tide has turned, the ebb making"
    assert cap._stream_changed(p, [], leg) == ""  # answered once
    p = C.Perception(tick=300, tide_allowed=dict(allowing))
    assert cap._stream_changed(p, [turn], leg) == ""  # within ten minutes of the laying
    p = C.Perception(tick=700, tide_allowed=dict(allowing))
    assert cap._stream_changed(p, [], leg) == "the tide has turned, the ebb making"  # kept
    ebb = {"by": "book", "knots": 1.0, "toward_deg": 225.0}
    assert cap._stream_changed(C.Perception(tick=1000, tide_allowed=ebb), [], leg) == ""
    said = cap._stream_changed(C.Perception(tick=1900, tide_allowed=ebb), [], leg)
    assert said == "the stream changed since the leg was laid: a knot to the south-westward now"
    along = {"by": "book", "knots": 1.0, "toward_deg": 270.0}  # along the line: no matter
    cap._business["laid"]["allowing"] = {"by": "book", "knots": 1.0, "toward_deg": 90.0}
    assert cap._stream_changed(C.Perception(tick=1900, tide_allowed=along), [], leg) == ""
    own = {"by": "captain", "knots": 2.0, "toward_deg": 0.0}
    assert cap._stream_changed(C.Perception(tick=1900, tide_allowed=own), [], leg) == ""
    cap.state = "beating"
    assert cap._stream_changed(C.Perception(tick=1900, tide_allowed=ebb), [], leg) == ""


def test_the_lead_goes_every_glass_in_soundings_and_every_hour_inshore_brought_to_once_a_watch():
    """Package 58b, item 2 (the Éclair's first cruise: twenty miles in sixteen fathoms with
    no cast put her on the Héaux de Bréhat): on a leg in under twenty fathoms by the chart
    the hand lead every glass; inshore within the hundred-fathom line the deep-sea lead every
    hour, cast as she goes under four knots, brought to for it over them once a watch,
    filled away when it is had; offshore, beating, or with the land under her lee, no
    bringing to."""
    w = world_at(49.5, -5.5)
    cap, given = _on_a_leg(w)
    p = C.Perception(tick=1000, chart_fathoms=16.0, speed_kn=6.0, wind_kn=14.0)
    assert not cap._casts(p, set())
    assert given == []  # the first cast a glass into the leg, not at its laying
    p.tick = 2800
    assert not cap._casts(p, set())
    assert given == [("heave the lead", "in soundings on the leg")]
    p.tick = 3700
    cap._casts(p, set())
    p.tick = 4600
    cap._casts(p, set())
    assert len(given) == 2  # a glass after
    given.clear()
    cap._business.clear()
    cap._business["cast_tick"] = 0  # the last cast long since
    off = C.Perception(tick=10000, chart_fathoms=45.0, speed_kn=6.0, wind_kn=14.0)
    off.coast_by_account_nm = 40.0
    assert not cap._casts(off, set()) and not given  # offshore: no cast brought to for
    near = C.Perception(tick=10000, chart_fathoms=45.0, speed_kn=3.5, wind_kn=14.0)
    near.coast_by_account_nm = 9.0
    cap._casts(near, set())
    assert given == [("heave the deep-sea lead", "inside the hundred-fathom line")]
    given.clear()
    near.tick, near.speed_kn = 14000, 6.0
    assert cap._casts(near, set())
    assert given == [("heave to", "to bring her to for a cast of the deep-sea lead")]
    near.tick, near.manoeuvre, near.speed_kn = 14200, "hove to", 2.0
    assert cap._casts(near, set())
    assert given[-1] == ("heave the deep-sea lead", "brought to for a cast")
    near.tick = 14400
    assert not cap._casts(near, {"sounding"})
    assert given[-1] == ("fill away", "the cast had")
    given.clear()
    near.manoeuvre, near.tick, near.speed_kn = "none", 18000, 6.0  # within the watch
    assert not cap._casts(near, set()) and not given
    lee = C.Perception(tick=40000, chart_fathoms=45.0, speed_kn=6.0, wind_kn=14.0)
    lee.coast_by_account_nm, lee.lee_land_nm = 9.0, 7.0
    assert not cap._casts(lee, set()) and not given


def test_a_lug_left_against_its_mast_is_dipped_as_the_captains_next_order():
    """Package 58b, item 3 (the owner's ruling of 2026-10-23): the rules captain's own course
    carried the wind across the Éclair's stern; nothing was ordered by the helm, the deck
    said the lugs were against their masts, and his next orders dip them."""
    sc = Scenario(
        start_time=datetime(1805, 6, 12, 10, 0),
        wind_from_deg=260.0,
        wind_speed_kn=14.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=90.0,
        ship_speed_kn=5.0,
        position={"lat_deg": 49.6, "lon_deg": -4.4},
        region="channel-west",
    )
    w = make_world(7, "data/ships/lugger.yaml", sc)
    w.submit("set plain sail")
    w.run(240)
    assert w.ship.sails["fore.lug"].lug_side == "larboard"
    w.captain.set_intent("passage to 49 50 N 3 50 W")
    w.run(15 * 60)
    crossed = [e for e in w.log if e.kind == "sail.across_the_stern"]
    dips = [e for e in w.log if e.kind == "order.accepted" and e.text.startswith("By the captain")]
    dips = [e for e in dips if "dipping" in e.text]
    assert len(crossed) == 1 and len(dips) == 2, [e.text for e in w.log]
    assert dips[0].tick > crossed[0].tick
    assert [e.text for e in dips] == [
        "By the captain, on passage: dipping the foresail (the wind across the stern).",
        "By the captain, on passage: dipping the mainsail (the wind across the stern).",
    ]
    assert all(w.ship.sails[i].lug_side == "starboard" for i in ("fore.lug", "main.lug"))


def test_a_jib_kept_at_its_limit_is_taken_in_at_its_first_strain_whatever_the_wind():
    """Package 125, D (the lead's list of 2026-11-27, item 2): a jib `shorten sail` left on her for
    her helm (`storm.KEPT`) is taken in at its strain's first line, in any wind and at either of
    its words, where another head sail is taken in only straining at its bolt-ropes over the
    shorten-sail line (below)."""
    from types import SimpleNamespace

    from freesail.orders import storm

    w = world_at(49.5, -5.5, ship=FRIGATE)
    cap, given = _on_a_leg(w, "beating")
    w.submit("set the jib")
    w.run(120)
    dire = SimpleNamespace(
        kind="strain.warning",
        subject="jib",
        text="Jib stretched drum-tight; it will not stand much more: take in the jib.",
        data={},
    )
    cap._head_sails_straining(C.Perception(tick=1000, wind_kn=22.0), [dire])
    assert given == []  # not kept: under the line, and not at the bolt-ropes
    w.ship.extra[storm.KEPT] = {"jib": True}
    cap._head_sails_straining(C.Perception(tick=1060, wind_kn=22.0), [dire])
    assert given == [("take in the jib", "straining at the bolt-ropes")]
    cap._head_sails_straining(C.Perception(tick=1120, wind_kn=22.0), [dire])
    assert len(given) == 1  # not again within ten minutes


# The hour in rising wind of the lead's list of 2026-11-27, item 2: the cells (ship, wind,
# seed) where `shorten sail` keeps the jib in open water west of the Scillies, the wind from the
# north and its default gusts, she settled under plain sail braced sharp up on the starboard tack
KEPT_JIB_HOURS = [
    ("brig", 30.0, 11),
    ("brig", 35.0, 7),
    ("hermaphrodite-brig", 30.0, 11),
    ("razee-44", 28.0, 11),
]


@pytest.mark.parametrize(("ship", "knots", "seed"), KEPT_JIB_HOURS)
def test_a_jib_kept_at_its_limit_is_taken_in_by_the_captain_before_it_goes(ship, knots, seed):
    """Package 125, D (the lead's list of 2026-11-27, item 2): the jib `shorten sail` leaves on
    her, carried at its limit, is taken in by the game's own captain on passage in the hour after,
    the wind rising twelve knots: by his own next `shorten sail`, or at its strain's line ("Jib
    straining at the bolt-ropes: take in the jib."). It never blows out (at 1.8 of its rating; it
    was at 0.85 to 1.35 at the most, measured). Old: the jib taken in by the first
    `shorten sail`."""
    from freesail import units
    from freesail.physics import strain

    sc = Scenario(
        start_time=datetime(1805, 6, 12, 10, 0),
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        ship_heading_deg=292.5,
        ship_speed_kn=4.0,
        position={"lat_deg": 48.5, "lon_deg": -7.5},
        region="channel-west",
        ports=["falmouth", "plymouth", "brest"],
    )
    w = make_world(seed, f"data/ships/{ship}.yaml", sc)
    w.submit("set plain sail")
    w.submit("brace sharp up on the starboard tack")
    for limit in (4000, 600):
        for _ in range(limit):
            if not getattr(w.ship.extra.get("evolutions"), "instances", None):
                break
            w.tick()
        if limit == 4000:
            w.submit("trim sails")
    w.run(60)
    reply = w.submit("shorten sail")
    assert "The jib is left on her" in reply.text, reply.text
    w.captain.set_intent("passage to 49 30 N 7 30 W")
    jib = w.ship.sails["jib"]
    n, most, in_at = len(w.log), 0.0, None
    for i in range(3600):
        if i % 60 == 0:
            w.wind.follow(w.wind.direction_from, units.knots_to_ms(knots + 12.0 * i / 3600.0))
        w.tick()
        if jib.is_set:
            most = max(most, jib.load_kn / jib.effective_cloth_rating_kn)
        elif in_at is None:
            in_at = i
    assert in_at is not None and not jib.is_set
    assert most < strain.BLOW_OUT_RATIO, most
    lines = [e for e in w.log[n:] if e.subject == "jib"]
    assert not [e.text for e in lines if e.kind == "sail.blown_out"]
    by_him = [e.text for e in w.log[n:] if e.text.startswith("By the captain")]
    assert any("shortening sail" in t or "taking in the jib" in t for t in by_him), by_him


def test_a_jib_kept_at_its_limit_on_a_players_ship_is_taken_in_by_the_hands_at_its_dire_line():
    """Package 125, D (the lead's ruling on the reader's finding of 2026-11-28): on a ship whose
    captain gives no judgements (a player's ship), a jib `shorten sail` left on her is seen
    through by the order's hands. Its strain's lesser lines after it is kept are the player's
    warning, and nothing is done; at its first dire line it is taken in and the log says so:
    "Taking in the jib before it goes: she will gripe without it." Under a captain who
    commands, the hands leave it to him. The lines are the strain state's own
    (`physics.strain`), stamped here as the strain would stamp them. Old (1b6a90a1): taken in
    at its second line, which cost the corvette three tacks in a long shortening."""
    from freesail.orders import storm
    from freesail.physics.strain import strain_state

    said = "Taking in the jib before it goes: she will gripe without it."

    def kept_world():
        w = world_at(49.5, -5.5, ship=FRIGATE)
        w.submit("set the jib")
        w.run(120)
        jib = w.ship.sails["jib"]
        assert jib.is_set and not w.captain.commands
        storm.keep_jibs(w.ship, [jib])
        return w, jib, strain_state(w.ship)

    def line(st, dire=False):
        st.last_warning_s["jib"] = st.elapsed_s
        if dire:
            st.__dict__.setdefault("last_dire_s", {})["jib"] = st.elapsed_s

    w, jib, st = kept_world()
    for _ in range(3):
        line(st)
        w.run(5)
    assert jib.is_set and not [e for e in w.log if e.kind == "sail.kept_jib"]  # the warning
    line(st, dire=True)
    w.tick()
    taken = [e.text for e in w.log if e.kind == "sail.kept_jib"]
    assert taken == [said], taken
    w.run(120)
    assert not jib.is_set and storm.KEPT not in w.ship.extra and storm.SEEN not in w.ship.extra

    w, jib, st = kept_world()
    line(st, dire=True)
    w.tick()
    assert [e.text for e in w.log if e.kind == "sail.kept_jib"] == [said]  # its first line dire

    w, jib, st = kept_world()
    cap, _given = _on_a_leg(w, "beating")
    assert cap.commands
    line(st)
    w.tick()
    line(st, dire=True)
    w.tick()
    assert jib.is_set and not [e for e in w.log if e.kind == "sail.kept_jib"]  # his to take in


def _kept_jib_world():
    """The frigate as a player's ship with her jib set and kept by `shorten sail`'s rule D, and
    her strain state, for the hands' pins below."""
    from freesail.orders import storm
    from freesail.physics.strain import strain_state

    w = world_at(49.5, -5.5, ship=FRIGATE)
    w.submit("set the jib")
    w.run(120)
    jib = w.ship.sails["jib"]
    assert jib.is_set and not w.captain.commands
    storm.keep_jibs(w.ship, [jib])
    return w, jib, strain_state(w.ship)


def _dire_line(st, sid="jib"):
    """A dire strain line on the sail, stamped as `physics.strain` stamps one."""
    st.last_warning_s[sid] = st.elapsed_s
    st.__dict__.setdefault("last_dire_s", {})[sid] = st.elapsed_s


def _jib_lines(w, n0=0):
    return [e.text for e in w.log[n0:] if e.kind == "sail.kept_jib"]


def _jib_work(w):
    return [i for i in w.ship.extra["evolutions"].instances if i.subject_id == "jib"]


def test_a_kept_jibs_take_in_that_waits_for_hands_is_said_to_wait_and_is_seen_through():
    """Package 125, D (the lead's list of 2026-11-28, 09:35, (1), the reader's case: the frigate
    in 25 knots at seed 11, her jib's dire line come while a wear was in hand). The hands' take
    in that must wait for hands is not yet a taking in, and the line says so, as the storm
    canvas's does (the lead's ruling (13)(v)): "The jib is to be taken in before it goes: she
    will gripe without it.", the runner's own line saying why it waits. The jib is watched till
    it is in: a second dire line while it waits is said once, and no second take in is
    given. Old (4d264cef): "Taking in the jib" in the same second as "Not hands enough on deck
    to take in the jib", and the next dire line unsaid."""
    from freesail.orders import storm

    waits = "The jib is to be taken in before it goes: she will gripe without it."
    w, jib, st = _kept_jib_world()
    w.submit("wear ship")
    w.run(3)
    n0 = len(w.log)
    _dire_line(st)
    w.tick()
    assert _jib_lines(w, n0) == [waits]
    assert any(
        e.kind == "evolution.waiting" and "Not hands enough on deck to take in the jib" in e.text
        for e in w.log[n0:]
    )
    work = _jib_work(w)
    assert len(work) == 1 and work[0].waiting_for == "hands"
    w.run(10)
    assert _jib_lines(w, n0) == [waits]  # one line a dire line, never one a tick
    _dire_line(st)
    w.tick()
    assert _jib_lines(w, n0) == [waits, waits] and _jib_work(w) == work  # no second take in
    w.run(900)
    assert not jib.is_set and storm.KEPT not in w.ship.extra and storm.SEEN not in w.ship.extra
    assert any(e.kind == "sail.taken_in" and "jib" in e.text for e in w.log[n0:])


def test_a_kept_jibs_take_in_belayed_is_taken_up_again_at_its_next_dire_line():
    """Package 125, D (the lead's list of 2026-11-28, 09:35, (1)): a take in by the hands that
    is belayed leaves the jib set and still watched, and at its next dire line the hands take
    it in again; held by a wear's belay it is "to be taken in", the runner's held work taking
    it up after the wear. Old (4d264cef): the watch dropped as the order was given, and a jib
    whose take in was belayed was never taken in again."""
    from freesail.orders import storm

    said = "Taking in the jib before it goes: she will gripe without it."
    w, jib, st = _kept_jib_world()
    _dire_line(st)
    w.tick()
    assert _jib_lines(w) == [said] and len(_jib_work(w)) == 1
    w.submit("belay that")
    w.run(10)
    assert jib.is_set and not _jib_work(w) and storm.SEEN in w.ship.extra
    assert _jib_lines(w) == [said]
    _dire_line(st)
    w.tick()
    assert _jib_lines(w) == [said, said] and len(_jib_work(w)) == 1
    w.run(120)
    assert not jib.is_set and storm.KEPT not in w.ship.extra

    w, jib, st = _kept_jib_world()
    _dire_line(st)
    w.tick()
    w.submit("wear ship")
    w.run(10)
    work = _jib_work(w)
    assert jib.is_set and len(work) == 1 and work[0].paused  # held by the wear's belay
    _dire_line(st)
    w.tick()
    assert _jib_lines(w) == [
        said,
        "The jib is to be taken in before it goes: she will gripe without it.",
    ]
    assert _jib_work(w) == work
    w.run(900)
    assert not jib.is_set and storm.KEPT not in w.ship.extra


# the hours above where the kept jib comes to its dire line on a player's ship, measured: the
# others' stands all hour under it (1.19 and 1.2 of its rating at the most), its line said
KEPT_JIB_DIRE = {("brig", 35.0, 7), ("razee-44", 28.0, 11)}


@pytest.mark.parametrize(("ship", "knots", "seed"), KEPT_JIB_HOURS)
def test_a_jib_kept_at_its_limit_on_a_players_ship_is_taken_in_before_it_goes(ship, knots, seed):
    """Package 125, D (the lead's ruling on the reader's finding of 2026-11-28): the hour in
    rising wind of the test above, the ship a player's (no intent): the jib `shorten sail` left
    on her is taken in by the hands at its strain's first dire line ("Taking in the jib before
    it goes: she will gripe without it.") where it comes to it, and stands under it, its line
    said, where it does not; it never blows out. Old (b5ddfa6a): it stood all hour
    at 1.19 to 1.73 of its rating, its line said every ten minutes, and the brig's in 35 knots
    at seed 7 blew out at 1596 s."""
    from freesail import units
    from freesail.physics import strain

    sc = Scenario(
        start_time=datetime(1805, 6, 12, 10, 0),
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        ship_heading_deg=292.5,
        ship_speed_kn=4.0,
        position={"lat_deg": 48.5, "lon_deg": -7.5},
        region="channel-west",
        ports=["falmouth", "plymouth", "brest"],
    )
    w = make_world(seed, f"data/ships/{ship}.yaml", sc)
    w.submit("set plain sail")
    w.submit("brace sharp up on the starboard tack")
    for limit in (4000, 600):
        for _ in range(limit):
            if not getattr(w.ship.extra.get("evolutions"), "instances", None):
                break
            w.tick()
        if limit == 4000:
            w.submit("trim sails")
    w.run(60)
    reply = w.submit("shorten sail")
    assert "The jib is left on her" in reply.text, reply.text
    assert not w.captain.commands
    jib = w.ship.sails["jib"]
    n, most, in_at = len(w.log), 0.0, None
    for i in range(3600):
        if i % 60 == 0:
            w.wind.follow(w.wind.direction_from, units.knots_to_ms(knots + 12.0 * i / 3600.0))
        w.tick()
        if jib.is_set:
            most = max(most, jib.load_kn / jib.effective_cloth_rating_kn)
        elif in_at is None:
            in_at = i
    assert most < strain.BLOW_OUT_RATIO, most
    lines = [e for e in w.log[n:] if e.subject == "jib"]
    assert not [e.text for e in lines if e.kind == "sail.blown_out"]
    hands = [e.text for e in lines if e.kind == "sail.kept_jib"]
    if (ship, knots, seed) in KEPT_JIB_DIRE:
        assert in_at is not None and not jib.is_set
        assert hands == ["Taking in the jib before it goes: she will gripe without it."], hands
    else:
        assert in_at is None and most <= strain.CARRY_AWAY_RATIO and hands == [], (most, hands)
        assert [e for e in lines if e.text == "Jib straining at the bolt-ropes: take in the jib."]


def test_the_gale_books_mending_the_head_sails_in_and_the_luggers_storm_lug():
    """Package 58b, item 5 (57's gale trial): a head sail straining at its bolt-ropes in a
    wind over the shorten-sail line is taken in (the fore topmast staysail split in the
    trial with the jib in); a lugger heaves to for weather under her taille-vent, having no
    topsail to lie a-try under."""
    from types import SimpleNamespace

    w = world_at(49.5, -5.5, ship=FRIGATE)
    cap, given = _on_a_leg(w, "beating")
    w.submit("set the jib")
    w.run(120)
    strain = SimpleNamespace(
        kind="strain.warning", subject="jib", text="Jib straining at the bolt-ropes.", data={}
    )
    p = C.Perception(tick=1000, wind_kn=33.0)
    cap._head_sails_straining(p, [strain])
    assert given == [("take in the jib", "straining at the bolt-ropes")]
    cap._head_sails_straining(C.Perception(tick=1100, wind_kn=33.0), [strain])
    assert len(given) == 1  # not again within ten minutes
    cap._head_sails_straining(C.Perception(tick=2000, wind_kn=20.0), [strain])
    assert len(given) == 1  # under the line, left standing
    lugger = world_at(49.5, -5.5, ship="data/ships/lugger.yaml")
    lcap, lgiven = _on_a_leg(lugger)
    assert lcap._lugger_storm_lug() and not cap._lugger_storm_lug()
    lcap._on_enter("hove to for weather", "on passage")
    assert [t for t, _ in lgiven] == [
        "shorten sail",
        "shift the mainsail for the storm lug",
        "shift the jib for the storm jib",
    ]
    assert lcap._business.get("lie_to_storm_lug")  # hove to when the storm jib is set
