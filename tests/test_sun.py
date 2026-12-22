"""The sun (spec M4 §5): sunrise, sunset and civil twilight by the NOAA approximation
against an almanac, the `daylight` reading through the registry, the two events on the
sun's own tick and once a day, the first-tick rule, the ship's easting as longitude, the
high latitudes, and the latitude saved with the scenario.
"""

from __future__ import annotations

import math
from datetime import date, datetime, timedelta

import pytest

from freesail.api import readings as R
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.sun import (
    DAY,
    METRES_PER_DEGREE,
    NIGHT,
    SERVED_NIGHT,
    SERVED_NIGHT_DEG,
    TWILIGHT,
    Sun,
    declination_and_equation_of_time,
)
from freesail.core.world import Scenario, World

FRIGATE = "data/ships/frigate-36.yaml"

# The almanac: the U.S. Naval Observatory's rise/set service (aa.usno.navy.mil, "Complete
# Sun and Moon Data for One Day") for 50.0 N, 0.0 E on 1 June 2026, in UT, which is the
# mean time of that meridian: civil twilight begins 03:13, sunrise 03:56, sunset 20:00,
# civil twilight ends 20:43. The model is asked to be within two minutes of each
# (spec §5: "a few minutes' accuracy is plenty"); the year is 1805 here, which moves
# these by well under a minute.
ALMANAC_1_JUNE_50N = {"dawn": "03:13", "sunrise": "03:56", "sunset": "20:00", "dusk": "20:43"}
ALMANAC_TOLERANCE_MIN = 2.0


def minutes_between(a: datetime, hhmm: str) -> float:
    h, m = (int(x) for x in hhmm.split(":"))
    return abs((a - a.replace(hour=h, minute=m, second=0)).total_seconds()) / 60.0


def test_declination_and_equation_of_time_at_the_solstices_and_equinox():
    decl, eqt = declination_and_equation_of_time(datetime(1805, 6, 21, 12))
    assert 23.0 <= decl * 180 / 3.141592653589793 <= 23.6  # the obliquity, 23.44°
    assert abs(eqt) < 3.0  # the equation of time is small in late June
    decl, _ = declination_and_equation_of_time(datetime(1805, 12, 21, 12))
    assert -23.6 <= decl * 180 / 3.141592653589793 <= -23.0
    decl, _ = declination_and_equation_of_time(datetime(1805, 3, 21, 12))
    assert abs(decl) < 0.02
    _, eqt = declination_and_equation_of_time(datetime(1805, 11, 3, 12))
    assert 15.0 <= eqt <= 17.0  # the year's greatest, about sixteen and a half minutes


def test_the_channel_on_the_first_of_june_against_the_almanac():
    times = Sun(50.0).times(date(1805, 6, 1))
    assert times.sentence is None
    for key, hhmm in ALMANAC_1_JUNE_50N.items():
        when = getattr(times, key)
        assert minutes_between(when, hhmm) <= ALMANAC_TOLERANCE_MIN, (key, when, hhmm)
    assert times.describe().startswith("Sunrise 03:56, sunset 19:5")


def test_midwinter_is_short_and_the_phases_follow_the_elevation():
    sun = Sun(50.0)
    times = sun.times(date(1805, 12, 21))
    assert times.sunrise.hour == 7 and times.sunset.hour == 16
    assert sun.phase(datetime(1805, 12, 21, 12)) == DAY
    assert sun.phase(datetime(1805, 12, 21, 16, 20)) == TWILIGHT
    assert sun.phase(datetime(1805, 12, 21, 23)) == NIGHT
    # the phase by elevation and the times by hour angle agree to a minute
    assert sun.phase(times.sunrise - timedelta(minutes=1)) == TWILIGHT
    assert sun.phase(times.sunrise + timedelta(minutes=1)) == DAY
    assert sun.phase(times.dusk - timedelta(minutes=1)) == TWILIGHT
    assert sun.phase(times.dusk + timedelta(minutes=1)) == NIGHT


