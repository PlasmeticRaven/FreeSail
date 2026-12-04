"""Package 133: the handling of today's ships (docs/design/Report-Package133.md), truths 7-810
to 7-829.

Each truth here reads the ship's state or the log by itself: none asks the function that chose
the answer what the answer should be. The bands have their measures beside them, old beside new
where the game moved (docs/dev/TuningNotes.md, "Package 133").
"""

from __future__ import annotations

import math
import re
from datetime import datetime

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario

FRIGATE = "data/ships/frigate-36.yaml"
SEVENTY_FOUR = "data/ships/seventy-four.yaml"
BRIG = "data/ships/brig.yaml"
SIXTY_FOUR = "data/ships/sixty-four.yaml"
BOATS = (
    "data/ships/boat-cutter-23.yaml",
    "data/ships/boat-cutter-28.yaml",
    "data/ships/boat-launch-25.yaml",
    "data/ships/boat-launch-31.yaml",
    "data/ships/boat-yawl-16.yaml",
)

# The thirty-two points by their short names, clockwise from north: the test's own table, so that
# a point said in a line is turned to a bearing without the game's naming of it.
POINTS = (
    "N", "N by E", "NNE", "NE by N", "NE", "NE by E", "ENE", "E by N",
    "E", "E by S", "ESE", "SE by E", "SE", "SE by S", "SSE", "S by E",
    "S", "S by W", "SSW", "SW by S", "SW", "SW by W", "WSW", "W by S",
    "W", "W by N", "WNW", "NW by W", "NW", "NW by N", "NNW", "N by W",
)  # fmt: skip


def _channel_world(ship: str = FRIGATE, **kw):
    """Open water south of the Lizard on the western Channel's chart, the wind north-west."""
    fields = {
        "start_time": datetime(1805, 6, 12, 10, 0),
        "wind_from_deg": 315.0,
        "wind_speed_kn": 14.0,
        "gustiness": 0.0,
        "variability": 0.0,
        "ship_heading_deg": 180.0,
        "region": "channel-west",
        "position": {"lat_deg": 49.60, "lon_deg": -5.40},
    }
    sc = Scenario(**(fields | kw))
    return make_world(7, ship, sc)


# -- 7-810: the land's refusal names the point the water lies on ------------------------------


@pytest.mark.parametrize(
    "lat_min, lon_min, point, cables",
    [
        # the two the carried list names: said "W" and "SE" before, the first word of the point
        (9.75, 1.25, "W by S", 3),
        (6.25, 6.00, "SE by E", 3),
        (9.00, 4.75, "N by E", 4),  # said "N"
        (6.00, 6.00, "SE", 1),  # a point of one word, as it was
    ],
)
def test_truth_7_810_a_place_on_the_land_is_refused_with_the_waters_point_whole(
    lat_min, lon_min, point, cables
):
    """A ship put on the land by the chart is refused with the nearest water she floats in: its
    point of the compass said whole, as typed here from the chart (before, the point's first word
    alone: "W" for W by S, "SE" for SE by E, "N" for N by E). Read by the chart alone: so many
    cables on that point from the place there are three metres of water and more. Measured on
    the western Channel's chart about Falmouth."""
    from freesail.world.geo import Position

    w = _channel_world(ports=["falmouth", "plymouth"])
    where = f"50 {lat_min:05.2f} N 5 {lon_min:05.2f} W"
    e = w.world_order(f'ship: a cutter "Salt Cat" of Britain at {where}, bound for Plymouth', "t")
    assert e.data["result"] == "refused", e.text
    m = re.search(r"the nearest water she floats in is (.+?) of it, (\d+) cables off, at ", e.text)
    assert m is not None, e.text
    assert (m.group(1), int(m.group(2))) == (point, cables), e.text

    place = Position(50.0 + lat_min / 60.0, -(5.0 + lon_min / 60.0))

    def depth_on(name: str) -> float:
        """The most water on that point at the cables said: the line's distance is rounded to a
        cable from a search by half cables, so half a cable either side is read with it."""
        a = math.radians(POINTS.index(name) * 11.25)
        found = []
        for c in (cables - 0.5, cables, cables + 0.5):
            r = c * units.CABLE
            d = w.chart.depth_at(place.advanced(r * math.sin(a), r * math.cos(a)))
            found.append(-1.0 if d is None else d)
        return max(found)

    assert depth_on(point) >= 3.0, (point, depth_on(point))


# -- 7-811: `fire the quarterdeck`, `fire the forecastle` -------------------------------------


def _at_quarters(path: str):
    """At quarters off the Lizard, her guns cast loose, a mark engaged to starboard."""
    w = _channel_world(path, wind_from_deg=270.0, ship_heading_deg=0.0)
    w.run(10)
    w.submit("beat to quarters")
    w.run(5)
    w.submit("cast loose the guns")
    w.run(200)
    w.submit("engage a mark four cables on the starboard beam")
    return w


@pytest.mark.parametrize(
    "path, order, deck, side, n",
    [
        (SEVENTY_FOUR, "fire the quarterdeck", "quarterdeck", "starboard", 7),
        (SEVENTY_FOUR, "fire the forecastle", "forecastle", "starboard", 3),
        (SEVENTY_FOUR, "fire the larboard forecastle", "forecastle", "larboard", 3),
        (SEVENTY_FOUR, "fire the quarterdeck to starboard", "quarterdeck", "starboard", 7),
        (FRIGATE, "fire the quarterdeck", "quarterdeck", "starboard", 5),
        (FRIGATE, "fire the forecastle", "forecastle", "starboard", 1),
    ],
)
def test_truth_7_811_fire_the_quarterdeck_is_its_guns(path, order, deck, side, n):
    """`fire the quarterdeck` and `fire the forecastle` are obeyed as `fire the quarterdeck guns`
    is: the guns told to fire are that deck's broadside guns of the side said (the engaged side
    where none is), read off the ship. Before, each was refused "'the quarterdeck' names no gun
    of hers". The counts are the files' own (the 74: fourteen quarterdeck guns and six on the
    forecastle; the frigate ten and two)."""
    w = _at_quarters(path)
    e = w.submit(order)
    assert e.kind == "guns.fire", e.text
    told = [w.ship.guns[g] for g in e.data["guns"]]
    assert len(told) == n, e.text
    assert {g.deck for g in told} == {deck} and {g.side for g in told} == {side}
    assert {g.place for g in told} == {"broadside"}


def test_truth_7_811_a_ship_with_no_quarterdeck_guns_is_refused_as_before():
    """The brig has no gun on a quarterdeck: the order is refused, in the words it had."""
    w = _at_quarters(BRIG)
    e = w.submit("fire the quarterdeck")
    assert e.kind == "order.rejected" and "names no gun of hers" in e.text, e.text


# -- 7-812: a far man-of-war with no captain yet answers the hail as what she is --------------


def test_truth_7_812_a_far_man_of_war_hailed_does_not_answer_in_ballast():
    """A ship of the line and a frigate put on the sea and given no intent (so no captain yet),
    hailed within trumpet range, answer as King's ships; before, each answered as a merchantman,
    "The Mars of Guernsey, from Guernsey, cruising off The lizard, in ballast." A merchant brig
    beside them answers with her cargo, as she did."""
    w = _channel_world(position={"lat_deg": 49.5, "lon_deg": -5.5}, nation="britain")
    for words in (
        'ship: a ship of the line "Mars" of Britain at 49 30.2 N 5 30 W, cruising off the Lizard',
        'ship: a frigate "Phoebe" of Britain at 49 30.2 N 5 30.2 W, bound for Falmouth',
        'ship: a merchant brig "Anna" of Britain at 49 29.8 N 5 30.2 W, bound for Falmouth',
    ):
        assert w.world_order(words, "t").data["result"] == "done"
    assert w.vessels.find("Mars").brain is None  # no captain yet: the case mended
    said = {}
    for name in ("Mars", "Phoebe", "Anna"):
        said[name] = w.submit(f"hail the {name}: what ship is that?").text
        w.run(3)
        said[name + " cargo"] = w.submit(f"hail the {name}: what cargo?").text
        w.run(3)
    for name in ("Mars", "Phoebe"):
        assert "ballast" not in said[name].lower(), said[name]
        assert f"His Majesty's ship {name}" in said[name], said[name]
        assert "ballast" not in said[name + " cargo"].lower(), said[name + " cargo"]
    assert "The Anna of " in said["Anna"] and "a cargo of" in said["Anna"], said["Anna"]


# -- 7-813: `trim sails` at a game's first tick ------------------------------------------------


def _open_sea(ship: str, heading_deg: float, knots: float, speed_kn: float = 0.0, seed: int = 7):
    """The truths' open sea: the wind north and steady, so a heading is her angle off it."""
    sc = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=heading_deg,
        ship_speed_kn=speed_kn,
    )
    return make_world(seed, ship, sc)


@pytest.mark.parametrize("path", [SEVENTY_FOUR, FRIGATE, BRIG])
def test_truth_7_813_trim_sails_is_taken_at_a_games_first_tick(path):
    """`trim sails` given before the first tick, the wind north at 12 kn and her head east, is
    obeyed: her yards are braced for a wind on the larboard beam, each lower yard's larboard arm
    forward of square by a point and more after the minute's work (before: "There is no wind to
    trim to", the deck having no reading until her first step). In a flat calm it is refused in
    those words still."""
    w = _open_sea(path, 90.0, 12.0)
    e = w.submit("trim sails")
    assert e.kind == "sail.trimmed", e.text
    assert "on the larboard beam" in e.text, e.text
    w.run(120)
    lower = [w.ship.parts[pid] for pid in ("fore.yard", "main.yard")]
    assert len(lower) == 2
    for y in lower:
        # the wind on the larboard beam: both braced round the same way, well off square (a
        # point is 11.25 degrees; measured 40 degrees on the frigate)
        assert abs(math.degrees(y.brace_angle)) > 11.25, (y.id, math.degrees(y.brace_angle))
    assert len({math.copysign(1.0, y.brace_angle) for y in lower}) == 1

    calm = _open_sea(path, 90.0, 0.0)
    e = calm.submit("trim sails")
    assert e.kind == "order.rejected" and "There is no wind to trim to." in e.text, e.text


