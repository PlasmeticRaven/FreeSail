"""Carried faults 568 and 574: every hull has the weather of the place where she is, whoever is
followed, wherever the game began, pinned or the systems' own.

It was read from the followed hull's own scenario, which pins none: the captain gone down into his
boat in a fog of a cable, the weather was fine, and every far captain saw to the horizon.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from freesail import units
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.geo import destination
from freesail.world.ships import vessel_from_spec
from tests.test_crews import world_at

FOG = {"sky": "thick", "weather": "fog", "visibility": "a cable"}


@pytest.fixture
def in_a_fog():
    """The frigate hove to in a pinned fog, a brig three miles off with a captain of her own."""
    w = world_at(49.5, -5.5, climatology=True)
    w.submit("set plain sail")
    w.submit("heave to")
    w.scenario.sky = dict(FOG)
    w.vessels.serial += 1
    spec = {
        "description": "merchant brig",
        "name": "Betsey",
        "nation": "britain",
        "position": destination(w.position, 90.0, 3.0 * units.NAUTICAL_MILE),
        "goal": "bound for Falmouth",
        "intent": "bound for Falmouth",
    }
    w.vessels.add(vessel_from_spec(w, spec, w.vessels.serial))
    w.run(60)
    return w


def _the_same_fog(w) -> None:
    now = w.conditions
    assert {"sky": now.sky, "weather": now.weather, "visibility": now.visibility} == FOG
    far = w.vessels.find("Betsey")
    assert w.vessels.strangers_of(w, far, set()) == []
    assert not [s for s in w.lookout.sightings if s.seen_as == "sail" and s.distance_m > 1852.0]


def test_a_pinned_fog_is_one_fog_from_the_ship_from_her_boat_and_for_a_far_captain(
    in_a_fog, tmp_path
):
    w = in_a_fog
    _the_same_fog(w)
    w.submit("go to the launch")
    w.run(60)
    assert w.own is not w.first_hull  # the boat is followed
    _the_same_fog(w)
    # a save made in the boat holds the pin, and is the same fog played on
    path = tmp_path / "in-the-boat.json"
    replay.save_to_file(w, path)
    again, how = replay.load(path, ship_factory)
    assert how == "checkpoint"
    again.run(60)
    _the_same_fog(again)
    w.submit("come alongside")
    w.run(600)
    assert w.own is w.first_hull
    _the_same_fog(w)


def test_a_pinned_fog_is_the_same_with_another_ship_followed(in_a_fog):
    w = in_a_fog
    w.follow("Betsey")
    w.run(60)
    now = w.conditions
    assert {"sky": now.sky, "weather": now.weather, "visibility": now.visibility} == FOG
    assert not [s for s in w.lookout.sightings if s.seen_as == "sail"]


def test_a_fog_come_down_while_the_captain_is_in_his_boat_is_come_down_for_his_ship(in_a_fog):
    """His ship, awake and not followed, has the weather of the hull that is: it stood as it was
    when he left her, and her lookout had the boat in sight half a mile off in a fog of a cable."""
    w = in_a_fog
    w.scenario.sky = None
    w.run(60)
    ship = w.own
    assert w.conditions.visibility != "a cable"
    w.submit("go to the launch")
    w.submit("give way")
    w.run(600)
    assert [s for s in ship.lookout.sightings if s.seen_as == "sail"]
    ship.scenario.sky = dict(FOG)
    w.run(120)
    assert w.own is not ship and ship.awake
    assert ship.conditions.visibility == w.conditions.visibility == "a cable"
    assert not [s for s in ship.lookout.sightings if s.seen_as == "sail"]
    assert [e for e in ship.log if e.kind == "lookout.sail_lost"]


def test_the_pin_outlives_the_ship_the_game_began_with(in_a_fog):
    """Her body gone from the sea, the first hull keeps the game's scenario still (package 60: she
    is never given up), and the sky it pins with it."""
    w = in_a_fog
    first = w.first_hull
    w.follow("Betsey")
    w.run(60)
    first.vessel.done = True
    w.run(600)
    assert w.first_hull is first and w.own is not first
    now = w.conditions
    assert {"sky": now.sky, "weather": now.weather, "visibility": now.visibility} == FOG


# ---------------------------------------------------------------------------
# Carried fault 574: far from where the game began
# ---------------------------------------------------------------------------


def _rain_east_of(w, km: float) -> None:
    """A weather of two places: rain and a mile's sight over `km` east of the start, fine short of
    it; the wind easterly there and westerly here."""
    field = w.systems

    def conditions_at(x_km, y_km, when=None):
        fine = replace(CONDITIONS, weather="fine", visibility="the horizon")
        return replace(CONDITIONS, weather="rain", visibility="a mile") if x_km > km else fine

    CONDITIONS = field.conditions_at(0.0, 0.0)
    field.conditions_at = conditions_at
    field.surface_wind_at = lambda x, y, when=None: (units.deg_to_rad(90 if x > km else 270), 6.0)


def _carried_east(w, km: float) -> None:
    """The first hull and the brig by her `km` to the eastward, as if sailed there: her easting on
    the plane and her place on the sphere moved together."""
    hull = w.first_hull
    brig = w.vessels.find("Betsey")
    hull.ship.dyn.x += km * 1000.0
    hull._position = hull._position.advanced(km * 1000.0, 0.0)
    hull._geo_last = (hull.ship_x, hull.ship_y)
    brig.position = destination(hull._position, 90.0, 3.0 * units.NAUTICAL_MILE)
    if brig.crew is not None:
        brig.crew._position = brig.position


@pytest.fixture
def far_from_the_start(in_a_fog):
    w = in_a_fog
    w.scenario.sky = None
    _rain_east_of(w, 300.0)
    _carried_east(w, 350.0)
    w.run(60)
    return w


def _rain(conditions) -> bool:
    return (conditions.weather, conditions.visibility) == ("rain", "a mile")


def test_one_rain_aboard_in_the_boat_for_the_ship_beside_her_and_with_the_brig_followed(
    far_from_the_start,
):
    w = far_from_the_start
    ship, brig = w.first_hull, w.vessels.find("Betsey")
    assert _rain(w.conditions)
    east = pytest.approx(units.deg_to_rad(90.0))
    assert w.wind.base_direction == east
    w.submit("go to the launch")
    w.run(60)
    assert w.own is not ship and w.own.ship_x / 1000.0 < 1.0  # counted from where she was made
    assert w.ship_x_km == pytest.approx(ship.ship_x_km, abs=0.5) and w.ship_x_km > 349.0
    assert _rain(w.conditions) and _rain(ship.conditions)
    assert w.wind.base_direction == east
    assert brig._wind_at(w)[0] == pytest.approx(90.0)  # a far ship's wind, hers and not the start's
    assert not [s for s in ship.lookout.sightings if s.seen_as == "sail" and s.distance_m > 2000.0]
    w.submit("come alongside")
    w.run(600)
    assert w.own is ship and _rain(w.conditions)
    w.follow("Betsey")
    w.run(60)
    assert w.own is brig.crew and _rain(w.conditions) and _rain(ship.conditions)


def test_a_consort_has_the_weather_of_her_own_place_and_not_ours(far_from_the_start):
    """The brig sixty miles to the westward, short of the rain: fine aboard her and rain aboard
    us, whichever of the two is followed."""
    w = far_from_the_start
    ship, brig = w.first_hull, w.vessels.find("Betsey")
    w.follow("Betsey")
    w.follow("the ship")
    for name in ("the ship", "Betsey"):
        w.follow(name)
        brig.position = destination(ship.position, 270.0, 60.0 * units.NAUTICAL_MILE)
        brig.crew._position = brig.position
        w.run(60)
        assert _rain(ship.conditions), name
        assert (brig.crew.conditions.weather, brig.crew.conditions.visibility) == (
            "fine",
            "the horizon",
        ), name


def test_the_coast_the_weather_asks_after_is_the_coast_of_the_place(far_from_the_start):
    """A sea breeze asks how far the coast is from a point of the weather's plane: the same answer
    whoever is followed."""
    w = far_from_the_start
    at = (w.ship_x_km - 300.0, w.ship_y_km + 20.0)
    aboard = w._coast_of_plane(*at)
    w.submit("go to the launch")
    w.run(1)
    assert aboard is not None and w._coast_of_plane(*at)[0] == pytest.approx(aboard[0], abs=0.5)


def test_the_boat_has_her_ships_weather_after_a_run_really_sailed():
    """Fifty kilometres and more under plain sail, no easting set by hand, in the systems' own
    weather: the glass's pressure and the wind in the boat are those of the ship beside her."""
    w = world_at(49.5, -5.5, climatology=True)
    w.submit("set plain sail")
    for _ in range(12):
        w.run(1800)
        run_km = (w.ship_x_km**2 + w.ship_y_km**2) ** 0.5
        if run_km > 50.0:
            break
    assert run_km > 50.0
    w.submit("heave to")
    w.run(600)
    ship = w.own
    there = w.systems.pressure_at(0.0, 0.0)
    aboard = w.conditions.pressure_hpa
    assert abs(aboard - there) > 0.2  # the start's weather is not hers any more
    w.submit("go to the launch")
    w.run(60)
    assert w.own is not ship
    here = w.systems.pressure_at(ship.ship_x / 1000.0, ship.ship_y / 1000.0)
    assert w.conditions.pressure_hpa == pytest.approx(here, abs=0.02)
    assert ship.conditions.pressure_hpa == pytest.approx(here, abs=0.02)
    assert w.wind.base_speed == pytest.approx(ship.wind.base_speed, abs=0.05)
    assert w.wind.base_direction == pytest.approx(ship.wind.base_direction, abs=0.01)


