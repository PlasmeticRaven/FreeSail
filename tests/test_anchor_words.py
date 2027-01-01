"""Faults 79 to 81 and their words (the trunk's note at b37b133a, docs/dev/M7-WorkPackages.md):
each mended at its cause, and that cause looked for elsewhere.

- Fault 79: a lateen hull is a lateen hull by her rig and not by what she has set. The tartane
  from her anchor in Groix road, under her topsail and jib alone, is refused `heave to` and `lie
  a-try` in words that name the lateens to set first, as a square rig with nothing abaft her fore
  topsail is refused (package 133, fault 32); set, she lies to. Its cause elsewhere: every other
  hull's failed heave-to named no order, and names the one that serves.
- Fault 80: "Braced full ten minutes, she has gathered no headway and lies without way" named no
  order, on her and on today's ships; it names the one that gives her way.
- Fault 81: work given while she comes to her anchor and told it waits for hands is kept and done
  when she has brought up, if it is the boat's; and whatever her coming to belays is said.
- Words: a veer that finds the boat towing already is said done and not failed; a towed boat is
  not said to ship water she never takes; `trim.keeps_its_side` says which committed sails are
  whole lateens.

Each truth reads the ship and the log by themselves; the measures are in docs/dev/TuningNotes.md,
"Package 90, faults 79 to 81", old beside new.
"""

from __future__ import annotations

import math
from datetime import datetime
from pathlib import Path

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.evolutions import scripts
from freesail.evolutions.trim import keeps_its_side
from freesail.ship.loader import load_ship
from freesail.ship.parts import SailState
from freesail.world.boats import TOWED_TOO_FAST_WORDS, errands_boat
from freesail.world.orders import HAND_GALE_KN

TARTANES = ("data/ships/tartane.yaml", "data/ships/coastguard-tartane.yaml")
POLACRES = ("data/ships/polacre-of-war.yaml", "data/ships/polacre.yaml")
# package 90, the xebec's builder: her two files, all-lateen hulls by their rig, her three lateens
# and three small lateens whole on each (old: the tartanes' alone)
XEBECS = ("data/ships/xebec.yaml", "data/ships/merchant-xebec.yaml")
# by `as_posix()`, as the suite's other every-hull tests name a file: compared with
# `TARTANES`, a Windows path's separator would match none (the lead's nudge 196)
COMMITTED = tuple(sorted(p.as_posix() for p in Path("data/ships").glob("*.yaml")))


def _off_deg(world, wind_from_deg: float) -> float:
    rel = units.wrap_pi(units.deg_to_rad(wind_from_deg) - world.ship.dyn.heading)
    return abs(math.degrees(rel))


def _lines(world, n0: int, kind: str | None = None) -> list:
    return [e for e in world.log.all()[n0:] if kind is None or e.kind == kind]


# ---------------------------------------------------------------------------
# Fault 79: her rig, not what is set
# ---------------------------------------------------------------------------


def test_a_lateen_hull_is_one_by_her_rig_on_every_committed_file():
    """`all_lateen` reads her rig: the two tartanes, their lateens furled as each file loads
    them, are all-lateen hulls, and the xebec's two (package 90, her builder; old: the tartanes'
    alone); no other committed file is (none carries a whole lateen but the polacre's two, whose
    lateens stand beside her square pole main). Before, a whole lateen set was asked first, and
    both loaded were not."""
    # old 22, before the polacre's two files; 24 before the xebec's; 26 before the files of the
    # twenty-two boats that had none
    assert len(COMMITTED) == 48
    for path in COMMITTED:
        ship = load_ship(path)
        assert not scripts.whole_lateens(ship), path  # none set as she loads
        assert scripts.all_lateen(ship) is (path in TARTANES + XEBECS), path


def _under_way_from_groix(path: str, knots: float, hour: int):
    """Her anchor in Groix road (the wind 225), `get under way` till she is under way, and a
    minute more: under her topsail and jib alone, her lateens furled as she weighed."""
    from tests.test_ports import GROIX_ROAD, at_anchor_in

    world = at_anchor_in(
        GROIX_ROAD,
        ship=path,
        chart="atlantic-east",
        wind_kn=knots,
        start=datetime(1805, 6, 10, hour, 0),
    )
    n0 = len(world.log.all())
    assert world.submit("get under way").kind == "order.accepted"
    for _ in range(400):
        world.run(10)
        if _lines(world, n0, "ship.under_way"):
            break
    else:
        raise AssertionError("not under way in 4,000 s")
    world.run(60)
    return world