# -- 7-814: `run out the lower deck guns` is refused as an order of the gun deck ---------------


@pytest.mark.parametrize(
    "order, way",
    [
        ("run out the lower deck guns", "out"),
        ("run out the main deck guns", "out"),
        ("run in the quarterdeck guns", "in"),
    ],
)
def test_truth_7_814_a_decks_guns_run_out_are_refused_in_the_gun_decks_words(order, way):
    """The 74 at quarters: a deck's guns told to run out or in by themselves are refused as the
    gun deck would refuse them, naming the order that is taken, and nothing of the rig is spoken
    of (before: "There is no such part as the lower deck guns in this ship; did you mean the
    lower yards? ('rig out' was understood.)"). The order named is then obeyed; no gun has
    moved for the refusal."""
    w = _at_quarters(SEVENTY_FOUR)
    out_before = sorted(g.id for g in w.ship.guns.values() if g.run_out)
    e = w.submit(order)
    assert e.kind == "order.rejected", e.text
    assert f"say 'run {way} the guns'" in e.text, e.text
    for stray in ("yards", "rig out", "rig in", "no such part"):
        assert stray not in e.text, e.text
    assert sorted(g.id for g in w.ship.guns.values() if g.run_out) == out_before
    assert w.submit(f"run {way} the guns").kind == "guns.run_out"


def test_truth_7_814_a_running_bowsprit_is_run_out_and_in_as_it_was():
    """The bare `run in` and `run out` are still the cutter's running bowsprit's."""
    w = _open_sea("data/ships/cutter.yaml", 90.0, 12.0)
    e = w.submit("run in the bowsprit")
    assert e.kind != "order.rejected", e.text


# -- 7-815 to 7-817: a kept jib at its dire line, with `lie a-try` given -----------------------


def _kept_jib_hour(ship: str, knots: float, seed: int, lie_a_try_at: int, seconds: int):
    """A player's ship close-hauled off Ushant in a rising gale (twelve knots more in the hour,
    the world of `tests/test_captains.py`'s kept jib), `shorten sail` leaving her jib on her,
    then `lie a-try` and `box her off` so many seconds on. Returns the world, the tick of
    `shorten sail`, and for every tick after it whether the jib was set."""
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
    w = make_world(seed, ship, sc)
    runner = w.ship.extra["evolutions"]
    w.submit("set plain sail")
    w.submit("brace sharp up on the starboard tack")
    for limit, then in ((4000, "trim sails"), (600, None)):
        for _ in range(limit):
            if not runner.instances:
                break
            w.tick()
        if then:
            w.submit(then)
    w.run(60)
    start = w.clock.tick
    said = w.submit("shorten sail")
    assert "The jib is left on her" in said.text, said.text
    jib = w.ship.sails["jib"]
    set_at = {}
    for i in range(seconds):
        if i % 60 == 0:
            w.wind.follow(w.wind.direction_from, units.knots_to_ms(knots + 12.0 * i / 3600.0))
        if i == lie_a_try_at:
            w.submit("lie a-try")
        if i == lie_a_try_at + 5:
            w.submit("box her off")
        w.tick()
        set_at[w.clock.tick] = jib.is_set
    return w, start, set_at


@pytest.fixture(scope="module")
def razee_kept_jib():
    return _kept_jib_hour("data/ships/razee-44.yaml", 28.0, 11, 60, 1200)


@pytest.fixture(scope="module")
def brig_kept_jib():
    return _kept_jib_hour(BRIG, 35.0, 7, 900, 1500)


def _after(w, start: int, kind: str | None = None) -> list:
    return [e for e in w.log if e.tick > start and (kind is None or e.kind == kind)]


def _dire_tick(w, start: int) -> int:
    dire = [
        e for e in _after(w, start, "strain.warning") if "it will not stand much more" in e.text
    ]
    assert dire, "the jib never came to its dire line"
    return dire[0].tick


def test_truth_7_815_a_kept_jibs_take_in_does_not_wait_behind_lie_a_try(razee_kept_jib):
    """The razee in 28 kn and rising, seed 11, `lie a-try` given a minute after `shorten sail`
    and waiting its turn behind the topgallants when her kept jib comes to its dire line: the
    hands haul the jib down at once, and it is in within two minutes of that line (measured:
    the line at 215 s after `shorten sail`, the jib down at 290 s, 75 s on; before, the take in
    waited behind `lie a-try` and the jib stood 600 s past the line). She then lies a-try as
    she did (882 s after `shorten sail`; 888 before)."""
    w, start, set_at = razee_kept_jib
    dire = _dire_tick(w, start)
    down = min(t for t, is_set in set_at.items() if t > dire and not is_set)
    assert 30 <= down - dire <= 120, (dire - start, down - start)
    waits = [e for e in _after(w, start, "evolution.waiting") if "'Take in the jib'" in e.text]
    assert not waits, [e.text for e in waits]
    lying = [e for e in _after(w, start, "ship.hove_to") if "Lying a-try" in e.text]
    assert len(lying) == 1 and 780 <= lying[0].tick - start <= 980, [e.tick - start for e in lying]
    assert lying[0].tick > down


def test_truth_7_816_a_kept_jibs_strain_line_does_not_advise_an_order_given(
    razee_kept_jib, brig_kept_jib
):
    """While hands are taking a kept jib in, no line of the log says "take in the jib": the
    strain's lines of it end "the hands are taking it in" (the brig in 35 kn and rising, seed 7,
    `lie a-try` begun when the jib comes to its dire line: two such lines, at the dire line and
    162 s on; before, both ended ": take in the jib."). Before any take in is given the advice
    stands as it was."""
    for w, start, set_at in (razee_kept_jib, brig_kept_jib):
        dire = _dire_tick(w, start)
        down = min(t for t, is_set in set_at.items() if t > dire and not is_set)
        between = [e for e in _after(w, dire, "strain.warning") if e.tick <= down]
        assert not [e.text for e in between if "take in the jib" in e.text]
    w, start, set_at = brig_kept_jib
    dire = _dire_tick(w, start)
    told = [e.text for e in _after(w, dire - 1, "strain.warning") if e.text.startswith("Jib ")]
    assert len(told) >= 2 and all(t.endswith(": the hands are taking it in.") for t in told), told
    before = [e.text for e in _after(w, start, "strain.warning") if e.tick < dire - 1]
    assert any(t.endswith(": take in the jib.") for t in before), before


def test_truth_7_817_a_jib_in_the_gear_is_not_said_to_have_nothing_to_take_in(
    razee_kept_jib, brig_kept_jib
):
    """Once she lies a-try, nothing says "The jib is in the gear; there is nothing to take in."
    of a take in the captain never ordered (before: said at the moment she lay a-try, in both
    of these hours); and the take in the hands gave is not left in the runner's hand."""
    for w, start, _ in (razee_kept_jib, brig_kept_jib):
        assert [e for e in _after(w, start, "ship.hove_to") if "Lying a-try" in e.text]
        stray = [e.text for e in _after(w, start) if "nothing to take in" in e.text]
        assert not stray, stray
        left = [i.evo.id for i in w.ship.extra["evolutions"].instances if i.subject_id == "jib"]
        assert not left, left


# -- 7-828: `ease` and `check` of a sheet said without a side act on the sheet that holds ------


def _hove_to_on_larboard(ship: str, knots: float = 15.0):
    """Close-hauled on the larboard tack under plain sail, trimmed, then hove to fifteen
    minutes."""
    w = _open_sea(ship, 60.0, knots, speed_kn=4.0)
    w.submit("set plain sail")
    w.submit("brace sharp up on the larboard tack")
    for i in range(1200):
        if i >= 400 and i % 120 == 0:
            w.submit("trim sails")
        w.tick()
    w.submit("heave to")
    w.run(900)
    assert [e for e in w.log if e.kind == "ship.hove_to"], ship
    return w


def _sheet_states(w, sail_id: str) -> dict:
    return {
        ln.side: (ln.state.value, round(ln.hauled, 2))
        for ln in w.ship.sheets_of(w.ship.sails[sail_id])
    }


@pytest.mark.parametrize(
    "ship, sail_id, said",
    [
        ("data/ships/cutter.yaml", "fore.staysail", "foresail"),
        ("data/ships/smack.yaml", "fore.staysail", "fore staysail"),
        ("data/ships/topsail-schooner.yaml", "fore.staysail", "fore staysail"),
    ],
)
def test_truth_7_828_a_sheet_eased_hove_to_is_the_weather_sheet_that_holds_the_sail(
    ship, sail_id, said
):
    """Hove to on the larboard tack a fore-and-after's fore staysail is aback on its larboard
    (weather) sheet, hauled hard in and belayed, the starboard sheet let go. `ease the ... sheet`
    said without a side eases the larboard sheet: it is slacker after and the starboard sheet is
    as it was, read off the lines; the sail is aback still and she is hove to still. Before, the
    order was refused "The starboard fore staysail sheet is already eased right off." and nothing
    moved. `check` does the same; and `haul aft` hauls the lee sheet as it did, which is the
    order that draws her."""
    from freesail.core import replay

    hove_to = _hove_to_on_larboard(ship)
    before = _sheet_states(hove_to, sail_id)
    assert before["larboard"] == ("belayed", 1.0) and before["starboard"][0] == "free", before
    for verb in ("ease", "check"):
        w = replay.trial_copy(hove_to)
        e = w.submit(f"{verb} the {said} sheet")
        assert e.kind == "line.eased", e.text
        after = _sheet_states(w, sail_id)
        assert after["larboard"][0] == "belayed" and after["larboard"][1] < 1.0, after
        assert after["starboard"] == before["starboard"], after
        assert w.ship.sails[sail_id].backed
        w.run(60)
        assert "hove_to" in w.ship.extra, ship
    w = replay.trial_copy(hove_to)
    e = w.submit(f"haul aft the {said} sheet")
    assert e.kind == "line.hauled", e.text
    after = _sheet_states(w, sail_id)
    assert after["starboard"] == ("belayed", 1.0), after


