"""How far a rock reaches (carried fault 330; the owner's words of 24 December 2026: "the rock
should only represent it's own size if known, and tending towards a more conservative size if
unsure"): where a danger strikes a keel, which is one figure of its own, and the berth it is
given, which is another; and that nothing the game says puts a keel on the ground."""

from __future__ import annotations

import itertools
import math
from dataclasses import replace
from datetime import datetime
from pathlib import Path

import pytest
import yaml

from freesail import units
from freesail.api.readings import ahead_words
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.world import chart as C
from freesail.world.captains import _mark
from freesail.world.geo import Position, bearing_and_distance, destination, passing_words
from tests.test_ports import _track_world

CUTTER = "data/ships/cutter.yaml"
CABLE = units.CABLE
HALF = 0.5 * CABLE
MORNING = datetime(1805, 6, 19, 10, 0)
FEATURES = sorted(Path("data/charts/features").glob("*.yaml"))
ROCK = {"id": "r", "kind": "rock", "name": "the Rock", "lat_deg": 50.0, "lon_deg": -5.0}


def _rock(**more) -> C.Feature:
    return C.Feature.from_dict(ROCK | more)


def _dangers() -> list[C.Feature]:
    """Every danger the keel can strike, of every region's file."""
    read = [yaml.safe_load(p.read_text(encoding="utf-8")) or {} for p in FEATURES]
    every = [C.Feature.from_dict(d) for doc in read for d in doc.get("features") or []]
    return [f for f in every if f.is_ground]


def _lay(monkeypatch, chart, rock: C.Feature, at: Position, **more) -> C.Feature:
    """A danger of the chart's laid at another place, with another size, for this test."""
    there = replace(rock, lat_deg=at.lat_deg, lon_deg=at.lon_deg, **more)
    monkeypatch.setitem(chart.features, rock.id, there)
    key = chart._cell_key(at.lat_deg, at.lon_deg)
    ids = chart.index.get(key, ())
    if rock.id not in ids:
        monkeypatch.setitem(chart.index, key, [*ids, rock.id])
    return there


# -- the two figures --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "said, strikes",
    [
        ({}, CABLE),  # no size: a cable, as ever
        ({"extent_m": 50, "extent_by": "source"}, 50),  # its own size, where a source has it
        ({"extent_m": 50, "extent_by": "source", "dries_m": -2}, 50),  # sunken or no
        ({"extent_m": 400, "extent_by": "source"}, 400),
        ({"extent_m": 60, "extent_by": "judged", "height_m": 3}, 75),  # a quarter more
        ({"extent_m": 60, "height_m": 3}, 75),  # a file that does not say is judged
        ({"extent_m": 60, "dries_m": 0}, 75),  # awash at low water of springs: it shows
        ({"extent_m": 60, "kind": "drying", "dries_m": 1.5}, 75),
        ({"extent_m": 60, "kind": "island", "grid_lacks": True}, 75),
        ({"extent_m": 60, "dries_m": -0.5}, 60 + HALF),  # never shows: half a cable more
        ({"extent_m": 60}, 60 + HALF),  # nor is one taken to whose file does not say
        ({"extent_m": 170, "height_m": 3}, CABLE),  # and no more than a cable,
        ({"extent_m": 100, "dries_m": -2}, CABLE),
        ({"extent_m": 300, "dries_m": -2}, 300),  # but where its own size is
        ({"extent_m": 60, "kind": "bank"}, CABLE),  # a shoal or a bank: a cable at the least
        ({"extent_m": 600, "kind": "shoal"}, 600),
    ],
)
def test_a_danger_strikes_within_its_size_and_a_margin_where_the_size_is_judged(said, strikes):
    f = _rock(**said)
    assert f.strikes_within == pytest.approx(strikes)
    assert f.berth == max(float(said.get("extent_m", 0)), CABLE) and f.strikes_within <= f.berth


@pytest.mark.parametrize("said", [{"extent_by": "guess", "extent_m": 50}, {"extent_by": "source"}])
def test_a_file_that_says_a_size_is_by_nobody_known_or_gives_none_is_refused(said):
    with pytest.raises(C.ChartError, match="the feature 'r' has extent_by"):
        _rock(**said)


# -- the keel ---------------------------------------------------------------------------------


