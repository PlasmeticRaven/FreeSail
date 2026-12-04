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