def test_truth_7_828_under_way_the_lee_sheet_is_eased_as_it_was():
    """The cutter close-hauled on the larboard tack and trimmed, not hove to: her fore staysail
    is held by its starboard (lee) sheet, and `ease the foresail sheet` eases that one."""
    w = _open_sea("data/ships/cutter.yaml", 60.0, 15.0, speed_kn=4.0)
    w.submit("set plain sail")
    w.submit("brace sharp up on the larboard tack")
    w.run(600)
    w.submit("trim sails")
    w.run(120)
    before = _sheet_states(w, "fore.staysail")
    assert before["starboard"][0] == "belayed" and before["larboard"][0] == "free", before
    e = w.submit("ease the foresail sheet")
    assert e.kind == "line.eased" and "starboard fore staysail sheet" in e.text, e.text
    after = _sheet_states(w, "fore.staysail")
    assert (
        after["starboard"][1] < before["starboard"][1] and after["larboard"] == before["larboard"]
    )


# -- 7-818: getting under way, her yards are braced for the course given ----------------------

MERCHANT_BRIG = "data/ships/merchant-brig.yaml"
CORVETTE = "data/ships/corvette-20.yaml"


def _from_rest(ship: str, lying: float, orders: tuple[str, ...], seconds: int, **kw):
    w = _open_sea(ship, lying, 12.0, **kw)
    for text in orders:
        w.submit(text)
    w.run(seconds)
    return w


def _head(w) -> float:
    return math.degrees(w.ship.dyn.heading) % 360.0


def _off(w, course: float) -> float:
    return abs((_head(w) - course + 180.0) % 360.0 - 180.0)


def _headway_kn(w) -> float:
    return units.ms_to_knots(w.ship.dyn.u)


def _kinds(w, *kinds: str) -> list:
    return [e for e in w.log if e.kind in kinds]


@pytest.mark.parametrize(
    "ship, least_kn, braced_at_once",
    [
        # The trunk at 1,500 s: within two degrees of east at 0.80 kn, every yard square, taken
        # aback twice (638 and 1,417 s). The package's first build, every brace given hands
        # before sail not begun: 2.37 kn, never aback, her bound 1.9. Now the watch's bracing
        # keeps its turn behind her sail (the lead's ruling of 2026-12-04; `Runner._turn_order`):
        # 1.61 kn, never aback; the bound is four fifths of the measure as it was (1.9 of 2.37,
        # 1.3 of 1.61). With her watch of six her fore yard alone is braced as her foresail is
        # set (354 s); the rest wait for hands behind each sail and stand braced at 3,412 s,
        # when her sail is made (her main yard at 3,298 s; on the first build all eight within
        # the minute; on the trunk never).
        (MERCHANT_BRIG, 1.3, ("fore.yard",)),
        # old: 16 degrees off at 1.82 kn; new: on her course at 2.52 kn
        (FRIGATE, 2.0, ("fore.yard", "main.yard")),
        # old: 15 degrees off at 1.90 kn; new: on her course at 2.54 kn
        (CORVETTE, 2.0, ("fore.yard", "main.yard")),
    ],
)
def test_truth_7_818_from_rest_her_yards_are_braced_for_the_course_as_sail_is_made(
    ship, least_kn, braced_at_once
):
    """Lying head to wind at rest, the wind north at 12 kn, `set plain sail` and `steer 090`,
    nothing more. First, what the fault was: from her first square sail's setting she is never
    taken aback on the way to her course (the trunk's merchant brig twice, at 638 and 1,417 s).
    Twenty-five minutes on she is within five degrees of east with headway, her lower yards
    braced round for a wind on the larboard beam (the same way, two to five points from square:
    measured 32 to 37 degrees), braced by the watch from her first square sail's setting and
    said so once. The frigate's and the corvette's watches have both lower yards round by then
    and their sails do not lift after the first five minutes. The merchant brig's six hands
    brace her fore yard as her foresail is set and the rest in their turn behind each sail:
    her fore topsail lifts once as it is set on a yard not yet braced (1,218 s), and with her
    sail made (an hour on) every yard of hers stands braced and nothing has lifted since.
    Before, the yards stood square till `trim sails` was given, and she lay 15 to 16 degrees
    off her course with her sails lifting and aback by turns (the merchant brig on her course
    at 0.8 kn, twice aback)."""
    w = _from_rest(ship, 0.0, ("set plain sail", "steer 090"), 1500)
    first_square = min(
        e.tick for e in _kinds(w, "sail.set") if w.ship.sails[e.subject].cls == "square"
    )
    aback = [e for e in _kinds(w, "ship.aback") if e.tick > first_square]
    assert not aback, [(e.tick, e.text) for e in aback]
    assert _off(w, 90.0) <= 5.0, _head(w)
    assert _headway_kn(w) >= least_kn, _headway_kn(w)
    lower = [math.degrees(w.ship.parts[pid].brace_angle) for pid in braced_at_once]
    assert all(-56.25 <= a <= -22.5 for a in lower), lower
    said = _kinds(w, "helm.brace_for_course")
    assert len(said) == 1 and "braces her yards for the course" in said[0].text, said
    assert said[0].tick == first_square, (said[0].tick, first_square)
    # head to wind at rest her first sail may fill aback as it is set; once her yards are braced
    # (a minute's work, and a margin) her sails do not lift again
    late = [e for e in _kinds(w, "ship.lifting") if e.tick > first_square + 300]
    if braced_at_once == ("fore.yard", "main.yard"):
        assert not late, [(e.tick, e.text) for e in late]
        return
    # the small watch: one sail lifts as it is set on a yard not yet braced, and no more; with
    # her sail made every yard is braced for her course
    topsail_set = next(e.tick for e in _kinds(w, "sail.set") if e.subject == "fore.topsail")
    assert [e.tick - topsail_set for e in late] == [4], [(e.tick, e.text) for e in late]
    w.run(2100)
    assert not [e for e in _kinds(w, "ship.aback", "ship.lifting") if e.tick > topsail_set + 4]
    both = [math.degrees(w.ship.parts[pid].brace_angle) for pid in ("fore.yard", "main.yard")]
    assert all(-56.25 <= a <= -22.5 for a in both), both
    assert _off(w, 90.0) <= 2.0 and _headway_kn(w) > 3.0, (_head(w), _headway_kn(w))


@pytest.mark.parametrize(
    ("ship", "first"),
    [
        (FRIGATE, ("set topsails", "set the jib", "set the spanker", "set the mainsail")),
        (BRIG, ("set topsails", "set the jib")),
    ],
)
def test_truth_7_818_a_ship_under_way_with_her_yards_braced_by_order_is_left_to_her_captain(
    ship, first
):
    """A ship under way whose yards an order has braced is her captain's to trim, as on the
    trunk (the lead's showing; the proof tool's suite `braced` has her log line for line the
    trunk's on five ships). With five knots of way and the wind north at 15 kn: `brace sharp up
    on the starboard tack` given first and alone, then her topsails and jib (the frigate her
    spanker and mainsail too), a quarter of an hour by the wind with way on; then `set plain
    sail` and `steer 225`, the wind on her quarter, for which sharp up is two points and more
    from the course's trim (with the wind abeam and her way the trim is all but sharp up, and
    would show nothing). As the rest of her sail is set the watch braces nothing of itself (no
    line of it), and her lower yards stand sharp up as the order left them."""
    w = _open_sea(ship, 292.5, 15.0, speed_kn=5.0)
    w.submit("brace sharp up on the starboard tack")
    w.run(240)
    for text in first:
        w.submit(text)
    w.run(900)
    assert _headway_kn(w) > 2.0 and w.ship.extra.get("yards_worked")
    n = len(_kinds(w, "sail.set"))
    w.submit("set plain sail")
    w.submit("steer 225")
    w.run(1500)
    assert len(_kinds(w, "sail.set")) - n >= 4  # the rest of her plain sail set since
    assert not _kinds(w, "helm.brace_for_course")
    fore = w.ship.parts["fore.yard"]
    assert abs(math.degrees(fore.brace_angle)) == pytest.approx(
        math.degrees(fore.brace_limit), abs=0.5
    )


@pytest.mark.parametrize(
    "ship, most_off_wind",
    [
        # old: 16 degrees off her course at 1.42 kn, never laying it; new: full and by, her head
        # 91 degrees from the wind at 6.15 kn
        (CORVETTE, 100.0),
        # old: 9 degrees off going astern at 1.08 kn; new: her head 88 degrees off at 6.02 kn
        (BRIG, 100.0),
    ],
)
def test_truth_7_818_from_rest_a_course_she_cannot_lie_is_kept_full_and_by(ship, most_off_wind):
    """Lying 045 at rest, the wind north at 12 kn, `set plain sail` and `steer 060`: a course
    inside six points. She is not steered for it: the helm says, in the words it has for a course
    shaped too near the wind under way, that it lies too near the wind to be laid and she is
    kept full and by on the larboard tack; her yards are braced up for the helm and she sails,
    on the larboard tack with more than four knots of headway twenty-five minutes on. Before,
    she was steered for 060 with her yards square: the corvette 16 degrees off at 1.42 kn, the
    brig going astern."""
    from freesail.ship.parts import HelmMode

    w = _open_sea(ship, 45.0, 12.0)
    w.submit("set plain sail")
    said = w.submit("steer 060")
    assert "lies too near the wind to be laid; she is kept full and by on the larboard tack" in (
        said.text
    ), said.text
    w.run(1500)
    assert w.ship.dyn.helm_mode is HelmMode.FULL_AND_BY
    assert w.ship.dyn.tack == "larboard" and _headway_kn(w) > 4.0, _headway_kn(w)
    assert 55.0 <= _head(w) <= most_off_wind, _head(w)