def test_a_game_begun_in_the_rain_has_none_of_it_nine_hours_on():
    """The scene the second reader played: a low that lies over the start; nine hours to the
    eastward, clearer weather, the ship hove to and a brig some miles off. The captain goes down
    into the boat: it read the rain of the start, and his ship lost the brig."""
    w = world_at(
        49.5,
        -5.5,
        systems=[
            {
                "name": "the low",
                "kind": "low",
                "radius_km": 500,
                "fronts": {"warm_deg": 120, "cold_deg": 250},
                "track": [
                    {"at": f"1805-06-{day}T00:00", "x_km": 0, "y_km": 100, "hpa": 1003}
                    for day in (10, 18)
                ],
            }
        ],
        background={"hpa": 1015, "gradient_hpa_per_100km": 0.6, "high_toward_deg": 180},
    )
    w.submit("set plain sail")
    w.submit("steer east")
    w.run(9 * 3600)
    assert w.ship_x_km > 50.0
    w.vessels.serial += 1
    spec = {
        "description": "merchant brig",
        "name": "Betsey",
        "nation": "britain",
        "position": destination(w.position, 90.0, 2.5 * units.NAUTICAL_MILE),
        "goal": "bound for Falmouth",
    }
    brig = w.vessels.add(vessel_from_spec(w, spec, w.vessels.serial))
    w.submit("heave to")
    w.run(1200)
    ship, now = w.own, w.conditions
    start = w.systems.conditions_at(0.0, 0.0, w.clock.ship_time)
    assert start.visibility == "a mile" and now.visibility_nm > 3.0
    assert ship.lookout.made_out(brig.id) is not None
    w.submit("go to the boat")
    w.run(1200)
    assert w.own is not ship
    assert ship.conditions.visibility == w.conditions.visibility
    assert w.conditions.visibility_nm > 3.0
    assert ship.lookout.made_out(brig.id) is not None
    assert w.own.lookout.made_out(brig.id) is not None