@pytest.mark.parametrize("path", TARTANES)
@pytest.mark.parametrize("knots", [8.0, 25.0])
def test_fault_79_from_her_anchor_she_is_told_to_set_her_lateens_and_then_lies_to(path, knots):
    """Under way from her anchor under her topsail and jib alone, `heave to` and `lie a-try` are
    refused naming the mainsail and the mizen, and she sails on with nothing aback; with both set
    she is hove to, her head between four and seven points off with under a knot and a half of
    way. On the trunk the heave-to was begun, laid her topsail aback with nothing abaft it, and
    failed ten minutes on, naming no order, her head 177 degrees off at three to five knots; `fill
    away` was refused, and `lie a-try` said her lying a-try running 110 to 132 degrees off."""
    world = _under_way_from_groix(path, knots, 14)
    ship = world.ship
    assert {sid for sid, sl in ship.sails.items() if sl.is_set} == {"jib", "main.topsail"}
    heave = world.submit("heave to")
    assert heave.kind == "order.rejected"
    assert heave.text.endswith(
        "She has no lateen set to lie to under: set the mainsail and the mizen first."
    )
    a_try = world.submit("lie a-try")
    assert a_try.kind == "order.rejected"
    assert a_try.text.endswith(
        "She lies to under her lateens, and none is set: set the mainsail and the mizen, then "
        "'heave to'."
    )
    world.run(300)
    assert "hove_to" not in ship.extra
    assert not [sl.id for sl in ship.sails.values() if sl.is_set and sl.backed]
    assert _off_deg(world, 225.0) < 90.0
    for order in ("set the mainsail", "set the mizen"):
        assert world.submit(order).kind == "order.accepted"
        world.run(120)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.run(900)
    assert _lines(world, n0, "ship.hove_to")
    assert not _lines(world, n0, "evolution.failed")
    assert "hove_to" in ship.extra
    assert 4 * 11.25 <= _off_deg(world, 225.0) <= 7 * 11.25
    assert abs(units.ms_to_knots(ship.dyn.u)) < 1.5


def test_fault_79_heave_to_given_with_her_lateens_going_up_waits_for_them():
    """`set plain sail` and `heave to` given together: the heave-to is not refused, waits for her
    lateens by its own rule and says so, and she is hove to. On the trunk, in this watch, it
    waited too, but for hands only ("Not hands enough on deck to heave to; the watch is setting
    the mainsail."), and was hove to at the same second."""
    world = _under_way_from_groix(TARTANES[0], 25.0, 2)
    assert world.submit("set plain sail").kind == "order.accepted"
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.run(900)
    waited = [e.text for e in _lines(world, n0, "evolution.waiting") if "eave to" in e.text]
    assert waited == ["'Heave to' will follow 'set the mainsail', which the hands are still at."]
    hove = _lines(world, n0, "ship.hove_to")
    assert hove and not _lines(world, n0, "evolution.failed")
    set_now = {sid for sid, sl in world.ship.sails.items() if sl.is_set}
    assert {"main.lateen", "mizzen.lateen"} <= set_now