def test_truth_7_1111_the_cutter_who_gives_the_blackstone_half_a_cable_goes_by(monkeypatch):
    """The owner's cutter was lost giving the Blackstone the berth its directions give, half
    a cable (White 1835), on a rock some fifty metres through. She is sailed past it here: the
    track she makes first, and then the rock laid at half a cable from it."""

    def sail(w):
        w.submit("set plain sail")
        track = []
        for _ in range(16):
            w.run(30)
            track.append(w.position)
        return track

    def cutter():
        sea = {"wind_from_deg": 200, "wind_speed_kn": 18, "gustiness": 0.15, "variability": 0.1}
        at = {"lat_deg": 50.20, "lon_deg": -3.45}
        sc = Scenario(start_time=MORNING, ship_heading_deg=20, position=at, **sea)
        sc.region = "channel-mid"
        return make_world(7, CUTTER, sc)

    track = sail(cutter())
    course, run = bearing_and_distance(track[-6], track[-4])
    assert run > 60 * units.knots_to_ms(4)  # she has way on her
    w = cutter()
    stone = w.chart.find_feature("the Blackstone")
    place = destination(track[-5], course - 90.0, HALF)
    laid = _lay(monkeypatch, w.chart, stone, place, extent_m=50.0, extent_by="source")
    assert sail(w) == track
    assert min(bearing_and_distance(p, place)[1] for p in track) < HALF + 2.0 < CABLE
    assert not w.log.of_kind("ship.aground") and laid.strikes_within == 50.0


def _cutter_at(place: Position, heading: float = 0.0):
    sc = Scenario(
        start_time=MORNING,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=heading,
        position=place.to_dict(),
        region="channel-west",
    )
    w = make_world(7, CUTTER, sc)
    w.tide_state = None  # the water at the chart's datum
    return w


def _run_north(w, knots: float, seconds: int) -> None:
    """She is carried north, and her keel is tried at each second as the World tries it."""
    start = w.position
    for s in range(1, seconds + 1):
        w.clock.advance()
        w._position = destination(start, 0.0, s * units.knots_to_ms(knots))
        w._geo_last = (w.ship_x, w.ship_y)
        w.ground.tick()
        if w.ground.aground:
            return


def test_a_small_rock_is_not_sailed_over_between_two_looks_at_the_chart(monkeypatch):
    """The dangers about her are listed once a minute. A rock of fifteen metres lies just
    past what the list held, her length and a cable off; at eight knots she is over it and
    beyond before the next, and it was never tried."""
    at = Position(50.05, -5.0)
    w = _cutter_at(at)
    length = w.ship.hull.spec.length_waterline_m
    off = CABLE + length + 1.0
    rock = w.chart.find_feature("the Black Rock")
    place = destination(at, 0.0, off)
    _lay(monkeypatch, w.chart, rock, place, extent_m=15.0, extent_by="source")
    assert off + 15.0 + 0.5 * length < 60 * units.knots_to_ms(8)  # over it within the minute
    w.ground.tick()  # the look
    _run_north(w, 8.0, 60)
    assert w.ground.aground and w.ground.grounded.bottom == "the Black Rock (rock)"


def test_a_rock_between_her_bow_and_her_middle_is_struck_by_the_line_of_her_keel(monkeypatch):
    """A ship of the line's bow, middle and stern lie some twenty-five metres apart: a rock of
    five lies clear of all three with her keel upon it."""
    w = _cutter_at(Position(50.05, -5.0))
    here, chart = w.position, w.chart
    rock = chart.find_feature("the Black Rock")
    along = destination(here, 40.0, 13.0)
    for off, where in ((3.0, "amidships"), (6.0, None)):
        small = replace(
            rock,
            extent_m=5.0,
            extent_by="source",
            lat_deg=destination(along, 130.0, off).lat_deg,
            lon_deg=destination(along, 130.0, off).lon_deg,
        )
        touched = chart.danger_under(here, math.radians(40.0), 52.0, 6.0, 0.0, dangers=[small])
        assert (touched.where if touched else None) == where
    for d, where in ((26.0, "forward"), (-26.0, "aft"), (0.0, "amidships"), (32.0, None)):
        at = destination(here, 40.0, d)
        small = replace(small, lat_deg=at.lat_deg, lon_deg=at.lon_deg)
        touched = chart.danger_under(here, math.radians(40.0), 52.0, 6.0, 0.0, dangers=[small])
        assert (touched.where if touched else None) == where


# -- the words --------------------------------------------------------------------------------


def test_a_distance_passed_is_said_to_the_quarter_of_a_cable_and_never_short():
    assert passing_words(40.0) == "a quarter of a cable"
    assert passing_words(50.0) == passing_words(HALF) == "half a cable"
    assert passing_words(HALF + 1.0) == passing_words(CABLE) == "a cable"
    assert passing_words(3.0 * CABLE) == "three cables"