def _he_takes_the_brig(w):
    """The captain put in command of the brig, his first ship left to herself."""
    from freesail.world import command, knowledge
    from freesail.world.movement import put_aboard

    brig = w.vessels.find("Betsey")
    w.follow("Betsey")
    w.follow("the ship")
    person = knowledge.players_person(w)
    command.give(w, brig, person, by="the test")
    put_aboard(w, person, brig.crew, "quarterdeck", by="the boat")
    command.take_up(w, person, brig.crew)
    return brig


def test_the_pin_is_the_games_and_not_the_players_ships(in_a_fog):
    w = in_a_fog
    brig = _he_takes_the_brig(w)
    w.run(600)
    assert w.players is brig.crew is not w.first_hull
    now = w.conditions
    assert {"sky": now.sky, "weather": now.weather, "visibility": now.visibility} == FOG


def test_the_weather_does_not_slide_along_with_the_first_ship_as_she_sails_asleep(
    far_from_the_start,
):
    from freesail.world.crews import mirror_far

    w = far_from_the_start
    _he_takes_the_brig(w)
    w.run(60)
    first, there = w.first_hull, (w.ship_x_km, w.ship_y_km)
    first.vessel.position = destination(first.position, 270.0, 200_000.0)
    mirror_far(first)
    assert (w.ship_x_km, w.ship_y_km) == (
        pytest.approx(there[0], abs=3.0),
        pytest.approx(there[1], abs=3.0),
    )
    assert first.ship_x_km == pytest.approx(there[0] - 205.0, abs=6.0)