def test_high_latitudes_give_a_sentence_and_no_crossing():
    midnight_sun = Sun(70.0).times(date(1805, 6, 21))
    assert midnight_sun.sunrise is None
    assert midnight_sun.describe() == "The sun does not set today at this latitude."
    polar_night = Sun(70.0).times(date(1805, 12, 21))
    assert polar_night.describe() == "The sun does not rise today at this latitude."
    white_night = Sun(62.0).times(date(1805, 6, 21))  # sets, but never six degrees under
    assert white_night.sunrise is not None and white_night.dawn is None
    assert "twilight lasts the night" in white_night.describe()
    phases = {Sun(70.0).phase(datetime(1805, 6, 21, h)) for h in range(24)}
    assert phases == {DAY}


def test_easting_turns_to_longitude_and_brings_the_sun_earlier():
    sun = Sun(50.0)
    one_degree = METRES_PER_DEGREE * 0.6427876  # cos 50°
    assert sun.longitude_deg(one_degree) == pytest.approx(1.0, abs=1e-6)
    home = sun.times(date(1805, 6, 1))
    east = sun.times(date(1805, 6, 1), one_degree)
    west = sun.times(date(1805, 6, 1), -one_degree)
    # four minutes of clock time a degree, as the NOAA formula has it
    assert (home.sunrise - east.sunrise).total_seconds() == pytest.approx(240.0, abs=1.0)
    assert (west.sunset - home.sunset).total_seconds() == pytest.approx(240.0, abs=1.0)


# ---------------------------------------------------------------------------
# Through the World: the reading, the events, the first tick
# ---------------------------------------------------------------------------


def point_world(start: datetime, **kw) -> World:
    return World(seed=3, scenario=Scenario(start_time=start, gustiness=0.0, variability=0.0, **kw))


def sun_events(world: World) -> list[tuple[int, str, str]]:
    return [(e.tick, e.kind, e.text) for e in world.log if e.kind.startswith("sun.")]


def test_daylight_is_a_reading_of_the_registry_and_nowhere_else():
    row = R.REGISTRY.get("daylight")
    assert not row.is_absent and row.kind == "daylight" and row.words == ("daylight",)
    w = point_world(datetime(1805, 6, 1, 12, 0))
    assert w.readings["daylight"] == DAY
    assert w.readings.as_dict()["daylight"] == DAY
    assert point_world(datetime(1805, 6, 1, 1, 0)).readings["daylight"] == NIGHT
    assert point_world(datetime(1805, 6, 1, 3, 30)).readings["daylight"] == TWILIGHT
    # the console's state line reads it through the registry too
    assert w.summary_lines()[2].startswith("Day. Sunrise 03:56, sunset ")


def test_sunset_and_sunrise_are_events_on_the_suns_tick_once_a_day():
    w = point_world(datetime(1805, 6, 1, 19, 40))
    w.run(3900)  # to 20:45, through sunset and dusk
    events = sun_events(w)
    assert [k for _, k, _ in events] == ["sun.set"]
    tick, _, text = events[0]
    assert text == "Sunset."
    assert (w.clock.start + timedelta(seconds=tick)).strftime("%H:%M") == "19:59"
    sunset = w.log[[e.kind for e in w.log].index("sun.set")]
    assert sunset.severity.value == "notable"
    assert w.readings["daylight"] == NIGHT
    m = point_world(datetime(1805, 6, 1, 3, 0))
    m.run(2 * 3600)
    events = sun_events(m)
    assert [k for _, k, _ in events] == ["sun.rise"]
    assert events[0][2] == "Sunrise."
    assert (m.clock.start + timedelta(seconds=events[0][0])).strftime("%H:%M") == "03:56"


def test_a_sunrise_before_the_start_is_not_an_event_of_this_log():
    """The default scenario opens at 04:00 on 1 June at 50 N, four minutes after sunrise:
    the phase at the start is read, not announced, so the first event is the first
    crossing after tick 0 (sunset, sixteen hours on)."""
    w = World(seed=3)
    assert w.readings["daylight"] == DAY
    w.run(3600)
    assert sun_events(w) == []
    exactly = point_world(datetime(1805, 6, 1, 3, 56, 28))  # the crossing's own second
    assert exactly.readings["daylight"] == DAY
    exactly.run(600)
    assert sun_events(exactly) == []