@pytest.mark.parametrize("path", TARTANES)
@pytest.mark.parametrize("then", ["set the mainsail and the mizen", None])
def test_fault_79_a_heave_to_given_as_she_weighs_waits_for_her_lateens_or_is_refused(path, then):
    """The lead's nudge 185, item 2: from her anchor in Groix road in 25 kn by night, `get under
    way`, `heave to` 30 s after she is aweigh (it waits behind the weighing), and `set the
    mainsail and the mizen` 5 s on. The heave-to waits for her lateens and says so, and she is
    hove to between four and seven points off with under a knot and a half of way. With no
    setting given it is refused at its turn in fault 79's words. On edfa2b41 the heave-to began
    as she came under way, its check read with her lateens' setting waiting behind it, and it
    failed 740 to 770 s on, "she would not lie to on the starboard tack, the wind on the
    starboard quarter", 104 to 106 degrees off at three knots; with no setting given, as now."""
    from tests.test_ports import GROIX_ROAD, at_anchor_in

    world = at_anchor_in(
        GROIX_ROAD,
        ship=path,
        chart="atlantic-east",
        wind_kn=25.0,
        start=datetime(1805, 6, 10, 2, 0),
    )
    n0 = len(world.log.all())
    assert world.submit("get under way").kind == "order.accepted"
    for _ in range(4000):
        world.tick()
        if _lines(world, n0, "ship.aweigh"):
            break
    world.run(30)
    assert world.submit("heave to").kind == "order.accepted"
    world.run(5)
    if then is not None:
        assert world.submit(then).kind == "order.accepted"
    world.run(1800)
    waited = [e.text for e in _lines(world, n0, "evolution.waiting") if "eave to" in e.text]
    failed = [e.text for e in _lines(world, n0, "evolution.failed")]
    if then is None:
        assert waited == ["'Heave to' will follow 'get under way', which the hands are still at."]
        assert failed == [
            "Could not heave to: She has no lateen set to lie to under: set the mainsail and the "
            "mizen first."
        ]
        assert "hove_to" not in world.ship.extra
        return
    assert waited == [
        "'Heave to' will follow 'get under way', which the hands are still at.",
        "'Heave to' waits for the mainsail and the mizen to be set: she lies to under her lateens.",
    ]
    assert _lines(world, n0, "ship.hove_to") and not failed
    assert "hove_to" in world.ship.extra
    assert 4 * 11.25 <= _off_deg(world, 225.0) <= 7 * 11.25
    assert abs(units.ms_to_knots(world.ship.dyn.u)) < 1.5


def _settled(path: str, knots: float, hour: int):
    """Today's ships' harness (docs/dev/TuningNotes.md, nudge 164): seed 7, the wind from the
    north at `knots`, steady; her head 292.5 at 5 kn, `set plain sail`, trimmed every two minutes
    after five, 900 s."""
    scenario = Scenario(
        start_time=datetime(1805, 6, 12, hour, 0),
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, path, scenario)
    world.submit("set plain sail")
    for i in range(900):
        if i % 120 == 0 and i > 300:
            world.submit("trim sails")
        world.tick()
    return world


@pytest.mark.parametrize("path", ["data/ships/cutter.yaml", "data/ships/hermaphrodite-brig.yaml"])
def test_fault_79_elsewhere_a_failed_heave_to_names_the_wear_that_fills_her(path):
    """Two of the harness's six failed heave-tos (in 25 kn by day, forereaching five or six
    knots 55 degrees off with a sail aback): the line names `wear ship`, and worn she is
    close-hauled on the other tack with way on her. On the trunk the line ended at "the helm
    amidships", and `fill away` was refused ("She is not hove to.")."""
    world = _settled(path, 25.0, 12)
    n0 = len(world.log.all())
    world.submit("heave to")
    for _ in range(1200):
        world.tick()
        if _lines(world, n0, "evolution.failed"):
            break
    failed = _lines(world, n0, "evolution.failed")
    assert [e.text for e in failed][:1] and failed[0].text.startswith("Could not heave to:")
    assert failed[0].text.endswith(f". {scripts.HEAVE_TO_WAY_OUT}.")
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(600)
    assert world.ship.dyn.tack == "larboard"
    assert 60.0 <= _off_deg(world, 0.0) <= 75.0
    assert units.ms_to_knots(world.ship.dyn.u) >= 5.0


# ---------------------------------------------------------------------------
# Fault 80: the line of no way names what gives her way
# ---------------------------------------------------------------------------


# Today's fore-and-afters with plain sail (fewer than two masts with yards, and no whole lateen),
# whose line of no way names `set plain sail` to a gale (fault 94); every other committed file
# with plain sail keeps the strong breeze's line
FORE_AND_AFTERS = tuple(
    f"data/ships/{name}.yaml"
    for name in (
        "cutter",
        "hermaphrodite-brig",
        "lugger",
        "privateer-schooner",
        "smack",
        "topsail-schooner",
    )
)