def test_truth_7_818_under_way_a_helm_order_too_near_the_wind_is_the_helms_as_it_was():
    """The frigate settled close-hauled with way on her: `steer 300`, a point and more inside
    what she lies, is steered as given, as it was (the helm's own order)."""
    from freesail.ship.parts import HelmMode

    w = _open_sea(FRIGATE, 292.5, 15.0, speed_kn=4.0)
    w.submit("set plain sail")
    w.submit("brace sharp up on the starboard tack")
    w.run(900)
    assert _headway_kn(w) > 2.0
    w.submit("steer 300")
    assert w.ship.dyn.helm_mode is HelmMode.HEADING
    assert math.degrees(w.ship.dyn.target_heading) == pytest.approx(300.0)


# -- 7-819: a brace that only waits for hands is not said to be done --------------------------


def test_truth_7_819_a_trim_that_waits_for_hands_says_so_and_braced_is_said_when_braced():
    """The merchant brig's watch of six setting plain sail: `trim sails`, `brace sharp up on the
    larboard tack` and `square the yards` given while every hand is at the foresail are each
    answered as work that waits, naming what the watch is at, and no line says "Braced" or
    "Squared" while her yards stand square (read off the yards). Before: "Braced eight yards to
    the wind, 0° on the starboard bow, ..." at the order, the yards unmoved fifty minutes. When
    the hands are free the same order is answered "Braced ..." as it was (the frigate settled)."""
    w = _open_sea(MERCHANT_BRIG, 0.0, 12.0)
    w.submit("set plain sail")
    w.run(1)
    trim = w.submit("trim sails")
    assert trim.text.startswith("Eight yards to be braced to the wind"), trim.text
    assert "the braces wait for hands: the watch is setting the foresail" in trim.text, trim.text
    w.submit("brace sharp up on the larboard tack")
    w.run(2)
    w.submit("square the yards")
    w.run(2)
    yards = [p for p in w.ship.parts.values() if getattr(p, "is_yard", False)]
    assert yards and all(y.brace_angle == 0.0 for y in yards)
    told = [e.text for e in w.log if e.kind.startswith("yard.") or e.kind == "sail.trimmed"]
    assert any(t.startswith("To be braced up for the larboard tack") for t in told), told
    assert any(t.startswith("The yards to be squared") for t in told), told
    assert not [t for t in told if t.startswith(("Braced", "Squared"))], told

    f = _open_sea(FRIGATE, 292.5, 15.0, speed_kn=4.0)
    f.submit("set plain sail")
    f.submit("brace sharp up on the starboard tack")
    f.run(1800)
    assert not f.ship.extra["evolutions"].instances
    assert f.submit("trim sails").text.startswith("Braced twelve yards to the wind"), f.log[-1].text


# -- 7-820: the work she needs to answer her helm goes before sail not yet begun --------------


def test_truth_7_820_the_braces_are_manned_before_the_next_sail_and_she_wears_for_her_course():
    """The merchant brig lying 045 at rest, `set plain sail` and `steer 270`: a course across the
    wind, held till she has way, then to be worn for. Her watch of six sets the sails one at a
    time; the braces the helm orders, its box off and its wear are given hands before the sails
    not yet begun. Her lower yards are off square within ten minutes of her first sail (before:
    square for 3,176 s, till the last sail was set); she has worn inside half an hour (measured
    1,447 s; before 3,931 s) and is on her course with headway at 1,800 s (before: 166 degrees
    from it, "Steady, full and by")."""
    w = _from_rest(MERCHANT_BRIG, 45.0, ("set plain sail", "steer 270"), 950)
    assert abs(math.degrees(w.ship.parts["fore.yard"].brace_angle)) > 11.25
    w.run(850)
    wore = _kinds(w, "ship.wore")
    assert len(wore) == 1 and 1200 <= wore[0].tick <= 1700, [e.tick for e in wore]
    assert _off(w, 270.0) <= 5.0 and _headway_kn(w) > 2.0, (_head(w), _headway_kn(w))
    # no sail's setting was dropped for it: her nine sails of plain sail are all set in the end
    w.run(2400)
    assert len(_kinds(w, "sail.set")) == 9, [e.text for e in _kinds(w, "sail.set")]


def test_truth_7_820_a_tack_given_while_sail_is_made_is_answered_in_ten_minutes():
    """The merchant brig with four knots of way, `set plain sail` and `brace sharp up on the
    starboard tack`, then `tack ship` five minutes on: the tack waits behind the braces of her
    own yards, which are now manned before the sails not begun, and is answered when its turn
    comes: with 1.7 kn on her she is refused in the tack's own words, "she has not way enough on
    her to stay" (measured 294 s after the order). She is neither left waiting (before: nothing
    in 2,400 s, the fore yard braced at 3,176 s) nor put in stays without way."""
    w = _open_sea(MERCHANT_BRIG, 292.5, 12.0, speed_kn=4.0)
    w.submit("set plain sail")
    w.submit("brace sharp up on the starboard tack")
    w.run(300)
    w.submit("tack ship")
    given = w.clock.tick
    w.run(600)
    answered = [
        e for e in w.log if e.tick > given and e.kind in ("evolution.failed", "ship.tacked")
    ]
    assert len(answered) == 1 and "not way enough on her to stay" in answered[0].text, answered
    assert 120 <= answered[0].tick - given <= 600
    assert not [e for e in w.log if e.tick > given and "Helm's a-lee" in e.text]
    assert w.ship.dyn.tack == "starboard"


# -- 7-821: a course held for a wear is held again if the wear is refused at its turn ---------


def test_truth_7_821_a_wear_refused_at_its_turn_leaves_the_course_held_and_she_is_brought_to_it():
    """The merchant brig lying 045 at rest, `set plain sail` and `steer 270`; the wear for her
    course is ordered when she has way and waits its turn; the wind then falls light (half a
    knot from 420 s) so that when the wear's turn comes she has not the way for it. The wear is
    refused in its own words, the helm says the course is held for her still, and when the wind
    returns (at 2,420 s) the course is given her again: at the end the helm is steering west.
    Before, the course was let go when the wear was ordered: refused, she was left kept full and
    by for good."""
    from freesail.ship.parts import HelmMode

    w = _open_sea(MERCHANT_BRIG, 45.0, 12.0)
    w.submit("set plain sail")
    w.submit("steer 270")
    for i in range(3600):
        if i == 420:
            w.wind.follow(w.wind.direction_from, units.knots_to_ms(0.5))
        if i == 2420:
            w.wind.follow(w.wind.direction_from, units.knots_to_ms(12.0))
        w.tick()
    refused = [
        e for e in _kinds(w, "evolution.failed") if "She has no way on her to wear" in e.text
    ]
    assert len(refused) == 1, [e.text for e in _kinds(w, "evolution.failed")]
    held = _kinds(w, "helm.course_held")
    assert len(held) == 1 and held[0].tick == refused[0].tick, held
    assert "W (270°) is held for her still" in held[0].text, held[0].text
    given = [e for e in _kinds(w, "helm.course_given") if e.tick > held[0].tick]
    assert given, "the course was never given her again"
    assert "course_pending" not in w.ship.extra
    assert w.ship.dyn.helm_mode is HelmMode.HEADING
    assert math.degrees(w.ship.dyn.target_heading) % 360.0 == pytest.approx(270.0)


# -- 7-821 b: a tack of the helm's ordering that misses stays: kept full and by, the course held,
#    and worn round for it -----------------------------------------------------------------------


@pytest.fixture(scope="module")
def sixty_four_by_the_wind():
    """The sixty-four in ten knots by the wind on the starboard tack as her captain's trim leaves
    her: settled as the truths settle her and run till nothing is in hand, then kept full and
    by and trimmed once. Her head 296, 64 degrees from the wind, 2.8 kn: the lie from which she
    will not stay (on the trunk as on this build: missed stays 103 s after the helm goes down)."""
    from tests.test_known_truths import _idle_125, close_hauled_on_starboard

    w = close_hauled_on_starboard(SIXTY_FOUR, knots_=10.0, heading=292.5)
    _idle_125(w, 1800)
    w.submit("keep her full and by")
    w.run(300)
    w.submit("trim sails")
    _idle_125(w, 600)
    w.run(120)
    assert w.ship.dyn.tack == "starboard" and 2.5 < _headway_kn(w) < 3.0
    return w