@pytest.mark.parametrize("off, strikes", [(HALF, False), (0.25 * CABLE, True), (49.0, True)])
def test_nobody_says_she_will_strike_a_rock_that_she_clears(monkeypatch, off, strikes):
    """The Black Rock at fifty metres, passed at half a cable, at a quarter, and at its own
    edge: the lookout, the master and what lies ahead each call it as they did, by its berth of
    a cable, and say that she will be on it where her keel will be and nowhere else."""
    rock = _cutter_at(Position(50.05, -5.0)).chart.find_feature("the Black Rock")
    line = destination(rock.position, 90.0, off)
    start = destination(line, 180.0, 1500.0)
    w = _cutter_at(start)
    monkeypatch.setitem(w.chart.features, rock.id, replace(rock, extent_m=50.0, extent_by="source"))
    words, data = w.navigation.shape_for(destination(line, 0.0, 900.0), "the inner road")[1:]
    said = "the line crosses the Black Rock"
    passes = "the line passes the Black Rock within a quarter of a cable"
    assert (said in words) is strikes and (passes in words) is not strikes
    danger = next(d for d in data["dangers"] if d["id"] == rock.id)
    assert danger["crosses"]  # within its berth, which the planners read
    ahead = ahead_words(w, start, 0.0, units.knots_to_ms(4.0))["words"]
    assert ("the Black Rock on her track" in ahead) is strikes
    near = "the Black Rock within half a cable of her track to larboard"
    assert (near in ahead) is not strikes
    called = []
    for minute in range(1, 9):
        for _ in range(60):
            w.clock.advance()
        w._position = destination(start, 0.0, minute * units.knots_to_ms(4.0) * 60.0)
        w._geo_last = (w.ship_x, w.ship_y)
        called += [e for e in w.lookout.look(w) if e[1] == "lookout.land_ahead"]
    assert [e[3]["urgent"] for e in called] == [False, True]
    for (_severity, _kind, text, data), will in zip(
        called, ("she is standing into danger.", "She will be on it in four minutes."), strict=True
    ):
        assert text.startswith("The Black Rock ") and data["clear"] is not strikes
        assert text.endswith(will) is strikes
        assert text.lower().endswith("she will pass close by it.") is not strikes
    _run_north(w, 4.0, 400)
    assert w.ground.aground is strikes


# -- nothing the game says puts a keel on the ground ------------------------------------------

# The berths that the game's own directions give a danger in so many words: the danger, the
# words as they stand in its file, and the berth in metres.
SAID = [
    ("the Blackstone", "give it half a cable", HALF),
    ("the Pedrido", "keep two or three cables off them", 2 * CABLE),
    ("Les Etats", "not to be approached within three cables", 3 * CABLE),
    ("the Elbow of the Owers", "given a berth of two miles", 2 * units.NAUTICAL_MILE),
]
# Those whose own directions run a ship on them until the chart gives them their size (the
# chart's pass under fault 330). Each fails here by its name when it is mended: take it out.
WAIT_FOR_THE_CHART = {"the Blackstone"}


def test_truth_7_1112_a_ship_that_keeps_the_berth_the_games_words_give_does_not_strike():
    """Every danger on file: a warning is given by its berth, and a direction by the berth it
    says; the keel strikes within neither."""
    dangers = _dangers()
    assert len(dangers) >= 272
    short = [f.name for f in dangers if f.strikes_within > f.berth]
    assert not short, short
    by_name = {f.name: f for f in dangers}
    struck = set()
    for name, words, berth in SAID:
        f = by_name[name]
        assert words in f.says, (name, f.says)
        if f.strikes_within >= berth:
            struck.add(name)
    assert struck == WAIT_FOR_THE_CHART


# The ports' own ways, as their files have them (`tracks`), that run through a danger's reach:
# the port, and the danger. Six are the chart's to mend, and Falmouth's is ruled (its mark, and
# how near it is passed). Each fails here by its name when it is mended: take it out.
WAYS_OVER_A_DANGER = {
    ("djidjelli", "the reef of Djidjelli"),
    ("falmouth", "the Black Rock"),
    ("le-havre", "L'Éclat"),
    ("oporto", "the Filgueira"),
    ("plymouth", "the Knap"),
    ("port-mahon", "the reef off St Philip's Point"),
    ("santander", "the sand bank of Santander"),
}