def test_fault_80_the_no_way_order_is_read_from_her_rig_her_plain_sail_and_the_wind(monkeypatch):
    """The order named is the one known to serve, and none where none is (the lead's nudges 185
    and 186). Her plain sail not all set, in less than a strong breeze: `set plain sail`; in a
    strong breeze and more, none; on a fore-and-after, `set plain sail` to a gale and none over
    it (fault 94, the line by her rig: the lead's nudges 196 and 221). All set: `trim sails` on an
    all-lateen hull, none on another. Her watch's cast to come, or in hand: said, and no order.
    Read on every committed file as it loads (plain sail furled) and with its plain sail set by
    hand, in 15, 25, 34 and 35 kn of mean true wind. Before (edfa2b41) the wind was not read: `set
    plain sail` in any, and all set `box her off` where she had head yards to brace abox, `wear
    ship` on another; and an all-lateen hull was told `trim sails` while her watch was still to
    cast her head. Before fault 94's mend (586d9033) the six fore-and-afters were told none in 25
    and 34 kn, as a square-rigged ship is."""
    from freesail.orders import navigation

    def in_wind(knots: float) -> None:
        monkeypatch.setattr(navigation, "mean_true_wind_kn", lambda ship: knots)

    found = []
    for path in COMMITTED:
        ship = load_ship(path)
        if not ship.groups.get("plain sail"):
            continue
        if path in FORE_AND_AFTERS:
            found.append(path)
        for knots in (15.0, 25.0, 34.0, 35.0):
            in_wind(knots)
            if path in FORE_AND_AFTERS:
                named = knots <= scripts.NO_WAY_FORE_AND_AFT_KN  # 15, 25 and 34
            else:
                named = knots < scripts.NO_WAY_PLAIN_SAIL_KN  # 15 alone
            want = scripts.NO_WAY_SET_PLAIN_SAIL if named else None
            assert scripts.no_way_out(ship) == want, (path, knots)
        for sid in ship.groups["plain sail"]:
            sail = ship.sails[sid]
            if sail.state is not SailState.UNBENT and not sail.wrecked:
                sail.state = SailState.SET
        for knots in (15.0, 25.0, 34.0, 35.0):
            in_wind(knots)
            want = scripts.NO_WAY_TRIM if scripts.all_lateen(ship) else None
            assert scripts.no_way_out(ship) == want, (path, knots)
            assert scripts.no_way_out(ship, cast_coming=True) == scripts.NO_WAY_CAST_COMING
        ship.extra[scripts.LATEEN_CAST] = {}
        assert scripts.no_way_out(ship) == scripts.NO_WAY_CASTING, path
    assert tuple(found) == FORE_AND_AFTERS
    assert scripts.NO_WAY_PLAIN_SAIL_KN == 22.0  # Beaufort's strong breeze (JUDGEMENT)
    assert scripts.NO_WAY_FORE_AND_AFT_KN == HAND_GALE_KN == 34.0  # the hand's gale, force 8


def test_fault_80_on_her_road_braced_full_with_no_way_she_is_told_to_trim_sails():
    """The fault's own case: on her road in 35 kn by day, `heave to`, and `fill away` 900 s on;
    ten minutes braced full she lies 46 degrees off without way, and the line names `trim sails`,
    which has her full and by on her tack with way on her."""
    from tests.test_lateen_whole import _on_her_road

    world = _on_her_road(TARTANES[0], 35.0, 14, 202.0, watch="larboard")
    world.submit("heave to")
    world.run(900)
    n0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    for _ in range(30):
        world.run(60)
        if _lines(world, n0, "ship.way"):
            break
    said = [e.text for e in _lines(world, n0, "ship.way")]
    assert said == [
        "Braced full ten minutes, she has gathered no headway and lies without way, the wind 46° "
        f"on the starboard bow. {scripts.NO_WAY_TRIM}."
    ]
    assert world.submit("trim sails").kind == "sail.trimmed"
    world.run(600)
    assert world.ship.dyn.tack == "starboard"
    assert 60.0 <= _off_deg(world, 270.0) <= 75.0
    assert units.ms_to_knots(world.ship.dyn.u) >= 5.0


def _first_no_way(world, orders) -> str | None:
    """Each order given and run its seconds, to the first line of no way a fill-away watch says
    (`scripts.watch_filled_away`): its words, or None if none is said."""
    for order, secs in orders:
        n0 = len(world.log.all())
        world.submit(order)
        for _ in range(secs):
            world.tick()
            said = [
                e.text
                for e in _lines(world, n0, "ship.way")
                if "sternway" in e.text or "without way" in e.text
            ]
            if said:
                return said[0]
    return None


