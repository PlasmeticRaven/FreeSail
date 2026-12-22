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


CHANNEL = {"lat_deg": 49.5, "lon_deg": -5.0}


def _at_sea(start: datetime, sky: dict[str, str] | None = None, **kw) -> World:
    """A frigate at a place in the Channel at an hour, under a sky pinned."""
    kw = {"position": CHANNEL, "wind_speed_kn": 12.0, **kw}
    scenario = Scenario(start_time=start, systems=SETTLED, sky=sky or FAIR, **kw)
    w = make_world(7, FRIGATE, scenario)
    assert (w.conditions.sky, w.conditions.weather) == tuple((sky or FAIR).values())
    return w


THICK = {"sky": "overcast", "weather": "rain"}
FAIR = {"sky": "clear", "weather": "fine"}
WRONG_ACCOUNT = "set the reckoning to 49 40 N 8 00 W"  # three degrees west of her


def _served(w: World) -> tuple[int, float]:
    sun = w.sun_served()
    return sun["bearing_deg"], sun["altitude_deg"]


@pytest.mark.parametrize("month", (6, 12))
def test_the_sun_by_night_is_one_fixed_value_wherever_she_is(month):
    """An hour of the sun served by night, which nobody aboard can see, fitted to its path, gave
    her latitude within 1.6 miles and her longitude within 1.0. By night every hour and every place
    are served one value, in June too, when the sun is never eighteen degrees down in the
    Channel."""
    first = datetime(1805, month, 12, 22, 0)
    for lat, minutes in ((49.5, 0), (49.5, 1), (49.5, 60), (47.9, 240)):
        w = _at_sea(first + timedelta(minutes=minutes), position={"lat_deg": lat, "lon_deg": -5.0})
        assert _served(w) == SERVED_NIGHT, (lat, minutes)


@pytest.mark.parametrize("month", (6, 12))
def test_the_sun_under_the_horizon_is_served_from_the_place_by_her_account(month):
    """The lead's nudge 365: an hour of the evening's twilight, served from where she truly was,
    gave her place within a mile. Every minute of a day and a night: while the sun is up it is
    served from her place; under the horizon it is the sun over the place by her own account, and
    below SERVED_NIGHT_DEG of that sun the one fixed value. Two ships six hundred miles apart whose
    accounts agree are served alike at every such minute, whatever their true sun does."""
    here, there, account = (49.5, 0.0), (41.0, 6.0), (47.5, -3.0)
    suns = [
        (Sun(lat), e * METRES_PER_DEGREE * math.cos(math.radians(lat)))
        for lat, e in (here, there, account)
    ]
    up = twilight = night = 0
    for m in range(24 * 60):
        when = datetime(1805, month, 12) + timedelta(minutes=m)
        by_account = suns[2][0].served(when, suns[2][1])
        unseen = SERVED_NIGHT if by_account[1] < -SERVED_NIGHT_DEG else by_account
        for sun, x in suns[:2]:
            served = sun.served_to_her(when, x, account)
            day = sun.phase(when, x) == DAY
            assert served == (sun.served(when, x) if day else unseen), (when, day)
            up += day
            twilight += not day and served != SERVED_NIGHT
            night += served == SERVED_NIGHT
    assert up > 600 and twilight > 60 and night > 300  # each of the three was in it


def test_the_sun_the_weather_hides_is_served_from_the_place_by_her_account():
    """Nobody aboard sees the sun in rain or under an overcast sky: a noon of it is served over the
    place by her own account, moving as the sun does, with no edge at any known place: a ship going
    north over 50 N by her account sees it move by no more than its own steps (the squares it was
    served over before stood it down two degrees there in one minute)."""
    nine, lat = datetime(1805, 6, 12, 9, 0), 49.5
    account = (47.5, -3.0)
    sun, own = Sun(lat), Sun(account[0])
    x = account[1] * METRES_PER_DEGREE * math.cos(math.radians(account[0]))
    for m in range(0, 9 * 60, 7):
        when = nine + timedelta(minutes=m)
        assert sun.served_to_her(when, 0.0, account, hidden=True) == own.served(when, x)
        assert sun.served_to_her(when, 0.0, account) == sun.served(when, 0.0) != own.served(when, x)
    last = None
    for m in range(-30, 31):  # eight knots to the northward, over 50 N and her start meridian
        when, account = nine + timedelta(minutes=m), (50.0 + m * 8.0 / 3600.0, m / 3600.0)
        bearing, altitude = sun.served_to_her(when, 0.0, account, hidden=True)
        if last is not None:
            assert abs(altitude - last[1]) <= 0.3 and abs(_turn(bearing - last[0])) <= 1, when
        last = bearing, altitude