def test_truth_7_821_b_a_tack_of_the_helms_that_misses_stays_leaves_her_by_the_wind_and_worn_for_it(
    sixty_four_by_the_wind,
):
    """The package's eleventh fault (the owner's word of 2026-12-04). `steer 070` to the helm,
    across the wind's eye: "she is put about for it", and she misses stays. Before (the trunk and
    this build alike, measured from this lie): the helm steered her old head by compass with her
    yards left square, her course let go; she lay aback and lifting by turns (aback at 164 and 668
    s) and twenty-five minutes on made 1.2 kn on her old tack. Now, at "she fell off on the
    starboard tack" (155 s): she is kept full and by on that tack, the helm bracing her up for
    it; ENE is held for her and said; aback once as she falls off; when she has had headway a
    minute she is worn round for it (the wear given at 508 s, "Wore ship" at 979 s) and never
    put about again; twenty minutes on she is on ENE with three knots and a half."""
    from freesail.core import replay
    from freesail.ship.parts import HelmMode

    w = replay.trial_copy(sixty_four_by_the_wind)
    t0, n = w.clock.tick, len(w.log)
    reply = w.submit("steer 070")
    assert "ENE (70°) lies across the wind's eye from her head; she is put about for it" in (
        reply.text
    ), reply.text
    w.run(200)
    since = w.log[n:]
    missed = [e.tick - t0 for e in since if e.kind == "ship.missed_stays"]
    fell = [e.tick - t0 for e in since if e.kind == "ship.fell_off"]
    assert missed == [103] and fell == [155], (missed, fell)
    held = [e for e in since if e.kind == "helm.course_held"]
    assert [(e.tick - t0, e.text) for e in held] == [
        (
            155,
            "She is kept full and by on the starboard tack; ENE (70°) is held for her still, "
            "and she is worn round for it when she has the way.",
        )
    ]
    assert w.ship.dyn.helm_mode is HelmMode.FULL_AND_BY
    assert w.ship.extra["course_pending"]["course_deg"] == pytest.approx(70.0)
    assert [e for e in since if e.kind == "helm.brace_up" and e.tick - t0 == 155]
    w.run(1300)
    since = w.log[n:]
    assert sum("Ready about" in e.text for e in since) == 1  # never put about a second time
    assert not [e for e in since if e.kind in ("ship.tacked", "ship.lifting")]
    assert [e.tick - t0 for e in since if e.kind == "ship.aback"] == [164]
    given = [e for e in since if e.kind == "helm.course_given"]
    assert len(given) == 1 and "is worn round for it" in given[0].text, [e.text for e in given]
    assert 450 <= given[0].tick - t0 <= 570, given[0].tick - t0  # 508 s
    wore = [e.tick - t0 for e in since if e.kind == "ship.wore"]
    assert len(wore) == 1 and 920 <= wore[0] <= 1040, wore  # 979 s
    assert "course_pending" not in w.ship.extra
    assert w.ship.dyn.tack == "larboard" and _off(w, 70.0) <= 2.0 and _headway_kn(w) > 3.0, (
        _head(w),
        _headway_kn(w),
    )


def test_truth_7_821_b_a_failed_tacks_line_names_the_tack_she_lies_on():
    """A reader's finding and the lead's ruling of 2026-12-04, the word mended. The convoy of
    six under the game's captain: the commodore's brig is put about by her helm from 2.3 kn at
    4,621 s, misses stays at 4,710 s with her head twelve degrees from the wind on the larboard
    tack, gathers sternway, comes through the wind stern first and falls off on the starboard
    tack (the wind 35 degrees on her starboard bow at 4,763 s). The line said then names the
    tack she lies on: "Squared the yards; she fell off on the starboard tack, to try again or
    to wear." Before: "on the larboard tack", the tack she was put about from."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario("data/scenarios/convoy-six.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    at_the_miss, fell = None, None
    for _ in range(5400):
        w.tick()
        now = [e for e in w.log[-8:] if e.tick == w.clock.tick]
        if at_the_miss is None and any(e.kind == "ship.missed_stays" for e in now):
            at_the_miss = w.ship.dyn.tack
        fell = next((e for e in now if e.kind == "ship.fell_off"), None)
        if fell is not None:
            break
    assert fell is not None and at_the_miss is not None, "no tack of hers failed"
    lies = w.ship.dyn.tack
    # the case found: she came through the wind, and lies on the other tack
    assert lies != at_the_miss, (lies, at_the_miss)
    assert f"she fell off on the {lies} tack" in fell.text, (fell.text, lies)


def test_truth_7_821_b_the_players_own_tack_that_misses_stays_is_left_as_it_was(
    sixty_four_by_the_wind,
):
    """The player's own `tack ship` from the same lie carries no course: she misses stays as she
    did, and nothing is held for her and nothing of the helm's is changed (the helm steers her
    old head, as on the trunk; what a captain does next is the captain's)."""
    from freesail.core import replay
    from freesail.ship.parts import HelmMode

    w = replay.trial_copy(sixty_four_by_the_wind)
    t0, n = w.clock.tick, len(w.log)
    w.submit("tack ship")
    w.run(300)
    since = w.log[n:]
    assert [e.tick - t0 for e in since if e.kind == "ship.missed_stays"] == [103]
    assert not [e for e in since if e.kind in ("helm.course_held", "helm.course_given")]
    assert "course_pending" not in w.ship.extra
    assert w.ship.dyn.helm_mode is HelmMode.HEADING


# -- 7-820 b: the helm does not take her across the wind's eye while her sail is still making --


@pytest.mark.parametrize(("ship", "tacked_by"), [(FRIGATE, 1450)])
def test_truth_7_820_b_the_helm_does_not_put_her_about_for_a_course_while_sail_is_making(
    ship, tacked_by
):
    """The lead's ruling of 2026-12-04: braced for her course a ship has the helm's two knots
    five minutes after `set plain sail`, and the helm, judging a course across the wind's eye,
    put her about with her topsails still going up; she missed stays. With five knots of way,
    the wind north at 12 kn, lying west: `set plain sail`, and five minutes on `steer 080`,
    across the eye, with three knots on her and five of her sails still making. She is kept
    full and by on her tack and told why; nothing is ordered of the hands for the course while
    a sail of hers is still to be set; the course is given her on the tick her last sail is
    set, she is put about then, and tacked on to her course without missing stays (the
    frigate at 1,364 s; the brig is the truth below). Before: "she is put about for it" at
    the order."""
    w = _open_sea(ship, 270.0, 12.0, speed_kn=5.0)
    w.submit("set plain sail")
    w.run(300)
    runner = w.ship.extra["evolutions"]
    assert _headway_kn(w) > 2.0  # way enough to stay, by the helm's old judgement
    assert sum(1 for i in runner.instances if i.evo.verb == "set") == 5
    reply = w.submit("steer 080")
    assert (
        "E by N (80°) lies across the wind's eye from her head, and her sail is still making; "
        "she is kept full and by on the starboard tack until it is set and she has the way, "
        "then put about for it, or worn if she has not the way to stay."
    ) in reply.text, reply.text
    assert not [i for i in runner.instances if i.evo.id in ("tack", "wear")]
    given = None
    for _ in range(1500):
        w.tick()
        making = [i for i in runner.instances if i.evo.verb == "set"]
        going = [i for i in runner.instances if i.evo.id in ("tack", "wear")]
        assert not (making and going), "put about with sail still making"
        if going and given is None:
            given = w.clock.tick
    last_set = max(e.tick for e in _kinds(w, "sail.set"))
    assert given is not None and last_set <= given <= last_set + 1, (last_set, given)
    assert not _kinds(w, "ship.missed_stays", "ship.aback")
    tacked = _kinds(w, "ship.tacked")
    assert len(tacked) == 1 and tacked[0].tick <= tacked_by, [e.tick for e in tacked]
    assert _off(w, 80.0) <= 2.0 and _headway_kn(w) > 3.0, (_head(w), _headway_kn(w))


def test_truth_7_820_b_a_brig_whose_watch_is_still_bracing_her_falls_off_and_is_worn():
    """Declared and not mended (the lead's ruling 4 of 2026-12-04, measured). The brig, the
    orders of the truth above. She is held at the order as the frigate is. But her watch's
    bracing for the course, begun as her mainsail was set (173 s), keeps its turn behind her
    sail under the narrowed order of work, and her main yard is still coming round (10 degrees
    from square at 310 s, 51 at 350). Kept full and by with a yard unbraced, her helm keeps
    her away; her head falls from 270 to 260 degrees; at 339 s the course lies by the stern,
    and by the hold's own rule (a course by the stern is not held for sail) it is given her:
    "she is worn round for it". All hands wear her, the setting of four of her sails belayed
    (474 s); she has worn at 875 s and is on her course with 4.9 kn at the half hour, never
    aback, no stays missed. The trunk put her about at the order with her sail going up and
    she missed stays (370 s; 2.0 kn on her old tack at the half hour). The package's first
    build, every brace given hands before sail not begun, had her yards round by 276 s, held
    her, and tacked her at 1,441 s."""
    w = _open_sea(BRIG, 270.0, 12.0, speed_kn=5.0)
    w.submit("set plain sail")
    w.run(300)
    reply = w.submit("steer 080")
    assert "her sail is still making; she is kept full and by on the starboard tack" in reply.text
    w.run(1500)
    given = _kinds(w, "helm.course_given")
    assert len(given) == 1 and "by the stern; she is worn round for it" in given[0].text, [
        e.text for e in given
    ]
    assert 320 <= given[0].tick <= 360, given[0].tick  # measured 339 s
    belayed = [e.text for e in _kinds(w, "evolution.belayed") if e.tick >= given[0].tick]
    assert len(belayed) == 4 and all(t.startswith("Belayed setting the ") for t in belayed), belayed
    wore = [e.tick for e in _kinds(w, "ship.wore")]
    assert len(wore) == 1 and 775 <= wore[0] <= 975, wore  # measured 875 s
    assert not _kinds(w, "ship.missed_stays", "ship.aback", "ship.tacked")
    assert _off(w, 80.0) <= 2.0 and _headway_kn(w) > 3.0, (_head(w), _headway_kn(w))


