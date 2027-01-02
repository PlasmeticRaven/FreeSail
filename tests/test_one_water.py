"""One water, one sun, one first day and one sky for every hull (package 154, carried fault 573):
what is the game's is kept by the World and asked of no hull, and outlives the ship the game began
with.
"""

from __future__ import annotations

from datetime import timedelta

import pytest

from freesail import units
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.ships import vessel_from_spec
from tests.test_crews import world_at

SET = {"knots": 3.0, "toward_deg": 90.0}


def _a_sea(current=None, **more):
    """The frigate hove to with a brig three miles to the northward, under way."""
    w = world_at(49.0, -7.5, **more)
    w.submit("set plain sail")
    w.submit("heave to")
    w.vessels.serial += 1
    spec = {
        "description": "merchant brig",
        "name": "Betsey",
        "nation": "britain",
        "position": destination(w.position, 0.0, 3.0 * units.NAUTICAL_MILE),
        "goal": "bound for Falmouth",
        "intent": "bound for Falmouth",
    }
    w.vessels.add(vessel_from_spec(w, spec, w.vessels.serial))
    w.run(60)
    w.scenario.current = current
    return w


def _east_nm(a: Position, b: Position) -> float:
    return a.offset_to(b)[0] / units.NAUTICAL_MILE


def _run_of_ten_minutes(current) -> dict[str, float]:
    w = _a_sea(current)
    w.submit("go to the launch")
    w.submit("give way")
    w.run(60)
    places = lambda: {  # noqa: E731
        "the ship": w.first_hull.position,
        "the launch": w.own.position,
        "the brig": w.vessels.find("Betsey").position,
    }
    assert w.own is not w.first_hull
    before = places()
    w.run(600)
    after = places()
    return {who: _east_nm(before[who], after[who]) for who in before}


def test_truth_7_1200_the_stated_current_sets_every_hull_on_one_water_alike():
    """Read from each hull's own scenario, it set the first hull alone: half a mile in these ten
    minutes, and her launch and the brig none."""
    slack, running = _run_of_ten_minutes(None), _run_of_ten_minutes(SET)
    for who in slack:
        assert running[who] - slack[who] == pytest.approx(0.5, abs=0.01), who


def test_a_far_ship_is_set_and_one_at_anchor_is_not():
    w = _a_sea()
    brig = w.vessels.find("Betsey")
    here, run = brig.position, []
    for w.scenario.current in (None, SET):  # the tide's stream is in both
        brig.position = here
        brig._stream(w, 600.0)
        run.append(_east_nm(here, brig.position))
    assert run[1] - run[0] == pytest.approx(0.5, abs=0.001)
    brig.plan, brig.crew = [("anchor", "")], None
    here = brig.position
    brig.tick(w, 600.0)
    assert brig.position == here


def _carried_east(w, km: float) -> None:
    hull = w.first_hull
    hull.ship.dyn.x += km * 1000.0
    hull._position = hull._position.advanced(km * 1000.0, 0.0)
    hull._geo_last = (hull.ship_x, hull.ship_y)


def test_truth_7_1201_the_sun_is_that_of_the_place_in_the_boat_as_aboard():
    """Worked from the metres a hull had made since she was made, it rose nineteen minutes later
    in the launch than in the ship beside her."""
    w = _a_sea()
    _carried_east(w, 350.0)
    w.run(1)
    aboard, noon = w.sun_times(), w.navigation.noon_by_the_sun()
    w.submit("go to the launch")
    w.run(1)
    assert w.own is not w.first_hull
    in_the_boat = w.sun_times()
    assert abs(in_the_boat.sunrise - aboard.sunrise) < timedelta(seconds=2)
    assert abs(w._sun_now().transit(w.clock.ship_time, w.sun_x) - noon) < timedelta(seconds=2)


def test_truth_7_1202_the_games_first_day_is_one_whoever_is_followed():
    w = _a_sea()
    began = w.scenario.start_time
    w.follow("Betsey")
    w.run(60)
    assert w.scenario.start_time != began
    assert w.game_scenario.start_time == began


def test_the_weather_stands_over_the_earth_and_does_not_go_with_the_set():
    """The brig's place on the weather's plane is her place on the earth: the frame went with the
    frigate's water, and every ship's weather half a mile with it in ten minutes."""
    w = _a_sea(SET, climatology=True)
    mark = destination(w.position, 45.0, 10.0 * units.NAUTICAL_MILE)
    before = w.weather_plane(mark)
    w.run(600)
    now = w.weather_plane(mark)
    assert now == pytest.approx(before, abs=3.0)
    hers = w.weather_plane(w.first_hull.position)
    assert hers == pytest.approx((w.first_hull.sun_x, w.first_hull.ship_y), abs=3.0)