@pytest.mark.parametrize(
    "knots,hour,head",
    [(8.0, 2, 202.0), (15.0, 2, 202.0), (25.0, 2, 202.0), (25.0, 2, 338.0), (35.0, 14, 338.0)],
)
def test_fault_80_on_her_road_the_line_says_her_watch_casts_her_and_left_alone_she_fills(
    knots, hour, head
):
    """The lead's nudge 185, item 1 (a): the trader tartane on her road (68 degrees off, the wind
    from 270), her starboard watch, `heave to` and `fill away` 900 s on. In 8 and 15 kn she fills
    away with way and no line is said. In 25 kn by night on either tack, and in 35 kn by day,
    she loses her way 150 to 210 s on and the line says her watch casts her head if she comes up
    to the wind, and names no order: left alone she is full and by on her tack at six to eight
    knots 600 s on. On edfa2b41 the line named `trim sails`, which stopped her watch's cast and
    left her 28 to 44 degrees off with sternway 600 s on. In 35 kn by day on her other tack she
    lies ten minutes braced full and is told `trim sails`, which serves (the test below)."""
    from tests.test_lateen_whole import _on_her_road

    world = _on_her_road(TARTANES[0], knots, hour, head, watch="starboard")
    said = _first_no_way(world, (("heave to", 900), ("fill away", 900)))
    tack = world.ship.dyn.tack
    if knots < 25.0:
        assert said is None
    else:
        assert said is not None and said.startswith("Filled away, she has lost her way")
        assert said.endswith(f" bow; {scripts.NO_WAY_CAST_COMING}.")
        world.run(600)
    assert world.ship.dyn.tack == tack
    assert 60.0 <= _off_deg(world, 270.0) <= 75.0
    assert units.ms_to_knots(world.ship.dyn.u) >= (2.0 if knots < 25.0 else 5.0)


TODAYS_THREE = (
    "data/ships/sixty-four.yaml",
    "data/ships/seventy-four.yaml",
    "data/ships/corvette-20.yaml",
)


@pytest.mark.parametrize("path", TODAYS_THREE)
@pytest.mark.parametrize("knots", [8.0, 15.0, 25.0, 35.0])
def test_fault_80_on_todays_ships_the_order_named_serves_and_in_a_strong_breeze_none_is(
    path, knots
):
    """The lead's nudge 185, item 1 (b) and (c): the 64, the 74 and the corvette by day in the
    harness (`_settled`; `heave to` 900 s, `fill away` 600, `lie a-try` 900, `fill away`), in 8,
    15, 25 and 35 kn. In 8 and 15 kn each loses her way filled away and the line names `set plain
    sail`, which has her full and by 600 s on at two to five and a half knots (`trim sails`, `wear
    ship` and `box her off` left her without way). In 25 kn the 64 and the 74 keep way enough that
    no line is said; the corvette in 25 kn and each in 35 lies without way or makes sternway, and
    the line names no order: plain sail is more than a ship carries by the wind in a strong breeze
    (`scripts.NO_WAY_PLAIN_SAIL_KN`), and no order served each of them there. On edfa2b41 the line
    named `set plain sail` in every wind (the lead's reader: the 74 in 25 kn lay 26 to 30 degrees
    off with sternway after it; the frigate on the station gale day, seed 4, in 42 kn, made two
    and a half knots of sternway after it)."""
    world = _settled(path, knots, 12)
    said = _first_no_way(
        world, (("heave to", 900), ("fill away", 600), ("lie a-try", 900), ("fill away", 900))
    )
    if knots == 25.0 and path != TODAYS_THREE[2]:
        assert said is None
        return
    assert said is not None
    if knots < scripts.NO_WAY_PLAIN_SAIL_KN:
        assert said.endswith(f" bow. {scripts.NO_WAY_SET_PLAIN_SAIL}.")
        assert world.submit("set plain sail").kind == "order.accepted"
        world.run(600)
        assert world.ship.dyn.tack == "starboard"
        assert 60.0 <= _off_deg(world, 0.0) <= 75.0
        assert units.ms_to_knots(world.ship.dyn.u) >= (2.0 if knots < 10.0 else 5.0)
    else:
        assert said.endswith(" on the starboard bow.")