def test_truth_7_820_b_a_course_held_for_her_sail_is_not_given_while_a_wreck_is_cleared():
    """The lead's ruling of 2026-12-04 on a reader's finding. Package 126's cruising brig under
    the game's captain, his course north across the wind held for her sail at five minutes; at
    ten her main topmast is carried away and `clear away the wreck of the main topmast` is
    given. The last of her sail's setting ends with the spar (the main topgallant's, 743 s):
    a setting that failed is not sail made, and the helm does not of its own judgement call all
    hands to put her about while the wreck is being cleared. The course is given on the tick
    the wreck is cleared (measured: the clearing begun at 743 s, cleared at 3,845 s, put about
    that tick, tacked at 4,036 s). Before: put about at 743 s, the tick the clearing began,
    "Belayed clearing away the wreck of the main topmast: all hands about ship"; tacked 919 s.
    A course the helm holds for want of way, as before the package, is given as it was."""
    from tests.test_mends_126 import _clearing, _wrecked_cruising

    w, _, ship, runner, _ = _wrecked_cruising(keep_waiting=True)
    assert ship.extra["course_pending"]["for_sail"]
    n = len(w.log)
    assert w.submit("clear away the wreck of the main topmast").kind == "order.accepted"
    cleared = None
    for _ in range(3600):
        w.tick()
        going = [i.evo.id for i in runner.instances if i.evo.id in ("tack", "wear")]
        if _clearing(w) is None:
            cleared = w.clock.tick
            break
        assert not going, (w.clock.tick, going)
    # the clearing's own time, measured 3,845 s (JUDGEMENT: two and a half minutes either way)
    assert cleared is not None and 3695 <= cleared <= 3995, cleared
    assert [e.tick for e in w.log[n:] if e.kind == "helm.course_given"] == [cleared]
    assert not [e.text for e in w.log[n:] if e.kind == "evolution.belayed" and "wreck" in e.text]
    w.run(300)
    tacked = [e.tick - cleared for e in w.log[n:] if e.kind == "ship.tacked"]
    assert len(tacked) == 1 and 120 <= tacked[0] <= 300, tacked  # measured 191 s


def test_truth_7_820_b_a_course_by_the_stern_and_the_players_own_tack_are_not_held_for_sail():
    """What the rule above leaves alone. A course that lies by the stern is worn for with her
    sail still making, as it was: the frigate lying west with five knots, `set plain sail`, five
    minutes on `steer 100`: "she is worn round for it", the wear in the runner's hands at once.
    And the player's own `tack ship`, given the same five minutes into her sail, is taken as an
    order of the player's: it is in the runner's hands, and nothing is said of her sail."""
    w = _open_sea(FRIGATE, 270.0, 12.0, speed_kn=5.0)
    w.submit("set plain sail")
    w.run(300)
    reply = w.submit("steer 100")
    assert "she is worn round for it" in reply.text and "still making" not in reply.text
    assert [i.evo.id for i in w.ship.extra["evolutions"].instances if i.evo.id == "wear"]

    w = _open_sea(FRIGATE, 270.0, 12.0, speed_kn=5.0)
    w.submit("set plain sail")
    w.run(300)
    reply = w.submit("tack ship")
    assert reply.kind != "order.rejected" and "still making" not in reply.text, reply.text
    assert [i.evo.id for i in w.ship.extra["evolutions"].instances if i.evo.id == "tack"]


def test_truth_7_820_b_a_vessel_of_one_mast_is_not_held_for_her_square_topsail():
    """The rule's one narrowing, by measure (`scripts.sail_still_making`): a cutter stays under
    her mainsail and head sails, and held for a square topsail still going up she stood on from
    her station and her captain took her aback wearing her by the helm (the first action's
    cutter fired no gun in her hour where the trunk's fired 39). So with her mainsail, fore
    staysail and jib set, over four knots on her and her topsail alone still making (seven and
    a half minutes after `set plain sail`, lying west, the wind north at 12 kn), `steer 080` is
    answered as it was before the package: "she is put about for it", the tack in the runner's
    hands at once, her topsail's setting belayed for it as a tack always has; she tacks on to
    her course without missing stays (618 s) and her topsail is set after (813 s). A schooner,
    two masts, with her fore topsail and topgallant still making at the same minute, is held
    as the rule above holds a ship: her fore topsail is sail she stays under (held for it she
    tacked in package 126's cruise with a minute and a half pressed aback in the hour; not
    held, she was taken aback five times, nearly nine)."""
    w = _open_sea("data/ships/cutter.yaml", 270.0, 12.0, speed_kn=5.0)
    w.submit("set plain sail")
    w.run(450)
    runner = w.ship.extra["evolutions"]
    assert [i.subject_id for i in runner.instances if i.evo.verb == "set"] == ["topsail"]
    assert {"main.sail", "fore.staysail", "jib"} <= {
        s.id for s in w.ship.sails.values() if s.is_set
    }
    assert _headway_kn(w) > 4.0, _headway_kn(w)  # 4.29 kn
    reply = w.submit("steer 080")
    assert "she is put about for it" in reply.text and "still making" not in reply.text
    assert [i.evo.id for i in runner.instances if i.evo.id == "tack"]
    w.run(450)
    after = [e for e in _kinds(w, "ship.missed_stays", "ship.aback") if e.tick > 450]
    assert not after, [(e.tick, e.text) for e in after]
    tacked = _kinds(w, "ship.tacked")
    assert len(tacked) == 1 and 608 <= tacked[0].tick <= 628, [e.tick for e in tacked]  # 618
    topsail = [e.tick for e in _kinds(w, "sail.set") if e.text == "Set the topsail."]
    assert topsail and tacked[0].tick < topsail[0] <= 823, topsail  # 813
    assert _off(w, 80.0) <= 2.0 and _headway_kn(w) > 3.0, (_head(w), _headway_kn(w))

    w = _open_sea("data/ships/topsail-schooner.yaml", 270.0, 12.0, speed_kn=5.0)
    w.submit("set plain sail")
    w.run(450)
    runner = w.ship.extra["evolutions"]
    assert [i.subject_id for i in runner.instances if i.evo.verb == "set"] == [
        "fore.topsail",
        "fore.topgallant",
    ]
    reply = w.submit("steer 080")
    assert "and her sail is still making; she is kept full and by" in reply.text, reply.text
    assert not [i for i in runner.instances if i.evo.id in ("tack", "wear")]


def test_truth_7_821_b_a_ship_brought_to_while_the_helms_tack_fails_is_left_to_that_order(
    sixty_four_by_the_wind,
):
    """Found by the kept-jib hour of the razee under the game's captain, who brought her to as
    her tack for his course was missing stays: the helm's `keep her full and by` at the fall
    off was refused in the middle of a tick ("She is hove to; fill away before giving her a
    course.") and the refusal stopped the game. A ship hove to or heaving to is given no course
    by the helm, so the mend leaves her to the order that has her: `heave to` given seven
    seconds after "Missed stays" waits for the tack, as it did; at the fall off nothing is
    held for her and nothing said of a wear; the heave-to begins that second and she is hove
    to (505 s after `steer 070`)."""
    from freesail.core import replay

    w = replay.trial_copy(sixty_four_by_the_wind)
    t0 = w.clock.tick
    assert "she is put about for it" in w.submit("steer 070").text
    w.run(110)
    assert [e.tick - t0 for e in _kinds(w, "ship.missed_stays")] == [103]
    assert w.submit("heave to").kind == "order.accepted"
    runner = w.ship.extra["evolutions"]
    heave = next(i for i in runner.instances if i.evo.id == "heave_to")
    assert heave.waiting
    w.run(60)  # the fall off at +155: it raised here before the mend
    assert [e.tick - t0 for e in _kinds(w, "ship.fell_off")] == [155]
    assert not heave.waiting and "course_pending" not in w.ship.extra
    w.run(600)
    assert not _kinds(w, "helm.course_held", "helm.course_given", "ship.wore")
    hove = [e.tick - t0 for e in _kinds(w, "ship.hove_to")]
    assert len(hove) == 1 and 495 <= hove[0] <= 515, hove  # 505
    assert "hove_to" in w.ship.extra


def test_truth_7_820_b_and_7_821_b_a_lugger_is_neither_held_for_her_sail_nor_worn_after_a_miss():
    """A lugger is out of both rules, by measure (`scripts.sail_still_making`,
    `navigation.course_tack_missed`): she goes about, and round by the stern, by dipping her
    lugs, which is her captain's order and none of the helm's. Held for her mizen in package
    126's cruise she would not keep full and by without it, fell off five points, was gybed by
    the helm with her lugs against their masts and lay taken aback three times, five minutes
    pressed aback in the hour, where the trunk's stood on with her way. So she is as she was
    before the package. Her main topsail alone still making (five minutes after `set plain
    sail`, lying west, the wind north at 12 kn, 5.0 kn on her), `steer 072` across the eye:
    "she is put about for it" at the order, and she tacks on to her course (524 s). And in 25
    kn, put about by the helm for the same course two minutes into her sail, she misses stays
    (661 s) and falls off (729 s): nothing is held for her and nothing said of a wear; she
    stands on on her old tack with her way, as on the trunk."""
    lugger = "data/ships/lugger.yaml"
    w = _open_sea(lugger, 270.0, 12.0, speed_kn=5.0)
    w.submit("set plain sail")
    w.run(300)
    runner = w.ship.extra["evolutions"]
    assert [i.subject_id for i in runner.instances if i.evo.verb == "set"] == ["main.topsail"]
    reply = w.submit("steer 072")
    assert "she is put about for it" in reply.text and "still making" not in reply.text
    assert [i.evo.id for i in runner.instances if i.evo.id == "tack"]
    w.run(300)
    assert not _kinds(w, "ship.missed_stays")
    tacked = _kinds(w, "ship.tacked")
    assert len(tacked) == 1 and 514 <= tacked[0].tick <= 534, [e.tick for e in tacked]  # 524
    assert _off(w, 72.0) <= 2.0, _head(w)

    w = _open_sea(lugger, 270.0, 25.0, speed_kn=5.0)
    w.submit("set plain sail")
    w.run(120)
    reply = w.submit("steer 072")
    assert "she is put about for it" in reply.text, reply.text
    w.run(1200)
    assert [e.tick for e in _kinds(w, "ship.missed_stays")] == [661]
    assert [e.tick for e in _kinds(w, "ship.fell_off")] == [729]
    assert not _kinds(w, "helm.course_held", "helm.course_given", "ship.wore", "ship.tacked")
    assert not _kinds(w, "sail.across_the_stern")
    assert "course_pending" not in w.ship.extra
    assert w.ship.dyn.tack == "starboard" and _headway_kn(w) > 5.0, (_head(w), _headway_kn(w))