def test_the_air_she_sails_in_is_that_of_her_place(far_from_the_start):
    w = far_from_the_start
    w.submit("go to the launch")
    ship, field = w.first_hull, w.systems.conditions_at
    w.systems.conditions_at = lambda *a: replace(field(*a), air_mass="warm")
    w.run(120)
    assert w.own is not ship and ship.awake
    assert ship.wind.air_mass == w.wind.air_mass == "warm"


def test_a_ship_taken_command_of_after_a_passage_has_the_weather_of_her_place(far_from_the_start):
    w = far_from_the_start
    brig = _he_takes_the_brig(w)
    w.run(600)
    assert w.own is brig.crew is w.players and w.first_hull is not w.own
    assert _rain(w.conditions)
    assert w.wind.base_direction == pytest.approx(units.deg_to_rad(90.0))


def test_rain_that_came_while_he_was_away_is_not_said_to_set_in_as_he_comes_aboard(in_a_fog):
    w = in_a_fog
    w.scenario.sky = None
    w.run(60)
    ship = w.own
    w.submit("go to the launch")
    w.run(60)
    ship.scenario.sky = {"sky": "dark and gloomy", "weather": "rain", "visibility": "a mile"}
    w.run(1200)
    assert w.own is not ship and ship.conditions.weather == "rain"
    before = len(ship.log)
    w.submit("come alongside")
    w.run(600)
    assert w.own is ship
    came = [e.text for e in list(ship.log)[before:] if e.kind in ("weather.change", "weather.sky")]
    assert came == []


def _asleep(w, miles: float):
    """The brig a hull, and asleep, so many miles to the westward of us."""
    from freesail.world.crews import demote

    brig = w.vessels.find("Betsey")
    w.follow("Betsey")
    w.follow("the ship")
    brig.position = destination(w.position, 270.0, miles * units.NAUTICAL_MILE)
    brig.crew._position = brig.position
    demote(w, brig)
    return brig.crew


def test_a_consort_asleep_has_the_weather_of_her_own_place(far_from_the_start):
    w = far_from_the_start
    hers = _asleep(w, 60.0)
    w.run(120)
    assert not hers.awake
    assert _rain(w.first_hull.conditions)
    assert (hers.conditions.weather, hers.conditions.visibility) == ("fine", "the horizon")


def test_rain_that_came_while_she_slept_is_not_said_to_set_in_as_she_is_followed(in_a_fog):
    w = in_a_fog
    w.scenario.sky = None
    w.run(60)
    hers = _asleep(w, 20.0)
    w.scenario.sky = {"sky": "dark and gloomy", "weather": "rain", "visibility": "a mile"}
    w.run(120)
    assert not hers.awake and hers.conditions.weather == "rain"
    before = len(hers.log)
    w.follow("Betsey")
    w.run(120)
    came = [e.text for e in list(hers.log)[before:] if e.kind in ("weather.change", "weather.sky")]
    assert came == []


def test_a_squadrons_wind_and_the_regimes_are_the_winds_of_the_place(far_from_the_start):
    """Asked with the launch followed, 350 km from where the game began: the easterly there, and
    not the westerly of the start."""
    from freesail.world.regimes import _wind_kn_at
    from freesail.world.squadrons import _wind_from_at

    w = far_from_the_start
    w.systems.surface_wind_at = lambda x, y, when=None: (
        units.deg_to_rad(90 if x > 300 else 270),
        12.0 if x > 300 else 6.0,
    )
    w.submit("go to the launch")
    w.run(60)
    assert w.own is not w.first_hull
    here = w.first_hull.position
    assert _wind_from_at(w, here) == pytest.approx(90.0)
    assert _wind_kn_at(w, here) == pytest.approx(units.ms_to_knots(12.0))


OBSERVED_SEA = """name: An observed sea
seed: 11
start: 1805-11-12T04:00
position: {lat_deg: 49.70, lon_deg: -5.20}
region: channel-west
ship: none
weather: {climatology: true}
ships:
  - {id: a, description: merchant brig, name: Aa, nation: britain,
     position: 49 45 N 5 15 W, goal: "bound from the Longships for the Eddystone"}
  - {id: b, description: cutter, name: Bb, nation: britain,
     position: 48 20 N 5 50 W, goal: "patrolling off the Wolf within 4 miles"}
"""


def _an_observed_sea(tmp_path):
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    path = tmp_path / "observed.yaml"
    path.write_text(OBSERVED_SEA, encoding="utf-8")
    sf = load_scenario(str(path))
    w = make_scenario_world(sf)
    begin(w, sf)
    return w