@pytest.mark.parametrize(
    ("hour", "sky", "seen"),
    [((9, 0), FAIR, True), ((9, 0), THICK, False), ((20, 25), FAIR, False)],
    ids=["a clear forenoon", "a forenoon of rain", "the evening's twilight"],
)
def test_a_ships_page_is_served_the_sun_by_her_account_when_nobody_can_see_it(hour, sky, seen):
    """The game's whole road to it: a frigate whose captain has the reckoning set three
    degrees from where she is. The next minute's sun is the one over her in a clear forenoon, and in
    rain or by twilight the one over the place by account the page is served beside it."""
    from freesail.api import queries

    w = _at_sea(datetime(1805, 6, 12, *hour), sky)
    w.submit(WRONG_ACCOUNT)
    w.run(120)
    snap, when = queries.snapshot(w), w.clock.ship_time
    account = snap["reckoning"]
    assert abs(account["lat_deg"] - 49.67) < 0.1 and abs(account["lon_deg"] + 8.0) < 0.1, account
    lat, east = account["lat_deg"], account["lon_deg"] - CHANNEL["lon_deg"]
    over_account = Sun(lat).served(when, east * METRES_PER_DEGREE * math.cos(math.radians(lat)))
    over_her = w.sun.served(when, w.ship_x)
    assert abs(over_account[1] - over_her[1]) > 0.5  # and the two are not one sun
    assert (snap["sun"]["bearing_deg"], snap["sun"]["altitude_deg"]) == (
        over_her if seen else over_account
    )


def test_a_world_with_no_account_is_served_the_unseen_sun_from_the_scenarios_own_place():
    """On the plane there is no account: by twilight and in rain the sun is the scenario's own
    place's, wherever she has got to on it."""
    for hour, sky in (((9, 0), THICK), ((20, 25), FAIR)):
        w = _at_sea(datetime(1805, 6, 12, *hour), sky, position=None, latitude_deg=49.5)
        w.ship.dyn.x += 200_000.0  # and a hundred miles to the eastward since
        w.run(60)
        when = w.clock.ship_time
        assert _served(w) == Sun(49.5).served(when) != Sun(49.5).served(when, w.ship_x)


def test_each_crewed_ship_is_served_the_unseen_sun_by_her_own_account():
    """Two ships with people of their own, in the evening's twilight: each is served the sun over
    the place by her own account, and neither by the other's. It is kept for each hull, as her
    account is; it was one for all of them, the first to be worked in the minute."""
    from freesail.api import queries
    from freesail.world import crews
    from tests.test_brains import put

    w = _at_sea(datetime(1805, 6, 12, 20, 40), region="channel-west", nation="britain")
    off = {"lat_deg": 49.52, "lon_deg": -5.0}
    v = put(w, "cutter", "france", off, "cruising off the Lizard within 10 miles")
    crews.promote(w, v)
    w.submit(WRONG_ACCOUNT)
    w.run(120)
    when, suns = w.clock.ship_time, []
    for hull in (w.own, v.crew):
        with w.as_hull(hull):
            snap = queries.snapshot(w)
            at, start = snap["reckoning"], w.origin
            east = (at["lon_deg"] - start.lon_deg) * math.cos(math.radians(at["lat_deg"]))
            over = Sun(at["lat_deg"]).served(when, east * METRES_PER_DEGREE)
            assert (snap["sun"]["bearing_deg"], snap["sun"]["altitude_deg"]) == over, hull.id
            suns.append(over)
    assert suns[0] != suns[1] and all(-SERVED_NIGHT_DEG < a < 0.0 for _b, a in suns), suns