# -- 7-822: from rest a fore-and-after's sail is made in the order her course wants -----------


def _gusty_from_rest(ship: str, seed: int):
    sc = Scenario(wind_from_deg=3.0, wind_speed_kn=12.0, ship_heading_deg=292.0, ship_speed_kn=0.0)
    w = make_world(seed, ship, sc)
    w.submit("set plain sail")
    w.submit("steer south")
    reached = None
    for _ in range(900):
        w.tick()
        if reached is None and _off(w, 180.0) <= 10.0:
            reached = w.clock.tick
    return w, reached


@pytest.mark.parametrize(
    "ship, seed",
    [
        ("data/ships/topsail-schooner.yaml", 2),
        ("data/ships/topsail-schooner.yaml", 6),
        ("data/ships/privateer-schooner.yaml", 2),
        ("data/ships/privateer-schooner.yaml", 6),
    ],
)
def test_truth_7_822_the_schooner_from_rest_has_her_head_sails_before_her_topsail_and_bears_away(
    ship, seed
):
    """A schooner at rest lying 292, the wind three degrees east of north at 12 kn with the
    default gusts, `set plain sail` and `steer south`: she must pay off eight points for her
    course, so the watch sets her fore staysail and jib as soon as the sail it was at is set
    (both before her topsail), and she is within a point of south inside ten minutes (measured
    474 s at seed 2 and 492 s at seed 6). Before, in these two seeds, her staysail and jib came
    last (660 and 683 s), she rounded up under her foresail and mainsail and never bore away:
    324 and 317 degrees at 0.7 kn after 1,500 s."""
    w, reached = _gusty_from_rest(ship, seed)
    assert reached is not None and reached <= 600, reached
    set_at = {e.text: e.tick for e in _kinds(w, "sail.set")}
    assert set_at["Set the fore staysail."] < 400 and set_at["Set the jib."] < 400, set_at
    # at 900 s, in the gusts: measured 15 degrees off and 3.7 kn at seed 2
    assert _off(w, 180.0) <= 20.0 and _headway_kn(w) > 2.0, (_head(w), _headway_kn(w))


@pytest.mark.parametrize(
    "ship, first",
    [
        ("data/ships/cutter.yaml", "Set the mainsail."),
        ("data/ships/smack.yaml", "Set the mainsail."),
    ],
)
def test_truth_7_822_coming_up_to_her_course_from_rest_her_sail_is_made_as_it_was(ship, first):
    """The cutter and the smack at rest with the wind abeam (lying east, the wind north), given
    `set plain sail` and `steer 060`, a course to windward of her head: she has no need to pay
    off, her mainsail is set first as it was, nothing is kept off her, and she comes up to her
    course with way on her."""
    w = _from_rest(ship, 90.0, ("set plain sail", "steer 060"), 900)
    sets = [e.text for e in _kinds(w, "sail.set")]
    assert sets[0] == first, sets
    assert not [e for e in w.log if "kept off her" in e.text]
    assert _headway_kn(w) > 2.0 and 55.0 <= _head(w) <= 90.0, (_head(w), _headway_kn(w))


def test_truth_7_822_a_course_to_leeward_given_first_keeps_the_mainsail_off_her_till_she_pays_off():
    """The cutter at rest lying 292, the wind north: `steer 180` and then `set plain sail`. Her
    foresail and jib are set first and her mainsail is kept off her, said once at the order,
    until she has paid off; she is within a point of south with way on her inside five minutes
    (measured 99 s; with the mainsail first, as it was, 412 s)."""
    w = _open_sea("data/ships/cutter.yaml", 292.0, 12.0)
    w.submit("steer 180")
    w.submit("set plain sail")
    reached = None
    for i in range(600):
        if i == 2:
            said = [e for e in w.log if "The mainsail is kept off her till she has paid" in e.text]
            assert len(said) == 1, [e.text for e in w.log]
        w.tick()
        if reached is None and _off(w, 180.0) <= 11.25 and _headway_kn(w) > 1.0:
            reached = w.clock.tick
    assert reached is not None and reached <= 300, reached
    sets = [e.text for e in _kinds(w, "sail.set")]
    assert sets.index("Set the mainsail.") > sets.index("Set the jib."), sets
    assert len([e for e in w.log if "kept off her" in e.text]) == 1


# -- 7-823 to 7-826: `heave to` given before she has the sail to lie to under -----------------


def _lying(w) -> float:
    """Degrees between her head and the wind (the wind is from the north)."""
    return abs((_head(w) + 180.0) % 360.0 - 180.0)


def _heave_to_while_making_sail(ship: str, knots: float, after_fore_topsail: int | None = None):
    """`set plain sail` with four knots of way, close-hauled on the starboard tack; `heave to` ten
    minutes on, or so many seconds after her fore topsail is set. Returns the world and the tick
    of the order."""
    w = _open_sea(ship, 292.5, knots, speed_kn=4.0)
    w.submit("set plain sail")
    if after_fore_topsail is None:
        w.run(600)
    else:
        for _ in range(4000):
            w.tick()
            if any(e.kind == "sail.set" and e.subject == "fore.topsail" for e in w.log[-6:]):
                break
        w.run(after_fore_topsail)
    given = w.clock.tick
    w.submit("heave to")
    return w, given


@pytest.mark.parametrize("knots, way_most", [(15.0, 1.9), (30.0, 3.2)])
def test_truth_7_823_heave_to_waits_for_the_main_topsail_going_up_and_lays_it_to_the_mast(
    knots, way_most
):
    """The corvette, `heave to` given ten minutes after `set plain sail`, her fore topsail set
    and her main topsail still being set: the order waits for it (said in the log), and she is
    hove to with her main topsail to the mast, read off her yards (the main topsail yard braced
    the opposite way to the fore), her head 55 to 68 degrees from the wind and her headway
    under two knots in 15 kn, three and a quarter in 30 (measured 61 degrees; 1.3 and 2.6 kn).
    Before: the fore topsail was laid aback alone; in 30 kn she failed to heave to and ended
    133 degrees off at 6.4 kn, and in 15 kn was called hove to forereaching at 2.9 kn."""
    w, given = _heave_to_while_making_sail(CORVETTE, knots)
    assert "main.topsail" not in [s.id for s in w.ship.sails.values() if s.is_set]
    w.run(900)
    waited = [e for e in w.log if e.tick > given and e.kind == "evolution.waiting"]
    assert any("'Heave to' will follow 'set the main topsail'" in e.text for e in waited), waited
    hove = [e for e in w.log if e.tick > given and e.kind == "ship.hove_to"]
    assert len(hove) == 1 and "main topsail to the mast" in hove[0].text, [e.text for e in hove]
    assert not [e for e in w.log if e.tick > given and e.kind == "evolution.failed"]
    main = w.ship.parts["main.topsail.yard"].brace_angle
    fore = w.ship.parts["fore.topsail.yard"].brace_angle
    assert main * fore < 0.0 and w.ship.sails["main.topsail"].is_set, (main, fore)
    assert 55.0 <= _lying(w) <= 68.0, _lying(w)
    assert -0.5 <= _headway_kn(w) <= way_most, _headway_kn(w)


def test_truth_7_824_with_the_fore_topsail_to_the_mast_and_nothing_abaft_the_spanker_is_kept():
    """The brig settled under plain sail in 15 kn, her main topsail and main topgallant then taken
    in by order, and `heave to`: the fore topsail is laid to the mast, and with no square sail to
    keep full abaft it her spanker is kept set, its sheet eased, and said so; she lies hove to
    60 to 72 degrees from the wind with under two and a half knots of headway (measured 66
    degrees, 2.0 kn). Before, the spanker was brailed up and she fell off before the wind: the
    heave-to failed and she ended 177 degrees off at 3.8 kn."""
    w = _open_sea(BRIG, 292.5, 15.0, speed_kn=4.0)
    w.submit("set plain sail")
    w.submit("brace sharp up on the starboard tack")
    for i in range(1200):
        if i >= 400 and i % 120 == 0:
            w.submit("trim sails")
        w.tick()
    w.submit("take in the main topsail")
    w.submit("take in the main topgallant")
    w.run(600)
    given = w.clock.tick
    w.submit("heave to")
    w.run(900)
    steps = [e.text for e in w.log if e.tick > given and e.kind == "evolution.step"]
    assert any("eased off the spanker sheet" in t for t in steps), steps
    assert not any("brailed up the spanker" in t for t in steps), steps
    assert w.ship.sails["main.spanker"].is_set
    hove = [e for e in w.log if e.tick > given and e.kind == "ship.hove_to"]
    assert len(hove) == 1 and "fore topsail to the mast" in hove[0].text, [e.text for e in hove]
    assert 60.0 <= _lying(w) <= 72.0 and -0.5 <= _headway_kn(w) <= 2.5, (_lying(w), _headway_kn(w))