def test_truth_7_1203_the_weathers_plane_is_kept_when_the_first_ship_is_gone(tmp_path):
    """She goes, by hand here: nobody's weather moves as she goes, nor after, whatever becomes of
    what is left of her, and a save made then holds it."""
    w = _a_sea(SET, climatology=True)
    w.game_scenario.sky = {"weather": "fog", "visibility": "a cable"}
    brig = w.vessels.find("Betsey")
    w.follow("Betsey")
    w.run(60)
    first = w.first_hull
    before, sun = w.weather_plane(brig.position), w.sun_times().sunrise
    w.first_hull_gone()
    assert w.weather_plane(brig.position) == before
    # nothing of hers is asked for any more
    first._position, first._geo_last, first.scenario = None, (9e9, 9e9), None
    assert w.weather_plane(brig.position) == before
    assert w.sun_times().sunrise == sun
    assert w.weather_of(w.own).visibility == "a cable"
    assert w.stated_current()[0] == pytest.approx(units.knots_to_ms(3.0))
    here = brig.position
    there = destination(here, 90.0, 5000.0)
    a, b = w.weather_plane(here), w.weather_plane(there)
    assert b[0] - a[0] == pytest.approx(5000.0, rel=0.001)


def test_a_save_made_before_the_scenario_was_kept_finds_it_on_the_first_hull():
    w = _a_sea(SET)
    del w.__dict__["_game_scenario"]
    assert w.game_scenario is w.first_hull.scenario
    assert "_plane_kept" not in w.__dict__


def test_the_set_run_is_kept_in_a_save(tmp_path):
    w = _a_sea(SET, climatology=True)
    w.run(120)
    path = tmp_path / "set.json"
    replay.save_to_file(w, path)
    again, how = replay.load(path, ship_factory)
    assert how == "checkpoint"
    assert again.weather_plane(w.position) == pytest.approx(w.weather_plane(w.position), abs=0.01)
    assert again._game_scenario is again.first_hull.scenario
    assert bearing_and_distance(again.position, w.position)[1] < 0.01


RAIN = {"sky": "dark and gloomy", "weather": "rain", "visibility": "a mile"}


def _weathers_lines(hull) -> list[tuple[int, str]]:
    return [(e.tick, e.text) for e in hull.log if e.kind in ("weather.sky", "weather.change")]


def test_rain_is_in_the_log_of_every_ship_it_comes_to_at_its_own_minute():
    """The captain in his launch, and it comes on to rain: his ship's log said that four sails
    went out of sight, and never that it rained. A consort's has it too, awake or asleep, and
    nobody's is told it again when the captain comes aboard."""
    from freesail.world.crews import demote

    w = _a_sea(climatology=True)
    ship, brig = w.first_hull, w.vessels.find("Betsey")
    w.follow("Betsey")
    w.follow("the ship")
    brig.position = destination(w.position, 0.0, 20.0 * units.NAUTICAL_MILE)
    brig.crew._position = brig.position
    demote(w, brig)
    w.submit("go to the launch")
    w.run(120)
    launch = w.own
    assert launch is not ship and not brig.crew.awake
    before = {h.id: len(_weathers_lines(h)) for h in (ship, launch, brig.crew)}
    w.scenario.sky = None
    w.game_scenario.sky = dict(RAIN)
    w.run(60)
    came = [_weathers_lines(h)[before[h.id] :] for h in (ship, launch, brig.crew)]
    assert came[0] and came[0] == came[1] == came[2]
    assert came[0][-1][1] == "Rain set in."
    assert w.clock.tick - 60 < came[0][-1][0] <= w.clock.tick
    w.submit("come alongside")
    w.run(600)
    assert w.own is ship
    assert _weathers_lines(ship)[before[ship.id] :] == came[0]


def test_a_stated_current_carries_off_no_ship_held_by_her_anchor_or_the_ground(tmp_path):
    """Player B: two consorts at anchor in Carrick Road, and a current of two knots stated: both two
    miles off in the hour with their anchors down, and aground on the way. The first ship had gone
    so always."""
    from tests.test_consort_at_anchor import TENDER, scenario_world

    text = TENDER.read_text(encoding="utf-8")
    text = text.replace("crewed: {cap: 0}", "crewed: {cap: 2, range_nm: 4}")
    path = tmp_path / "tender.yaml"
    path.write_text(text + "\ncurrent: {knots: 2.0, toward_deg: 90.0}\n", encoding="utf-8")
    w = scenario_world(path, 60)
    hull = w.vessels.find("Raven").crew
    assert w.at_anchor and hull.at_anchor and hull.awake
    began = [h.position for h in (w.first_hull, hull)]
    w.run(1200)
    for h, was in zip((w.first_hull, hull), began, strict=True):
        assert bearing_and_distance(was, h.position)[1] < 150.0  # a mile and a quarter of it
        assert h.at_anchor and not h._aground
    # and a ship on the ground, no anchor down
    w = _a_sea(SET)
    was = w.position
    w._aground = True
    w._geo_last = (w.ship_x, w.ship_y)
    w._tick_geo()
    assert w.position == was
    w._aground = False
    w._tick_geo()
    assert w.position != was