@pytest.mark.parametrize(
    "path,knots",
    [
        ("data/ships/cutter.yaml", 24.0),
        ("data/ships/cutter.yaml", 34.0),
        ("data/ships/privateer-schooner.yaml", 34.0),
        ("data/ships/cutter.yaml", 35.0),
    ],
)
def test_fault_94_a_fore_and_after_is_told_set_plain_sail_to_a_gale_and_it_serves(path, knots):
    """Fault 94 (the lead's nudges 196 and 221): the line by her rig. The cutter and the privateer
    schooner by day in the harness (`_settled`; `heave to` 900 s, `fill away` 600, `lie a-try`
    900, `fill away`), braced full ten minutes with sternway: in 24 kn and to the gale (34 kn) the
    line names `set plain sail`, which has her full and by 600 s on at eight knots and more; over
    the gale (35 kn) it names none, as the hand doubts plain sail there. Before (586d9033) the
    cutter in 24 kn was told nothing and lay with a knot and a half of sternway, as a square-rigged
    ship is over `scripts.NO_WAY_PLAIN_SAIL_KN`."""
    world = _settled(path, knots, 12)
    said = _first_no_way(
        world, (("heave to", 900), ("fill away", 600), ("lie a-try", 900), ("fill away", 900))
    )
    assert said is not None and said.startswith("Braced full ten minutes, she has gathered no")
    if knots > scripts.NO_WAY_FORE_AND_AFT_KN:
        assert said.endswith(" on the starboard bow.")
        return
    assert said.endswith(f" bow. {scripts.NO_WAY_SET_PLAIN_SAIL}.")
    assert world.ship.dyn.u < 0.0
    assert world.submit("set plain sail").kind == "order.accepted"
    world.run(600)
    assert world.ship.dyn.tack == "starboard"
    assert 60.0 <= _off_deg(world, 0.0) <= 75.0
    assert units.ms_to_knots(world.ship.dyn.u) >= 8.0
    assert not any(sl.is_set and sl.backed for sl in world.ship.sails.values())


def test_fault_80_on_todays_64_after_lying_a_try_she_is_told_to_set_plain_sail():
    """The 64 in 15 kn by day, the harness's orders: `heave to`, `fill away`, `lie a-try`, `fill
    away`; filled away under her lying a-try's canvas she loses her way, and the line names `set
    plain sail`, which has her full and by with way on her."""
    world = _settled("data/ships/sixty-four.yaml", 15.0, 12)
    for order, secs in (("heave to", 900), ("fill away", 600), ("lie a-try", 900)):
        world.submit(order)
        world.run(secs)
    n0 = len(world.log.all())
    world.submit("fill away")
    for _ in range(600):
        world.tick()
        if _lines(world, n0, "ship.way"):
            break
    said = [e.text for e in _lines(world, n0, "ship.way")]
    assert len(said) == 1 and said[0].startswith("Filled away, she has lost her way")
    assert said[0].endswith(f"bow. {scripts.NO_WAY_SET_PLAIN_SAIL}.")
    assert world.submit("set plain sail").kind == "order.accepted"
    world.run(600)
    assert 60.0 <= _off_deg(world, 0.0) <= 75.0
    assert units.ms_to_knots(world.ship.dyn.u) >= 4.0


# ---------------------------------------------------------------------------
# Fault 81: nothing her coming to anchor drops goes unsaid
# ---------------------------------------------------------------------------


def _coming_to(path: str):
    """Under plain sail in Carrick Road at 3 kn, `come to an anchor` (test_anchor's road)."""
    from tests.test_anchor import road_world

    world = road_world(path, speed_kn=3.0)
    world.submit("set plain sail")
    world.run(240)
    assert world.submit("come to an anchor").kind == "order.accepted"
    return world


def _belays_said(world, monkeypatch) -> list:
    """Every `Runner.belay` from now, with the tick it was made at: each is to be said."""
    runner = world.ship.extra["evolutions"]
    made: list = []
    belay = runner.belay

    def spied(ship, insts):
        out = belay(ship, insts)
        made.append((world.clock.tick, out))
        return out

    monkeypatch.setattr(runner, "belay", spied)
    return made


def _said_at(world, tick: int, entries: list) -> bool:
    return any(e.tick == tick and (e.data or {}).get("belayed") == entries for e in world.log.all())