def test_a_whole_day_raises_each_event_once_and_deterministically():
    def day() -> World:
        w = point_world(datetime(1805, 6, 1, 0, 0))
        w.run(24 * 3600)
        return w

    a, b = day(), day()
    assert [k for _, k, _ in sun_events(a)] == ["sun.rise", "sun.set"]
    assert sun_events(a) == sun_events(b)
    assert a.log.digest() == b.log.digest()


def test_the_midnight_sun_raises_nothing_and_does_not_crash():
    w = point_world(datetime(1805, 6, 21, 0, 0), latitude_deg=70.0)
    w.run(24 * 3600)
    assert sun_events(w) == []
    assert w.summary_lines()[2] == "Day. The sun does not set today at this latitude."


def test_the_ships_easting_moves_the_suns_clock():
    """A point ship steaming east all day meets sunset earlier by the clock: four
    minutes of clock time a degree of longitude."""
    still = point_world(datetime(1805, 6, 1, 12, 0))
    east = point_world(datetime(1805, 6, 1, 12, 0))
    east.submit("steer east")
    east.submit("speed 12 knots")
    still.run(9 * 3600)
    while not sun_events(east) and east.clock.tick < 9 * 3600:
        east.tick()
    (t_still, _, _), (t_east, _, _) = sun_events(still)[0], sun_events(east)[0]
    made_east_m = east.ship.x  # where she was when the sun set on her
    expected_earlier_s = 240.0 * east.sun.longitude_deg(made_east_m)
    assert expected_earlier_s > 60.0
    assert t_still - t_east == pytest.approx(expected_earlier_s, abs=60.0)


def test_latitude_is_saved_with_the_scenario_and_older_saves_load_at_fifty():
    w = point_world(datetime(1805, 6, 21, 0, 0), latitude_deg=70.0)
    w.run(600)
    data = w.save()
    assert data["scenario"]["latitude_deg"] == 70.0
    copy = replay.replay(data)
    assert copy.sun.latitude_deg == 70.0 and copy.log.digest() == w.log.digest()
    old = dict(data["scenario"])
    del old["latitude_deg"]
    assert Scenario.from_dict(old).latitude_deg == 50.0


def test_the_frigate_carries_the_same_sun(tmp_path):
    w = make_world(
        7,
        FRIGATE,
        Scenario(
            start_time=datetime(1805, 6, 1, 19, 50),
            wind_from_deg=0.0,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=180.0,
        ),
    )
    w.submit("set plain sail")
    w.run(1200)
    assert [k for _, k, _ in sun_events(w)] == ["sun.set"]
    assert w.readings["daylight"] == TWILIGHT
    path = replay.save_to_file(w, tmp_path / "sunset.json")
    from freesail.api.session import ship_factory

    copy = replay.replay(replay.load_file(path), ship_factory)
    assert sun_events(copy) == sun_events(w)