def _the_ships_weather(w) -> list:
    out = [[(s.kind, s.x_km, s.y_km, s.anomaly_hpa) for s in w.systems.systems]]
    for v in w.vessels.vessels:
        x, y = w.weather_plane(v.position)
        at = (x / 1000.0, y / 1000.0)
        out.append((v.name, v.position, w.systems.surface_wind_at(*at)))
        out.append(w.systems.conditions_at(*at, w.clock.ship_time))
    return out


@pytest.mark.parametrize(
    "looks",
    [
        (("38 40 N 9 30 W", 60),),  # Lisbon, for a minute
        (("45 00 N 20 00 W", 3600),),
        (  # a square of ten degrees each way, and home
            ("49 42 N 15 12 W", 60),
            ("39 42 N 15 12 W", 60),
            ("39 42 N 5 12 W", 60),
        ),
    ],
    ids=["Lisbon", "the ocean", "a square"],
)
def test_an_observers_look_moves_no_ships_weather(tmp_path, looks):
    """Beside a world where nobody looked: every system there, and every ship's wind and sky the
    same, while the eye is away and when it is home again. A look at Lisbon for a minute had
    dropped the Channel's systems for good."""
    still, eye = _an_observed_sea(tmp_path), _an_observed_sea(tmp_path)
    for w in (still, eye):
        w.run(60)
    assert len(still.systems.systems) > 1
    for words, seconds in (*looks, ("49 42 N 5 12 W", 1200)):
        eye.look_at(words)
        for w in (still, eye):
            w.run(seconds)
        assert _the_ships_weather(eye) == _the_ships_weather(still), words


def test_the_sky_an_observer_sees_is_that_of_the_place_looked_at(tmp_path):
    w = _an_observed_sea(tmp_path)
    w.run(60)
    w.look_at("45 00 N 20 00 W")
    w.run(60)
    x, y = w.weather_plane(w.position)
    assert w.conditions == w.systems.conditions_at(x / 1000.0, y / 1000.0, w.clock.ship_time)
    assert w.ship_x_km == pytest.approx(x / 1000.0) and w.ship_x_km < -1000.0


def test_an_observers_weather_is_drawn_about_the_ships(tmp_path):
    """About the ship nearest the place it was drawn about; and with none on the sea it stays."""
    w = _an_observed_sea(tmp_path)
    w.run(60)
    brig, cutter = w.vessels.vessels
    brig.position = destination(brig.position, 270.0, 700_000.0)
    cutter.position = destination(cutter.position, 270.0, 600_000.0)
    w._observe_weather()
    x, y = w.weather_plane(cutter.position)
    assert w.systems.centre_km == pytest.approx((x / 1000.0, y / 1000.0))
    kept = w.systems.centre_km
    brig.done = cutter.done = "gone"
    w._observe_weather()
    assert w.systems.centre_km == kept


def _far_ship(w) -> None:
    w.vessels.serial += 1
    spec = {
        "description": "merchant brig",
        "name": "Far",
        "nation": "britain",
        "position": destination(w.position, 250.0, 1_100_000.0),
        "goal": "bound for Falmouth",
        "intent": "bound for Falmouth",
    }
    w.vessels.add(vessel_from_spec(w, spec, w.vessels.serial))


@pytest.mark.parametrize("observed", [False, True], ids=["a player's game", "an observed world"])
def test_to_follow_a_ship_far_off_moves_nobodys_weather(tmp_path, observed):
    """Beside a world where she was not followed: two minutes' watch of a ship 1,100 km off had
    dropped the systems about our own, for good."""

    def systems(w) -> list:
        return [(s.kind, s.x_km, s.y_km, s.anomaly_hpa) for s in w.systems.systems]

    worlds = []
    for _ in range(2):
        w = _an_observed_sea(tmp_path) if observed else world_at(49.5, -5.5, climatology=True)
        _far_ship(w)
        w.run(60)
        worlds.append(w)
    still, watched = worlds
    here = still.vessels.vessels[0].position if observed else still.position
    assert len(systems(still)) > 1
    for name, seconds in (("Far", 120), ("nobody" if observed else "the ship", 1800)):
        watched.follow(name)
        for w in worlds:
            w.run(seconds)
        assert systems(watched) == systems(still), name
        winds = []
        for w in worlds:
            x, y = w.weather_plane(here)
            winds.append(w.systems.surface_wind_at(x / 1000.0, y / 1000.0))
        assert winds[0] == pytest.approx(winds[1], abs=1e-9), name
    if not observed:
        assert watched.conditions == still.conditions