def test_truth_7_825_heaving_to_stops_the_sail_not_yet_begun_that_she_does_not_lie_to_under():
    """The merchant brig, `heave to` given half a minute after her fore topsail is set, in 30 kn:
    her topgallants, not yet begun, are belayed and said so, and are never set; her main topsail,
    her staysail, her jib and her spanker, which she lies to under, go on being set, the
    heave-to waiting for them (said); and she is hove to, main topsail to the mast, about
    half an hour after the order (measured 1,836 s; 1,541 s on the package's first build, whose
    braces went before her fore topsail, so that it was set 320 s later and the order with it:
    from `set plain sail` 3,543 s now and 3,568 then), 55 to 70 degrees from the wind. Before, the
    fore topsail alone was laid aback, her only sail, and she failed to heave to six times of
    six, ending before the wind; plain sail went on being set over her."""
    w, given = _heave_to_while_making_sail(MERCHANT_BRIG, 30.0, after_fore_topsail=30)
    w.run(2100)
    belayed = [e.text for e in w.log if e.tick > given and e.kind == "work.belayed"]
    assert belayed and belayed[0].startswith(
        "Belayed setting the fore topgallant and the main topgallant: she is to heave to"
    ), belayed
    set_after = {e.subject for e in w.log if e.tick > given and e.kind == "sail.set"}
    assert {"main.topsail", "jib", "main.spanker"} <= set_after, set_after
    assert not {"fore.topgallant", "main.topgallant"} & set_after, set_after
    assert not w.ship.sails["fore.topgallant"].is_set
    hove = [e for e in w.log if e.tick > given and e.kind == "ship.hove_to"]
    assert len(hove) == 1 and "main topsail to the mast" in hove[0].text, [e.text for e in hove]
    # the band keeps its width and moves with the measure (1,200 to 1,800 about 1,541 before)
    assert 1500 <= hove[0].tick - given <= 2100, hove[0].tick - given
    assert not [e for e in w.log if e.tick > given and e.kind == "evolution.failed"]
    assert 55.0 <= _lying(w) <= 70.0, _lying(w)


@pytest.mark.parametrize("ship", [MERCHANT_BRIG, BRIG, FRIGATE])
def test_truth_7_826_one_topsail_forward_and_no_after_sail_is_refused_naming_what_serves(ship):
    """Her fore topsail and her jib set and nothing else, and no sail going up: `heave to` is
    refused, naming the sails that would serve, and nothing of her is touched (her fore topsail
    yard as it was, the helm as it was). Before, the fore topsail was laid aback with nothing
    abaft it to keep full."""
    w = _open_sea(ship, 292.5, 15.0, speed_kn=4.0)
    w.submit("set the fore topsail")
    w.submit("set the jib")
    w.run(1200)
    assert not w.ship.extra["evolutions"].instances
    yard = w.ship.parts["fore.topsail.yard"].brace_angle
    e = w.submit("heave to")
    assert e.kind == "order.rejected", e.text
    assert e.text.endswith(
        "She has no after sail set to lie to with the fore topsail to the mast: set the main "
        "topsail or the spanker first."
    ), e.text
    w.run(5)
    assert w.ship.parts["fore.topsail.yard"].brace_angle == yard
    assert "hove_to" not in w.ship.extra and not w.ship.extra["evolutions"].instances


# -- 7-825 b: `lie a-try` stops the sail not yet begun that she does not lie a-try under -------


def test_truth_7_825_b_lying_a_try_stops_the_sail_not_begun_that_she_does_not_lie_under():
    """Heaving to's rule carried to `lie a-try`, and to it alone (the lead's ruling of
    2026-12-04): the bilander under the game's captain in a gale had her jib and her fore
    topmast staysail, ordered with her plain sail two hours before, set in 35 kn after his `lie
    a-try`, and both blew out. The brig in 30 kn with four knots of way, `set plain sail`, four
    minutes on `lie a-try`: her watch is at the foresail, the fore topsail and the spanker; the
    main topsail and both topgallants wait. The topgallants' setting is belayed and said, and
    they are never set; the main topsail, which she lies under, is left to be set, and the three
    the hands are at are finished (the main topsail set before the spanker now, the hands coming
    free of the fore topsail first; after it on the package's first build)."""
    from freesail.ship.parts import SailState

    w = _open_sea(BRIG, 292.5, 30.0, speed_kn=4.0)
    w.submit("set plain sail")
    w.run(240)
    runner = w.ship.extra["evolutions"]
    sets = [i for i in runner.instances if i.evo.verb == "set"]
    assert {i.subject_id for i in sets if i.waiting} == {
        "main.topsail",
        "fore.topgallant",
        "main.topgallant",
    }
    n = len(w.log)
    assert w.submit("lie a-try").kind == "order.accepted"
    w.run(1200)
    belayed = [e.text for e in w.log[n:] if e.kind == "work.belayed"]
    assert belayed == [
        "Belayed setting the fore topgallant and the main topgallant: she is to lie a-try, and "
        "it is not wanted to lie a-try under."
    ]
    sails = w.ship.sails
    assert sails["fore.topgallant"].state is SailState.FURLED
    assert sails["main.topgallant"].state is SailState.FURLED
    set_since = [e.text for e in w.log[n:] if e.kind == "sail.set"]
    assert set_since == [
        "Set the foresail.",
        "Set the fore topsail.",
        "Set the main topsail.",
        "Set the spanker.",
    ]


def test_truth_7_825_b_a_lie_a_try_refused_belays_nothing():
    """The order refused, nothing is belayed for it: the merchant brig in 30 kn, three minutes
    into her plain sail, her foresail going up and her main topsail not yet begun: `lie a-try`
    is refused ("The main topsail is not set; ..."), and the eight sails still waiting wait
    still. (Re-aimed: the package's first build pinned this twenty minutes in. There, under the
    narrowed order of work, her watch's braces are waiting their turn, the order waits behind
    them and is taken, her sail not wanted is belayed, and she lies a-try under her main
    topsail 1,810 s on: measured. The order is refused at the prompt from 50 to 200 s.)"""
    w = _open_sea(MERCHANT_BRIG, 292.5, 30.0, speed_kn=4.0)
    w.submit("set plain sail")
    w.run(180)
    runner = w.ship.extra["evolutions"]
    waiting = sorted(i.subject_id for i in runner.instances if i.evo.verb == "set" and i.waiting)
    assert len(waiting) == 8
    n = len(w.log)
    reply = w.submit("lie a-try")
    assert reply.kind == "order.rejected" and "The main topsail is not set" in reply.text
    w.run(2)
    assert not [e for e in w.log[n:] if e.kind == "work.belayed"]
    assert waiting == sorted(
        i.subject_id for i in runner.instances if i.evo.verb == "set" and i.waiting
    )


# -- 7-829: a boat under her one lug is got under way under it --------------------------------


@pytest.mark.parametrize("boat", BOATS)
def test_truth_7_829_a_boat_at_her_grapnel_gets_under_way_under_her_lug_and_ends_under_sail(boat):
    """Each of the five boats, brought up to her grapnel in Carrick Road in a south-westerly of
    8 kn and got under way again: her lug is hoisted as the grapnel comes aweigh, its sheet
    eased till she has paid off and then hauled aft, and when she is under way her lug is set
    and belayed and she has more than a knot of headway (the launch 2.5 kn); no line from the
    order on names a jib or a main sheet, of which she has neither, and she is said to be under
    way "under the lug". Before, by the fore-and-after's words: "Man the jib halliards!", "hoist
    away the jib, its sheet to windward!", "draw the jib, haul aft the main sheet", "under way
    ... under the jib", and at the end no sail set."""
    sc = Scenario(
        start_time=datetime(1805, 6, 10, 10, 0),
        wind_from_deg=225.0,
        wind_speed_kn=8.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=335.0,
        ship_speed_kn=2.0,
        position={"lat_deg": 50.152, "lon_deg": -5.040},
        chart="channel-west",
    )
    w = make_world(7, boat, sc)
    assert [s.id for s in w.ship.sails.values()] == ["lug"]  # her one sail
    w.submit("set the lug")
    w.run(60)
    w.submit("come to an anchor")
    w.run(1200)
    assert not w.ship.sails["lug"].is_set
    given = w.clock.tick
    w.submit("get under way")
    w.run(1100)
    lines = [e.text for e in w.log if e.tick > given]
    assert not [t for t in lines if "jib" in t or "main sheet" in t], lines
    assert any(t.startswith("Hoist away the lug, its sheet eased off!") for t in lines), lines
    assert any(t.endswith("haul aft the lug sheet.") for t in lines), lines
    under_way = [e for e in w.log if e.tick > given and e.kind == "ship.under_way"]
    assert len(under_way) == 1 and ", under the lug; " in under_way[0].text, under_way
    lug = w.ship.sails["lug"]
    assert lug.is_set and not lug.backed
    assert [ln.state.value for ln in w.ship.sheets_of(lug)] == ["belayed"]
    assert _headway_kn(w) > 1.0, _headway_kn(w)


# -- 7-827: `trim sails` says when it braces the upper yards in from sharp up -----------------


@pytest.mark.parametrize("ship", [FRIGATE, BRIG])
def test_truth_7_827_trim_sails_from_sharp_up_says_the_upper_yards_are_braced_in(ship):
    """Close-hauled with every yard at its limit, as `brace sharp up` or a tack leaves her (the
    upper yards then the sharper), `trim sails` braces each level of yards in from the one below
    (the period's trim for a breeze), and its line now says so; the same order given again, her
    yards standing so already, does not. Read off the yards: sharp up, the fore topsail yard is
    braced further round than the fore yard; trimmed, less far. Nothing of what she does is
    changed by this truth's mend: the words alone."""
    w = _open_sea(ship, 292.5, 15.0, speed_kn=4.0)
    w.submit("set plain sail")
    w.submit("brace sharp up on the starboard tack")
    w.run(1500)
    lower, upper = w.ship.parts["fore.yard"], w.ship.parts["fore.topsail.yard"]
    assert abs(upper.brace_angle) > abs(lower.brace_angle)
    said = w.submit("trim sails")
    clause = "the upper yards braced in from sharp up, level by level, as for a breeze"
    assert said.kind == "sail.trimmed" and clause in said.text, said.text
    w.run(240)
    assert abs(upper.brace_angle) < abs(lower.brace_angle)
    again = w.submit("trim sails")
    assert clause not in again.text, again.text