# The sun's place against the almanac (package 135, step 3; the game reader's nudge 280: the
# served altitude planted two degrees high passed every test, since each compared the game with
# itself). The figures are the U.S. Naval Observatory's, its Astronomical Applications
# Department's "Celestial Navigation Data for Assumed Position and Time" (aa.usno.navy.mil, its
# data service, version 4.0.1, asked on 18 December 2026): the Sun's computed altitude Hc and
# its true azimuth Zn, of its centre, with no correction for refraction, semi-diameter or
# parallax, as the game's are. Each is for a date, an hour of UT and a place in the game's
# waters, by sea and season: (date, UT, degrees north, degrees east, Hc, Zn). The ship's clock
# keeps the mean time of her start meridian (`core.sun`), four minutes later than UT for each
# degree east; the longitudes are whole minutes of time, so that the hour is the served minute.
USNO_SUN = [
    ("1805-06-01", "08:00", 50.0, 0.0, 36.2400, 98.6480),  # the Channel: the plane's default
    ("1805-06-01", "16:30", 50.0, 0.0, 30.6259, 268.4925),
    ("1805-12-21", "10:00", 50.75, -1.0, 11.0308, 151.6076),  # off Spithead at midwinter
    ("1805-03-21", "14:00", 37.6, -1.0, 45.0125, 220.1979),  # off Cartagena at the equinox
    ("1805-10-21", "11:30", 36.2, -6.25, 42.2276, 166.7538),  # off Cape Trafalgar
    ("1805-09-15", "07:00", 40.75, 14.25, 24.8101, 108.4945),  # the Bay of Naples
    ("1805-07-04", "13:00", 60.0, 5.0, 50.5907, 208.2428),  # the North Sea, at sixty north
    ("1805-01-15", "15:00", 18.0, -76.75, 38.4738, 137.9374),  # off Port Royal, Jamaica
]
# Spencer's series (NOAA, `core.sun`) against these eight, measured: within 0.25 degrees in
# altitude and 0.41 in bearing as worked, and 0.27 and 0.50 as served after its rounding (to a
# tenth of a degree and a whole one). The bounds keep a margin over those and catch a sun a
# degree out in either.
SUN_ALTITUDE_WITHIN_DEG = 0.35
SUN_BEARING_WITHIN_DEG = 0.5
SERVED_ALTITUDE_WITHIN_DEG = 0.35
SERVED_BEARING_WITHIN_DEG = 1.0


def _turn(deg: float) -> float:
    return (deg + 180.0) % 360.0 - 180.0


def _clock(day: str, ut: str, east_deg: float) -> datetime:
    return datetime.fromisoformat(f"{day}T{ut}") + timedelta(minutes=4.0 * east_deg)


@pytest.mark.parametrize(
    ("day", "ut", "north", "east", "hc", "zn"), USNO_SUN, ids=[f"{c[0]} {c[1]}" for c in USNO_SUN]
)
def test_the_suns_altitude_and_bearing_worked_and_served_are_the_almanacs(
    day, ut, north, east, hc, zn
):
    """The sun's altitude (`Sun.elevation_deg`) and true bearing (`Sun.azimuth_deg`) at a ship
    on her start meridian, and the two as served to the view (`Sun.served`), each within its
    bound of the USNO's figures above."""
    sun, when = Sun(north), _clock(day, ut, east)
    assert abs(sun.elevation_deg(when) - hc) <= SUN_ALTITUDE_WITHIN_DEG
    assert abs(_turn(sun.azimuth_deg(when) - zn)) <= SUN_BEARING_WITHIN_DEG
    bearing, altitude = sun.served(when)
    assert abs(altitude - hc) <= SERVED_ALTITUDE_WITHIN_DEG
    assert abs(_turn(bearing - zn)) <= SERVED_BEARING_WITHIN_DEG


def test_the_sun_the_snapshot_serves_on_the_plane_is_the_almanacs():
    """The sun the view is served (`snapshot.sun`), the game's whole road to it, on the plane at
    the Channel's latitude at the two hours of 1 June 1805 above, against the USNO's figures:
    not the game's own working compared with itself."""
    from freesail.api import queries

    for day, ut, north, east, hc, zn in USNO_SUN[:2]:
        assert (north, east) == (50.0, 0.0)
        scenario = Scenario(wind_speed_kn=12.0, start_time=_clock(day, ut, east))
        w = make_world(7, FRIGATE, scenario)
        sun = queries.snapshot(w)["sun"]
        assert abs(sun["altitude_deg"] - hc) <= SERVED_ALTITUDE_WITHIN_DEG, (ut, sun)
        assert abs(_turn(sun["bearing_deg"] - zn)) <= SERVED_BEARING_WITHIN_DEG, (ut, sun)


# ---------------------------------------------------------------------------
# What nobody aboard can see gives nobody her place (the lead's nudge 334, must 4)
# ---------------------------------------------------------------------------