@pytest.mark.parametrize(
    "path", ["data/ships/frigate-36.yaml", "data/ships/cutter.yaml", "data/ships/brig.yaml"]
)
def test_fault_81_the_boat_veered_as_she_comes_to_goes_when_she_has_brought_up(path, monkeypatch):
    """`veer the boat astern` given as she comes to waits for her to bring up, is said to, and
    is done then: the boat towing astern. Every belay her coming to makes is said in a line with
    the work it belays. On the trunk the veer was told it waited for hands and was gone when she
    brought up, no word said (the owner's ghosted boat)."""
    world = _coming_to(path)
    made = _belays_said(world, monkeypatch)
    world.run(30)
    n0 = len(world.log.all())
    assert world.submit("veer the boat astern").kind == "order.accepted"
    for _ in range(60):
        world.run(60)
        if _lines(world, n0, "ship.brought_up"):
            break
    else:
        raise AssertionError("not brought up in an hour")
    world.run(600)
    waited = [e.text for e in _lines(world, n0, "evolution.waiting")]
    assert waited == [
        "'Veer the boat astern' will follow 'come to anchor', which the hands are still at."
    ]
    assert not [e.text for e in _lines(world, n0, "evolution.failed") if "veer" in e.text]
    assert errands_boat(world.ship).towed
    assert [e for e in _lines(world, n0, "boat.in_tow")]
    assert made, "her coming to belays the sail work in hand"
    for tick, entries in made:
        assert _said_at(world, tick, entries), (tick, [b["doing"] for b in entries])
    anchor = [e.text for e in _lines(world, 0, "work.belayed") if "her anchor" in e.text]
    assert anchor and anchor[0].endswith(": she is coming to her anchor.")


@pytest.mark.parametrize(
    "path", ["data/ships/frigate-36.yaml", "data/ships/cutter.yaml", "data/ships/brig.yaml"]
)
def test_fault_81_the_boat_veered_before_she_comes_to_waits_till_she_has_brought_up(path):
    """`veer the boat astern` given before `come to an anchor`, as plain sail is set, and not
    yet done when she comes to, is done: begun then, it goes on as she comes to (the frigate,
    the brig); waiting yet for hands, it waits till she has brought up (the cutter: on the
    trunk it was belayed at the let-go with no word; kept, and tried as her hands came free to
    furl, it was refused for the sternway of her falling back on her cable, "wait until she
    has headway")."""
    from tests.test_anchor import road_world

    world = road_world(path, speed_kn=3.0)
    world.submit("set plain sail")
    assert world.submit("veer the boat astern").kind == "order.accepted"
    world.run(240)
    assert not errands_boat(world.ship).towed
    assert world.submit("come to an anchor").kind == "order.accepted"
    for _ in range(60):
        world.run(60)
        if _lines(world, 0, "ship.brought_up"):
            break
    else:
        raise AssertionError("not brought up in an hour")
    up = _lines(world, 0, "ship.brought_up")[0].tick
    world.run(600)
    assert errands_boat(world.ship).towed
    assert not [e.text for e in _lines(world, 0, "evolution.failed") if "veer" in e.text]
    started = [e.tick for e in _lines(world, 0, "evolution.started") if "astern" in e.text]
    assert len(started) == 1
    if path == "data/ships/cutter.yaml":
        assert started[0] == up


@pytest.mark.parametrize(
    "path", ["data/ships/frigate-36.yaml", "data/ships/cutter.yaml", "data/ships/brig.yaml"]
)
def test_fault_81_the_boat_hoisted_in_as_she_comes_to_goes_when_she_has_brought_up(path):
    """Her boat veered astern and then plain sail set: `hoist in the boat` given as she comes to,
    at two knots and more, is taken, said to wait for her coming to, and done when she has
    brought up: the boat griped on the booms. On the trunk it was refused for her way, "heave
    to or shorten sail before the launch is hauled alongside", which her coming to does, and a
    heave-to would cross."""
    from tests.test_anchor import road_world

    world = road_world(path, speed_kn=3.0)
    assert world.submit("veer the boat astern").kind == "order.accepted"
    for _ in range(40):
        world.run(30)
        if errands_boat(world.ship).towed:
            break
    world.submit("set plain sail")
    world.run(240)
    assert world.submit("come to an anchor").kind == "order.accepted"
    n0 = len(world.log.all())
    world.run(30)
    assert world.ship.dyn.u > units.knots_to_ms(2.0)
    assert world.submit("hoist in the boat").kind == "order.accepted"
    for _ in range(60):
        world.run(60)
        if _lines(world, n0, "ship.brought_up"):
            break
    else:
        raise AssertionError("not brought up in an hour")
    up = _lines(world, n0, "ship.brought_up")[0].tick
    world.run(900)
    waited = [e.text for e in _lines(world, n0, "evolution.waiting")]
    assert waited == [
        "'Hoist in the boat' will follow 'come to anchor', which the hands are still at."
    ]
    started = [e.tick for e in _lines(world, n0, "evolution.started") if "hoist her in" in e.text]
    assert started == [up]
    assert not errands_boat(world.ship).towed
    assert [e for e in _lines(world, n0, "boat.in")]
    assert not [e.text for e in _lines(world, n0, "evolution.failed") if "hoist" in e.text]