def test_a_ship_on_the_way_a_port_file_gives_strikes_no_danger_but_those_known():
    """Every port's ways in and out, mark by mark, with her berth and the outer road at their
    ends: whether a leg lies within a danger's reach, there being less water over its head at
    low water of springs than the largest hull draws (5.5 m)."""
    world = _track_world()
    struck = set()
    for port in world.dealings.ports.values():
        berth, road = [port.anchorage.position], [port.outer_road.position]
        for which, first, last in (
            ("in", road, berth),
            ("to_sea", berth, []),
            ("from_sea", [], road),
        ):
            read = (_mark(world, str(m)) for m in port.tracks.get(which) or [])
            marks = [*first, *(m[1] for m in read if m), *last]
            for a, b in itertools.pairwise(marks):
                if bearing_and_distance(a, b)[1] < 1.0:
                    continue  # her berth is the outer road itself, or the first mark
                for f, off, _ in world.chart.line_passes(a, b, 0.0):
                    head = f.head_above_datum_m()
                    if f.is_ground and head is not None and head > -5.5 and off < f.strikes_within:
                        struck.add((port.id, f.name))
    assert struck == WAYS_OVER_A_DANGER


# -- a save from before -----------------------------------------------------------------------


def test_a_ship_aground_on_a_rocks_old_circle_is_said_to_float_when_her_save_is_taken_up(
    monkeypatch, tmp_path
):
    """Another build's checkpoint with her aground a hundred and fifty metres from a rock that
    reaches fifty here: the loader says why she comes off, and she does; and of one that the
    ground still holds it says nothing."""
    from tests.test_replay import OTHER_BUILD, _restamp

    at = Position(50.05, -5.0)
    w = _cutter_at(at)
    rock = w.chart.find_feature("the Black Rock")
    place = destination(at, 0.0, 150.0)
    _lay(monkeypatch, w.chart, rock, place, extent_m=CABLE, extent_by="source", dries_m=9.0)
    w.run(5)
    assert w.ship.extra["aground"]["bottom"] == "the Black Rock (rock)"
    path = replay.save_to_file(w, tmp_path / "ashore.json")
    _restamp(path, OTHER_BUILD, checkpoint=True)
    _, report = replay.load_report(path)
    assert report.how == "checkpoint" and len(report.words) == 1
    _lay(monkeypatch, w.chart, rock, place, extent_m=50.0, extent_by="source", dries_m=9.0)
    again, report = replay.load_report(path)
    assert report.words[1:] == [
        f"The {w.ship.name} lay aground when the game was saved, and this build has no ground "
        "there to hold her: she floats as the game goes on."
    ]
    again.run(60)
    assert not again.ground.aground and again.log.of_kind("ship.afloat")


# -- a pole on a rock (carried fault 354) -------------------------------------------------------


@pytest.mark.parametrize(
    ("miles_from_the_rock", "farthest_nm"),
    [(0.0, C.DANGER_SEEN_NM), (0.5 * CABLE / units.NAUTICAL_MILE, C.DANGER_SEEN_NM), (1.0, 8.0)],
    ids=["on the rock", "half a cable from its mark", "a mile from it"],
)
def test_a_beacon_on_a_rock_is_seen_no_farther_than_the_rock(
    monkeypatch, miles_from_the_rock, farthest_nm
):
    """A pole of five metres on a rock was raised at twelve miles from the deck by its height
    alone. It is seen from three, as the rock is, and at high water too, when the rock is not;
    the same pole ashore is a mark like another."""
    chart = C.load_chart("channel-west")
    rock = replace(chart.find_feature("the Black Rock"), height_m=None, dries_m=1.0)
    at = destination(rock.position, math.pi, miles_from_the_rock * units.NAUTICAL_MILE)
    _lay(monkeypatch, chart, rock, rock.position)
    pole = C.Feature.from_dict(ROCK | {"id": "p", "kind": "beacon", "height_m": 5.0})
    _lay(monkeypatch, chart, pole, at)
    monkeypatch.setattr(chart, "_on_a_danger", {}, raising=False)

    def seen(nm: float, tide_m: float) -> set[str]:
        eye = destination(at, math.pi, nm * units.NAUTICAL_MILE)
        return {
            s.feature.id for s in chart.in_sight(eye, 30.0, None, "day", MORNING, False, tide_m)
        }

    for tide_m in (0.0, 4.0):
        assert "p" in seen(farthest_nm - 0.1, tide_m)
    assert "p" not in seen(17.0, 0.0)
    if farthest_nm == C.DANGER_SEEN_NM:
        assert "p" not in seen(farthest_nm + 0.1, 0.0)
    assert (rock.id in seen(1.5, 0.0), rock.id in seen(1.5, 4.0)) == (True, False)