# a settled high to pin a sky under
SETTLED = [
    {
        "name": "the high",
        "kind": "high",
        "radius_km": 1500,
        "track": [
            {"at": "1805-06-12T00:00", "x_km": 500, "y_km": -600, "hpa": 1022},
            {"at": "1805-06-13T12:00", "x_km": 500, "y_km": -600, "hpa": 1022},
        ],
    }
]


def _sun_at(lat: float, start: datetime, sky: dict[str, str] | None = None) -> dict:
    """The sun a page is served from a World in that latitude at an hour, the game's whole road
    to it, under a sky pinned."""
    world = point_world(start, latitude_deg=lat, systems=SETTLED if sky else [], sky=sky)
    assert sky is None or (world.conditions.sky, world.conditions.weather) == tuple(sky.values())
    return world.sun_served()


@pytest.mark.parametrize("month", (6, 12))
def test_the_sun_by_night_is_one_fixed_value_wherever_she_is(month):
    """Sixty minutes of the sun served from ten at night off the Lizard in June, fitted to its
    path, gave her latitude within 1.6 miles and her longitude within 1.0. By night every hour
    and every place are served one value, in June too, when the sun is never eighteen degrees
    down in the Channel; and by the evening's twilight, which the view is drawn by, the sun is
    served as it stands."""
    first = datetime(1805, month, 12, 22, 0)
    seen = [
        _sun_at(lat, first + timedelta(minutes=m))
        for m, lat in ((0, 49.5), (1, 49.5), (60, 49.5), (240, 47.9))
    ]
    fixed = {"bearing_deg": SERVED_NIGHT[0], "altitude_deg": SERVED_NIGHT[1]}
    assert seen == [fixed] * 4
    sun, dusk = Sun(49.5), 0
    for m in range(24 * 60):  # every minute of the day and night, from her place
        when = datetime(1805, month, 12) + timedelta(minutes=m)
        true = sun.served(when)
        down = true[1] < -SERVED_NIGHT_DEG
        assert sun.served_to_her(when) == (SERVED_NIGHT if down else true), (when, true)
        dusk += -SERVED_NIGHT_DEG <= true[1] < 0.0
    assert dusk > 60  # and the twilight itself was in it, evening and morning


THICK = {"sky": "overcast", "weather": "rain"}
FAIR = {"sky": "clear", "weather": "fine"}


def test_the_sun_the_weather_hides_is_served_alike_over_all_her_square():
    """Nobody aboard sees the sun in rain or under an overcast sky, and what is served is one sun
    for every place in the square of two degrees she is in, moving as it does and never her own:
    two ships ninety miles apart are served alike at every minute, and neither sun is the one over
    her. In clear weather each is served her own."""
    nine = datetime(1805, 6, 12, 9, 0)
    hid = [_sun_at(lat, nine, THICK) for lat in (49.9, 48.2)]
    seen = [_sun_at(lat, nine, FAIR) for lat in (49.9, 48.2)]
    assert hid[0] == hid[1] and hid[0] not in seen and seen[0] != seen[1], (hid, seen)
    # through a forenoon and an afternoon, east and west in her square too
    here, there = (49.9, 0.1), (48.2, 1.9)
    moved = set()
    for m in range(0, 9 * 60, 7):
        when, two = nine + timedelta(minutes=m), []
        for lat, lon in (here, there):
            sun = Sun(lat)
            x = lon * METRES_PER_DEGREE * math.cos(math.radians(lat))
            two.append(sun.served_to_her(when, x, hidden=True))
            own = sun.served_to_her(when, x)
            assert own == sun.served(when, x) != two[-1], (when, lat, lon)
            # as good to draw a thick day by: her own within a few degrees
            assert abs(own[1] - two[-1][1]) < 2.0 and abs(_turn(own[0] - two[-1][0])) < 6.0
        assert two[0] == two[1], (when, two)
        moved.add(two[0])
    # and it moves as the sun does: one that stood still and stepped would tell its altitude by
    # the minute it steps
    assert len(moved) == len(range(0, 9 * 60, 7))