# ---------------------------------------------------------------------------
# Words
# ---------------------------------------------------------------------------


def test_a_veer_that_finds_the_boat_towing_already_is_said_done_and_not_failed():
    """`veer the boat astern` given as she clears for action waits for hands; clearing tows the
    boat; its turn come, it is said done, in the runner's routine words. On the trunk: "Could not
    veer the launch astern: the launch is towing astern on her painter already."."""
    from tests.test_anchor import road_world

    world = road_world("data/ships/frigate-36.yaml", speed_kn=3.0, knots=8.0)
    world.submit("set the topsails")
    world.run(240)
    assert world.submit("clear for action").kind == "order.accepted"
    world.run(30)
    n0 = len(world.log.all())
    assert world.submit("veer the boat astern").kind == "order.accepted"
    world.run(1200)
    done = [e.text for e in _lines(world, n0, "evolution.done_already")]
    assert done == ["The launch is towing astern on her painter already."]
    assert not [e.text for e in _lines(world, n0, "evolution.failed") if "veer" in e.text]
    assert errands_boat(world.ship).towed


def test_a_towed_boat_is_not_said_to_ship_water_she_never_takes():
    """No towed boat takes water or swamps for her speed, and her words do not say she ships
    it (before: "... sheering about astern on her painter and shipping water; ...")."""
    assert "water" not in TOWED_TOO_FAST_WORDS
    assert TOWED_TOO_FAST_WORDS == (
        "{boat} towing too fast for her, sheering about astern on her painter; shorten sail to "
        "ease her."
    )


def test_the_committed_sails_that_keep_their_side_are_the_whole_lateens_named_here():
    """`trim.keeps_its_side`'s rule, read on every committed file: the sails it finds are the
    whole lateens named here and no others, so a file that brings one names it here."""
    found = {
        (path, sail.id)
        for path in COMMITTED
        for sail in load_ship(path).sails.values()
        if keeps_its_side(sail)
    }
    tartanes = {
        (path, sid)
        for path in TARTANES
        for sid in ("main.lateen", "mizzen.lateen", "main.bouffette")
    }
    polacres = {(path, sid) for path in POLACRES for sid in ("fore.lateen", "mizzen.lateen")}
    # package 90, the xebec's builder: her two files' three lateens and three small lateens
    xebecs = {
        (path, f"{mast}.{sail}")
        for path in XEBECS
        for mast in ("fore", "main", "mizzen")
        for sail in ("lateen", "small_lateen")
    }
    # old: the tartanes' alone, before the polacre's two files; and hers, before the xebec's two
    assert found == tartanes | polacres | xebecs


def test_reader_4_a_square_rig_with_her_fore_yards_shot_away_is_told_no_order_over_the_breeze():
    """The reader's finding 4 on the words' hash (the lead's nudge 287, measured before the mend):
    fault 94's line reads her rig as built (`scripts.masts_with_yards_as_built`), so a square-rigged
    ship with every fore yard shot away is no fore-and-after there. The brig so, in the harness by
    day in 25 kn: the line names no order, as over `NO_WAY_PLAIN_SAIL_KN` before fault 94. On the
    words' hash it named `set plain sail`, and given, she had 1.25 kn of sternway 600 s on (0.95 in
    23 kn, 1.79 in 34); the frigate with her fore and mizzen yards shot away was told it in 23 to 34
    kn and had 0.68 kn of sternway in 23 and 0.28 kn of headway in 30."""
    world = _settled("data/ships/brig.yaml", 25.0, 12)
    ship = world.ship
    for spar in ship.spars.values():
        mast = ship.mast_of(spar) if spar.is_yard else None
        if mast is not None and mast.id.startswith("fore."):
            spar.wrecked = True
    assert len(scripts._masts_with_yards(ship)) == 1
    assert len(scripts.masts_with_yards_as_built(ship)) == 2
    said = _first_no_way(
        world, (("heave to", 900), ("fill away", 600), ("lie a-try", 900), ("fill away", 900))
    )
    assert said is not None and said.endswith(" on the starboard bow."), said
