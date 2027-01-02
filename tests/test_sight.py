"""Truth 7-1155: one rule for whether a ship is seen (package 154), `freesail.world.sight`.

The far captain's look, the awake lookout's and the doubt of a ship put into the world by order
give one answer at the reach's edge, by day, in thick weather, by night and for a boat; and the
horizon of two heights is worked out for a ship in `sight.py` alone.
"""

from __future__ import annotations

import ast
import math
import random
import re
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import geo, orders, sight
from freesail.world import ships as S
from freesail.world.chart import load_chart
from freesail.world.geo import Position, bearing_and_distance, destination

ROOT = Path(__file__).resolve().parents[1]
OPEN_WATER = Position(49.5, -5.5)


def _world(hour: int = 10):
    sc = Scenario(
        start_time=datetime(1805, 6, 12, hour, 0),
        wind_from_deg=315.0,
        wind_speed_kn=14.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=180.0,
        ship_speed_kn=0.0,
        position=OPEN_WATER.to_dict(),
        region="channel-west",
    )
    return make_world(7, "data/ships/frigate-36.yaml", sc)


def _put(world, name: str, pos: Position, nation: str = "britain"):
    spec = {
        "description": "merchant brig",
        "name": name,
        "nation": nation,
        "position": pos,
        "goal": "bound for Falmouth",
    }
    world.vessels.serial += 1
    return world.vessels.add(S.vessel_from_spec(world, spec, world.vessels.serial))


@pytest.mark.parametrize(
    ("light", "visibility_nm", "boat_nm"),
    [
        ("day", 99.0, None),  # the horizon
        ("day", 4.0, None),  # the weather
        ("day", 99.0, 2.0),  # a boat's own limit
        ("day", 1.5, 2.0),  # a boat in thick weather
        ("night", 99.0, None),  # the night's mile
        ("night", 0.5, None),  # the weather under it
        ("dusk", 99.0, None),  # the twilight is not day: a mile, as by night
    ],
)
def test_every_looker_has_one_answer_at_the_reachs_edge(light, visibility_nm, boat_nm):
    w = _world({"day": 10, "dusk": 20, "night": 23}[light])
    if light == "dusk":
        while w.daylight == "day":
            w.run(600)
    assert w.daylight == {"dusk": "twilight"}.get(light, light)
    w.conditions = SimpleNamespace(visibility_nm=visibility_nm)
    looker = _put(w, "Looker", OPEN_WATER)
    other = _put(w, "Other", OPEN_WATER)
    other.seen_within_nm = boat_nm
    # the sum by hand, in the test's own words
    edge = min(
        2.08 * (math.sqrt(looker.eye_m) + math.sqrt(other.height_m)),
        visibility_nm,
        boat_nm if boat_nm is not None else math.inf,
        1.0 if light != "day" else math.inf,
    )
    for miles, seen in ((edge - 0.02, True), (edge + 0.02, False)):
        other.position = destination(OPEN_WATER, 90.0, miles * units.NAUTICAL_MILE)
        nm = bearing_and_distance(OPEN_WATER, other.position)[1] / units.NAUTICAL_MILE
        far = [s["id"] for s in w.vessels.strangers_of(w, looker, set())]
        near = [
            s.feature.modern
            for s in w.vessels.in_sight(
                OPEN_WATER, looker.eye_m, visibility_nm, w.daylight, viewer=looker
            )
            if s.seen_as == "sail"
        ]
        assert (other.id in far, other.id in near) == (seen, seen), (miles, edge)
        rule = sight.sees(looker.eye_m, other, nm, visibility_nm, w.daylight)
        assert rule == (sight.WHOLE if seen else sight.BEYOND)


@pytest.mark.parametrize(
    ("hour", "visibility_nm", "clear"), [(10, 99.0, True), (10, 4.0, False), (23, 99.0, False)]
)
def test_the_doubt_of_a_ship_put_into_the_world_reaches_as_far(hour, visibility_nm, clear):
    w = _world(hour)
    w.conditions = SimpleNamespace(visibility_nm=visibility_nm)
    eye = w.lookout.height_of_eye_m
    edge = min(
        2.08 * (math.sqrt(eye) + math.sqrt(orders.SAIL_HEIGHT_M)),
        visibility_nm,
        1.0 if hour == 23 else math.inf,
    )
    assert orders._horizon(w) == (pytest.approx(edge), clear)


@pytest.mark.parametrize("lon, doubted", [(-5.17, False), (-5.275, True)], ids=["behind", "open"])
def test_a_ship_put_behind_a_head_is_not_doubted_and_in_plain_sight_is(lon, doubted):
    """The view's reader of the third join: a brig put into the world behind the Lizard was said to
    be "inside the lookout's horizon" and to appear from nothing, while the lookout had her shut in
    and never saw her. On the open side she is doubted as before, in the same words."""
    from freesail.agents import director as D
    from tests.test_known_truths import _sea_at

    w = _sea_at(
        49.97, -5.24, "data/ships/frigate-36.yaml", datetime(1805, 6, 12, 10, 0), climatology=True
    )
    w.run(60)
    where = f"49 58.2 N {int(-lon)} {(-lon - int(-lon)) * 60:.1f} W"
    order = f'ship: a brig "Nancy" of Britain at {where}, bound for Falmouth'
    said = D.direct(w, order, by="the test")
    nancy = w.vessels.find("Nancy")
    if doubted:
        assert nancy is None and re.fullmatch(
            r"Doubted, not performed: a sail put on the sea 1\.[34] miles off is inside the "
            r"lookout's horizon \(\d+ miles in this visibility, by day\): she would have been seen "
            r"coming up over it, and appears from nothing.*",
            said,
            re.S,
        )
        return
    assert said.startswith("Done:") and nancy is not None, said
    w.run(120)
    assert not [s for s in w.lookout.sightings if s.feature.modern == nancy.id]
    assert w.vessels.shut_in(w, w.position, w.lookout.height_of_eye_m, nancy.id)


def test_no_weather_known_leaves_the_horizon():
    assert sight.reach_nm(25.0, 16.0, None, "day") == pytest.approx(2.08 * 9.0)


THE_HORIZONS_NAMES = {"horizon_nm", "HORIZON_NM_PER_ROOT_METRE"}
THE_REACHS_NAMES = {"reach_nm"}  # of `sight`: how far, and nothing of the land between


def _calls_the_reach(source: str) -> bool:
    """Whether a file's code takes `sight.reach_nm`, brought in by its name or read of `sight`. A
    port's reach and the tide's are called by the same word, and are no sight of a ship."""
    tree, called = ast.parse(source), {"sight"}
    for node in ast.walk(tree):  # the module under another name
        if isinstance(node, ast.ImportFrom | ast.Import):
            called |= {
                a.asname for a in node.names if a.asname and a.name.split(".")[-1] == "sight"
            }
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and (node.module or "").endswith("sight"):
            if any(a.name in THE_REACHS_NAMES for a in node.names):
                return True
        elif isinstance(node, ast.Attribute) and node.attr in THE_REACHS_NAMES:
            if isinstance(node.value, ast.Name) and node.value.id in called:
                return True
    return False


def _has_the_figure(source: str) -> bool:
    """Whether a file's code has the horizon's figure written out."""
    figure = geo.HORIZON_NM_PER_ROOT_METRE
    return any(
        isinstance(n, ast.Constant) and isinstance(n.value, float) and abs(n.value - figure) < 0.005
        for n in ast.walk(ast.parse(source))
    )


def test_who_may_ask_how_far_without_asking_of_the_land():
    """The director's doubt of a ship put behind a head came through here (the view's reader): it
    took the reach alone. `orders` takes it still for the figure in the doubt's words and for a mark
    put into the world, which is no ship; any other who wants it is to ask `sight.sees`."""
    sources = {
        path.relative_to(ROOT).as_posix(): path.read_text(encoding="utf-8")
        for path in sorted((ROOT / "freesail").rglob("*.py"))
    }
    assert {n for n, s in sources.items() if _calls_the_reach(s)} == {"freesail/world/orders.py"}
    assert {n for n, s in sources.items() if _has_the_figure(s)} == {"freesail/world/geo.py"}


@pytest.mark.parametrize(
    "copy",
    [
        "from freesail.world.sight import reach_nm as far",
        "from freesail.world import sight\nfar = sight.reach_nm(30.0, 20.0, None, 'day')",
        "from freesail.world import sight as s\nfar = s.reach_nm(30.0, 20.0, None, 'day')",
        "import freesail.world.sight as s\nfar = s.reach_nm(30.0, 20.0, None, 'day')",
    ],
)
def test_a_call_of_the_reach_is_caught(copy):
    assert _calls_the_reach(copy) and not _calls_the_reach("x = port.reach_nm")
    assert _has_the_figure("far = 2.08 * (eye ** 0.5)")


def _names_the_horizon(source: str) -> bool:
    """Whether a file's code names the horizon's rule or its constant: called, read, taken from a
    module, or brought in under another name."""
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ImportFrom | ast.Import):
            if any(a.name.split(".")[-1] in THE_HORIZONS_NAMES for a in node.names):
                return True
        elif isinstance(node, ast.Name) and node.id in THE_HORIZONS_NAMES:
            return True
        elif isinstance(node, ast.Attribute) and node.attr in THE_HORIZONS_NAMES:
            return True
        elif isinstance(node, ast.Constant) and node.value in THE_HORIZONS_NAMES:
            return True  # by `getattr`, or in an `__all__`
    return False


def test_the_horizon_of_two_heights_is_worked_out_in_one_place():
    """No looker keeps a sum of its own again: the horizon's rule and its constant are named by
    `geo.py`, which has them; by `sight.py`; by the sea for an eye in its trough, which nothing
    reads yet; and by the chart for its marks, land and lights
    (package 78a's second step)."""
    named = {
        path.relative_to(ROOT).as_posix()
        for path in sorted((ROOT / "freesail").rglob("*.py"))
        if _names_the_horizon(path.read_text(encoding="utf-8"))
    }
    assert named == {f"freesail/world/{x}.py" for x in ("chart", "geo", "sea", "sight")}


@pytest.mark.parametrize(
    "copy",
    [
        "from freesail.world.geo import horizon_nm as far",
        "from freesail.world.geo import HORIZON_NM_PER_ROOT_METRE as K",
        "from freesail.world import geo\nreach = geo.HORIZON_NM_PER_ROOT_METRE * 9.0",
        "from freesail.world import geo\nfar = getattr(geo, 'horizon_nm')",
    ],
)
def test_a_copy_under_another_name_is_caught(copy):
    assert _names_the_horizon(copy)


def test_a_visibility_that_is_no_number_shows_nobody():
    body = SimpleNamespace(height_m=30.0, deck_m=5.0, seen_within_nm=None, position=None)
    assert sight.sees(30.0, body, 1.0, math.nan, "day") == sight.BEYOND
    assert sight.sees(30.0, body, 1.0, 5.0, "day") == sight.WHOLE


# ---------------------------------------------------------------------------
# Truths 7-1156 and 7-1157: the land between two ships (step 2)
# ---------------------------------------------------------------------------

CHART = load_chart("channel-west")
GROUND = sight.ground_of(CHART)
FRIGATE_EYE_M = 35.9


def _body(at, head_m=36.0, deck_m=6.0, within_nm=None):
    return SimpleNamespace(height_m=head_m, deck_m=deck_m, seen_within_nm=within_nm, position=at)


def _seen(a, b, eye_m=FRIGATE_EYE_M, tide_m=0.0, daylight="day", ground=GROUND, **body):
    """What an eye at `a` has of a ship at `b`, each a latitude and a longitude."""
    here, there = Position(*a), Position(*b)
    nm = bearing_and_distance(here, there)[1] / units.NAUTICAL_MILE
    return sight.sees(eye_m, _body(there, **body), nm, 20.0, daylight, here, ground, tide_m)


WEST_OF_THE_LIZARD, EAST_OF_THE_LIZARD = (49.99, -5.30), (49.99, -5.10)
SOUTH_OF_IT_WEST, SOUTH_OF_IT_EAST = (49.90, -5.30), (49.90, -5.10)
# two places with a low neck between them, some thirteen metres over the chart's datum
INSIDE_THE_NECK, OUTSIDE_THE_NECK = (50.2158, -4.8570), (50.2206, -4.7716)


def test_truth_7_1156_a_high_head_shuts_a_ship_in_from_either_side_and_open_water_does_not():
    assert _seen(WEST_OF_THE_LIZARD, EAST_OF_THE_LIZARD) == sight.SHUT_IN
    assert _seen(EAST_OF_THE_LIZARD, WEST_OF_THE_LIZARD) == sight.SHUT_IN
    assert _seen(SOUTH_OF_IT_WEST, SOUTH_OF_IT_EAST) == sight.WHOLE
    # with no ground asked she is seen, as before the land was asked of
    assert _seen(WEST_OF_THE_LIZARD, EAST_OF_THE_LIZARD, ground=None) == sight.WHOLE


def test_the_two_lookers_both_lose_her_behind_the_head():
    w = _world()
    w.conditions = SimpleNamespace(visibility_nm=20.0)
    looker = _put(w, "Looker", Position(*WEST_OF_THE_LIZARD))
    other = _put(w, "Other", Position(*EAST_OF_THE_LIZARD))
    for places, seen in (
        ((WEST_OF_THE_LIZARD, EAST_OF_THE_LIZARD), False),
        ((SOUTH_OF_IT_WEST, SOUTH_OF_IT_EAST), True),
    ):
        looker.position, other.position = Position(*places[0]), Position(*places[1])
        far = [s["id"] for s in w.vessels.strangers_of(w, looker, set())]
        near = [
            s.feature.modern
            for s in w.vessels.in_sight(looker.position, looker.eye_m, 20.0, "day", viewer=looker)
        ]
        assert (other.id in far, other.id in near) == (seen, seen)


def test_a_light_behind_the_head_is_not_seen_by_night():
    """A ship beyond the night's mile is seen by her light within three: not through the land."""
    w = _world(23)
    w.conditions = SimpleNamespace(visibility_nm=20.0)
    looker = _put(w, "Looker", Position(49.97, -5.24))  # close west of the Lizard
    other = _put(w, "Other", Position(49.97, -5.275))
    other.signals = SimpleNamespace(lights="a lantern", flying=[])

    def seen(at):
        other.position = Position(*at)
        found = w.vessels.in_sight(looker.position, looker.eye_m, 20.0, w.daylight, viewer=looker)
        return [s.seen_as for s in found if s.feature.modern == other.id]

    assert w.daylight == "night" and seen((49.97, -5.275)) == ["light"]
    nm = bearing_and_distance(looker.position, Position(49.97, -5.17))[1] / units.NAUTICAL_MILE
    assert 1.0 < nm < 3.0 and seen((49.97, -5.17)) == []


@pytest.mark.parametrize("made", ["an answer", "a night signal"])
def test_a_signals_light_is_seen_by_the_same_rule_and_not_through_the_land(made):
    """Carried fault 559 joined with the land: a dark ship's answer, or her signal by lanterns, is
    seen by night over a mile off, and not with a head between; nor is she in sight or shut in by it
    once it is down."""
    from freesail.world import signals as S

    w = _world(23)
    w.conditions = SimpleNamespace(visibility_nm=20.0)
    looker = _put(w, "Looker", Position(49.97, -5.24))  # close west of the Lizard
    other = _put(w, "Other", Position(49.97, -5.275))
    locker, tick = S.vessel_locker(other), int(w.clock.tick)
    locker.lights = "none"
    books = S.load_books("britain")

    def seen(at):
        other.position = Position(*at)
        found = w.vessels.in_sight(looker.position, looker.eye_m, 20.0, w.daylight, viewer=looker)
        has = w.vessels.look_for(w, looker.position, looker.eye_m, other)
        return [s.seen_as for s in found if s.feature.modern == other.id], has

    open_sea, behind = (49.97, -5.275), (49.97, -5.17)
    assert seen(open_sea) == ([], sight.BEYOND)
    if made == "an answer":
        hoist = S.make_answer(locker, books, other.id, tick, looker.id, light="night")
    else:
        entry = next(e for e in books.night if S.shows_light(e.show))
        hoist = S.make_answer(locker, books, other.id, tick, looker.id, light="night")
        hoist.book, hoist.shown = "night", entry.show
    hoist.breaks_out = tick
    assert S.signal_lights(locker, tick)
    assert seen(open_sea) == (["light"], sight.WHOLE)
    assert seen(behind) == ([], sight.SHUT_IN)
    hoist.down = tick
    assert seen(open_sea) == ([], sight.BEYOND)


def test_her_topsails_show_over_low_land_and_the_tide_decides():
    line = (INSIDE_THE_NECK, OUTSIDE_THE_NECK, 18.0)
    assert _seen(*line, tide_m=0.0, head_m=36.0, deck_m=7.0) == sight.TOPSAILS
    assert _seen(*line, tide_m=5.0, head_m=36.0, deck_m=7.0) == sight.WHOLE
    # a boat's mast, lower than the neck at low water, shows over it at high
    assert _seen(*line, tide_m=0.0, head_m=10.0, deck_m=7.0) == sight.SHUT_IN
    assert _seen(*line, tide_m=5.0, head_m=10.0, deck_m=7.0) == sight.WHOLE


def test_the_reach_is_asked_before_the_land():
    """By night a ship over a mile off is beyond sight, behind a head or not."""
    assert _seen(WEST_OF_THE_LIZARD, EAST_OF_THE_LIZARD, daylight="night") == sight.BEYOND
    assert _seen(WEST_OF_THE_LIZARD, EAST_OF_THE_LIZARD, within_nm=2.0) == sight.BEYOND


def test_where_no_heights_are_built_the_land_hides_nothing():
    whole = load_chart("atlantic-east")
    north, south = (50.78, -1.30), (50.55, -1.30)  # the Isle of Wight between them
    middle = Position(50.67, -1.30)
    assert whole.elevation_at(middle) > 0.0 and not whole.heights_built_at(middle)
    assert _seen(north, south, ground=sight.ground_of(whole)) == sight.WHOLE


class Quay:
    """A layer of one cell eight metres over the datum, in open water."""

    step_sec, paths = 3.0, {"a": None}

    def tile(self, ty, tx):
        a = np.zeros((512, 512), np.uint16)
        a[100, 100] = 80
        return a if (ty, tx) == (328, 409) else None


def _at(row, col):
    """The middle of a cell of the quay's tile."""
    return ((328 * 512 + row + 0.5) / 1200 - 90.0, (409 * 512 + col + 0.5) / 1200 - 180.0)


def test_the_cells_the_ships_float_in_are_not_between_them():
    """The heights are of the surface, a quay's with it: a boat's eye two metres up, her place in
    a cell the layer holds, sees a ship in the open water off it."""
    line = {"eye_m": 2.0, "ground": sight.Ground(Quay()), "head_m": 7.0, "deck_m": 1.0}
    assert _seen(_at(100, 100), _at(100, 130), **line) == sight.WHOLE
    assert _seen(_at(100, 90), _at(100, 130), **line) == sight.SHUT_IN  # the quay between


@pytest.mark.parametrize("apart", [0.0, 1e-9, 1e-5])
@pytest.mark.parametrize("eye_m", [2.0, 24.1])
def test_two_ships_at_one_place_or_all_but_see_each_other(apart, eye_m):
    """A shipped scenario starts two ships at one place off low land, the eye over it."""
    at = _at(100, 103)
    got = _seen(at, (at[0], at[1] + apart), eye_m=eye_m, ground=sight.Ground(Quay()))
    assert got == sight.WHOLE


def test_truth_7_1157_the_coarse_levels_answer_as_the_ground_walked_whole():
    """Lines about the Lizard, Falmouth and Plymouth: the levels' answer is that of the
    three-second ground read cell by cell from end to end."""
    layer = next(x for x in CHART.heights if x.key == sight.LAYER)
    draw, asked, shut = random.Random(1157), 0, 0
    drop = 2.08**2
    while asked < 250:
        a = Position(draw.uniform(49.9, 50.4), draw.uniform(-5.7, -4.0))
        b = Position(a.lat_deg + draw.uniform(-0.1, 0.1), a.lon_deg + draw.uniform(-0.16, 0.16))
        if any((CHART.elevation_at(p) or 0.0) > -3.0 for p in (a, b)):
            continue
        asked += 1
        eye, head, deck = draw.choice((2.0, 18.0, 36.0)), draw.choice((10.0, 22.0, 36.0)), 4.0
        tide, miles = draw.choice((0.0, 5.0)), bearing_and_distance(a, b)[1] / 1852.0
        (r0, c0), (r1, c1) = (
            tuple(x + 0.5 for x in layer.global_index(p.lat_deg, p.lon_deg)) for p in (a, b)
        )
        # every crossing of a row or a column, and the cell from each to the next
        cuts = {0.0, 1.0}
        for x0, x1 in ((r0, r1), (c0, c1)):
            for k in range(math.ceil(min(x0, x1)), math.floor(max(x0, x1)) + 1):
                cuts.add((k - x0) / (x1 - x0))
        ends = {(int(r0), int(c0)), (int(r1), int(c1))}
        most, marks = 0.0, sorted(cuts)
        for t, end in zip(marks, marks[1:], strict=False):
            mid = (t + end) / 2.0
            cell = (int(r0 + (r1 - r0) * mid), int(c0 + (c1 - c0) * mid))
            ground = (layer.value(*cell) or 0.0) - tide
            if end - t < 1e-9 or cell in ends or ground <= 0.0:
                continue
            for i in range(9):  # the place in the cell that hides the most, near enough
                d = max(1e-6, (t + (end - t) * i / 8.0) * miles)
                most = max(most, eye + miles**2 / drop + miles * ((ground - eye) / d - d / drop))
        want = sight.SHUT_IN if most >= head else sight.TOPSAILS if most > deck else sight.WHOLE
        body = _body(b, head, deck)
        got = sight.sees(eye, body, miles, None, "day", a, GROUND, tide)
        if got == sight.BEYOND:
            continue
        shut += got == sight.SHUT_IN
        assert got == want, (a, b, eye, head, tide, most)
    assert shut >= 3


# ---------------------------------------------------------------------------
# Truth 7-1158: a captain whose chase goes behind a head
# ---------------------------------------------------------------------------

OFF_THE_POINT = (49.90, -5.14)  # open of the Lizard from the west of it
BEHIND_IT = (49.99, -5.10)


def _a_chase(monkeypatch, state="chasing"):
    """A French brig-sloop to the west of the Lizard with a British schooner in hand, each held
    where the scene puts her, the far brain alone and the player's ship leagues away."""
    from freesail.world import crews

    monkeypatch.setattr(crews, "CREWED_CAP", 0)
    w = _world()
    ships = []
    for name, kind, nation in (
        ("Renard", "brig-sloop", "france"),
        ("Betsey", "schooner", "britain"),
    ):
        w.vessels.serial += 1
        spec = {
            "description": kind,
            "name": name,
            "nation": nation,
            "position": Position(49.60, -5.9 if name == "Renard" else -5.0),
            "goal": "bound for Brest",
            "intent": "bound for Brest",
        }
        ships.append(w.vessels.add(S.vessel_from_spec(w, spec, w.vessels.serial)))
    his, chase = ships
    his.brain.state, his.brain.planned = state, True
    his.brain._stranger = chase.id
    return w, his, chase


def _minutes(w, his, chase, at, n):
    """`n` of his looks with her at a place, he where he was and both held there."""
    for _ in range(n):
        his.position, chase.position = Position(*WEST_OF_THE_LIZARD), Position(*at)
        chase.heading_deg, chase.speed_kn = 90.0, 6.0
        w.clock.tick += 60
        his.brain.tick()


@pytest.mark.parametrize("state", ["chasing", "evading"])
def test_truth_7_1158_a_ship_behind_a_head_is_shut_in_and_not_lost(monkeypatch, state):
    """For thirty minutes he holds her, chased or run from, and steers for where she would be;
    opened again within them she is the same ship; after them she is lost."""
    w, his, chase = _a_chase(monkeypatch, state)
    _minutes(w, his, chase, OFF_THE_POINT, 2)
    assert his.brain.state == state and his.brain._stranger == chase.id
    _minutes(w, his, chase, BEHIND_IT, 10)
    assert his.brain.state == state and his.brain._stranger == chase.id
    # where she would be: east of her last place by ten minutes at six knots, not where she is
    place, east, north = his._target_of(w, chase.id)
    assert place.lat_deg == pytest.approx(OFF_THE_POINT[0], abs=1e-3)
    assert place.lon_deg > OFF_THE_POINT[1] and abs(place.lat_deg - BEHIND_IT[0]) > 0.05
    run = bearing_and_distance(Position(*OFF_THE_POINT), place)[1]
    assert run == pytest.approx(units.knots_to_ms(6.0) * 600, rel=0.01)
    assert (east, north) == (pytest.approx(units.knots_to_ms(6.0)), pytest.approx(0.0, abs=1e-6))
    # she opens: the truth again, and no state left or entered meanwhile
    entered = len(his.brain.history)
    _minutes(w, his, chase, OFF_THE_POINT, 1)
    assert his._target_of(w, chase.id)[0] == chase.position
    assert his.brain.state == state and len(his.brain.history) == entered
    # behind it again, and she does not open: held to the thirtieth minute and no longer
    _minutes(w, his, chase, BEHIND_IT, 29)
    assert his.brain._stranger == chase.id and his.brain.state == state
    _minutes(w, his, chase, BEHIND_IT, 1)
    assert his.brain._stranger is None and his.brain.state == "on passage"


def test_a_ship_gone_over_the_horizon_is_lost_as_she_was(monkeypatch):
    w, his, chase = _a_chase(monkeypatch)
    _minutes(w, his, chase, OFF_THE_POINT, 2)
    _minutes(w, his, chase, (49.0, -5.1), 1)
    assert his.brain._stranger is None and his.brain.state == "on passage"


def test_a_commodore_has_not_lost_an_enemy_shut_in_behind_the_land(monkeypatch):
    """His book's signal for an enemy in sight is rearmed by `enemy lost`: not while she is shut
    in, and after thirty minutes again."""
    from freesail.world.squadrons import Squadron

    w, his, chase = _a_chase(monkeypatch)
    his.position, chase.position = Position(*WEST_OF_THE_LIZARD), Position(*OFF_THE_POINT)
    sq = SimpleNamespace(commander=his.id)
    assert not Squadron._enemies_shut_in(sq, w, [chase.id])  # in sight
    chase.position = Position(*BEHIND_IT)
    for _ in range(29):
        w.clock.tick += 60
        assert Squadron._enemies_shut_in(sq, w, [])
    w.clock.tick += 60
    assert not Squadron._enemies_shut_in(sq, w, [])
    Squadron._enemies_shut_in(sq, w, [chase.id])
    chase.position = Position(49.0, -5.1)  # over the horizon, no land between
    assert not Squadron._enemies_shut_in(sq, w, [])


def test_a_captain_whose_chase_is_shut_in_is_not_turned_to_another_sail():
    """`give chase` with no sail named, as his book gives it every glass: refused while his chase
    is behind the land, the helm as it was; a sail named is chased, and so is the nearest once
    the thirty minutes are out."""
    w = _world()
    other = _put(w, "Other", destination(OPEN_WATER, 150.0, 3.0 * units.NAUTICAL_MILE))
    w.run(60)
    assert w.lookout.made_out(other.id) is not None
    w.captain.set_intent("bound for Falmouth")
    assert w.captain.commands
    gone = {"at": BEHIND_IT, "heading_deg": 90.0, "speed_kn": 6.0, "shut_in": True}
    w.captain._stranger = "gone"
    w.captain._business["in mind"] = gone | {"id": "gone", "tick": w.clock.tick}
    chases = [e for e in w.log if e.kind == "helm.set"]
    refused = w.submit("give chase")
    assert refused.kind == "order.rejected"
    assert refused.text.endswith(
        "The chase is shut in behind the land and is not given up yet: to chase another, name "
        "the sail."
    )
    assert [e for e in w.log if e.kind == "helm.set"] == chases
    assert w.submit("chase the brig").data["id"] == other.id
    w.captain._business["in mind"]["tick"] -= sight.SHUT_IN_S
    assert w.submit("give chase").data["id"] == other.id


@pytest.mark.parametrize("lost", [sight.BEYOND, sight.SHUT_IN])
def test_a_boat_pulls_for_where_her_ship_was_last_seen_and_not_for_the_truth(monkeypatch, lost):
    """Her ship lost in the weather or behind the land: the coxswain pulls for where he last had
    her, takes her up again if she shows, and comes to the place and lies on his oars if not."""
    from freesail.physics.oars import oars_of
    from tests.test_crews import hove_to_world

    w = hove_to_world()
    w.submit("go to the launch")
    w.submit("give way")
    w.run(600)
    w.submit("come alongside")
    w.run(60)
    oars, ship = oars_of(w.own.ship), w.hulls[oars_of(w.own.ship).pulling_for["hull"]]
    assert oars.pulling_for["in_sight"]
    answer = {"is": lost}
    monkeypatch.setattr(S.Vessels, "look_for", lambda *a, **k: answer["is"])
    w.run(60)
    last = Position(*oars.pulling_for["last_seen"])
    assert not oars.pulling_for["in_sight"]
    off = bearing_and_distance(w.own.position, last)[1]
    w.run(120)
    assert Position(*oars.pulling_for["last_seen"]) == last  # not moved with the ship
    assert bearing_and_distance(w.own.position, last)[1] < off
    answer["is"] = sight.WHOLE
    w.run(60)
    there = oars.pulling_for["last_seen"]
    assert there == (ship.position.lat_deg, ship.position.lon_deg)
    answer["is"] = lost
    ship_moved = destination(ship.position, 90.0, 2000.0)
    monkeypatch.setattr(
        type(ship), "position", property(lambda h: ship_moved if h is ship else h._position)
    )
    for _ in range(40):
        w.run(60)
        if not oars.pulling_for:
            break
    lines = [e.text for e in w.log if e.kind == "boat.mark"]
    assert not oars.pulling_for and len(lines) == 1
    assert lines[0].startswith("The mark (") and lines[0].endswith(
        "is lost sight of; lying on the oars."
    )


@pytest.mark.parametrize("behind_land", [True, False])
def test_a_captor_closes_a_struck_ship_by_what_he_has_of_her_and_not_by_the_truth(
    monkeypatch, behind_land
):
    """In sight, by his lookout's estimate; shut in, for where she would be; lost in the weather,
    for where he last had her: her true place, to the south of him, is never steered for."""
    from freesail.world import relations
    from freesail.world.captains import Perception

    w = _world()
    prize = _put(w, "Prize", destination(OPEN_WATER, 180.0, 3.0 * units.NAUTICAL_MILE))
    w.run(60)
    cap, given = w.captain, []
    cap.set_intent("bound for Falmouth")
    cap.state, cap._stranger = "taking possession", prize.id
    monkeypatch.setattr(relations, "still", lambda *a, **k: True)
    monkeypatch.setattr(cap, "give", lambda order, why="": given.append(order))

    def a_minute(strangers, tick, lying=""):
        given.clear()
        cap._business.pop("steered_tick", None)
        p = Perception.read(w)
        p.strangers, p.tick, p.manoeuvre = strangers, tick, lying
        cap._take_possession(p)
        return list(given)

    now, item = w.clock.tick, {"id": prize.id, "known": "a sail"}
    assert a_minute([item | {"estimate_m": 5000.0}], now) == ["give chase"]
    assert a_minute([item | {"estimate_m": 300.0}], now) == ["heave to"]  # by the eye, not truth
    # last seen two miles to the east, standing north at six knots, ten minutes since
    at = destination(w.position, 90.0, 2.0 * units.NAUTICAL_MILE)
    cap._business["in mind"] = {
        "id": prize.id,
        "tick": now - 600,
        "at": (at.lat_deg, at.lon_deg),
        "heading_deg": 0.0,
        "speed_kn": 6.0,
        "shut_in": behind_land,
    }
    (order,) = a_minute([], now)
    wanted = math.degrees(math.atan2(2.0, 1.0)) if behind_land else 90.0
    assert order.startswith("steer ") and abs(float(order.split()[1]) - wanted) <= 1.0
    # lying hove to as she goes, he fills away first, as he does for one in sight
    assert a_minute([], now, "hove to") == ["fill away"]
    assert a_minute([item | {"estimate_m": 5000.0}], now, "hove to") == ["fill away"]
    # come to the place, and she is not there: nothing by her true place
    at = destination(w.position, 90.0, 50.0)
    cap._business["in mind"] |= {"at": (at.lat_deg, at.lon_deg), "speed_kn": 0.0}
    assert a_minute([], now) == []


# ---------------------------------------------------------------------------
# What the lookout says of a sail and the land
# ---------------------------------------------------------------------------


class _Scene:
    """The frigate held to the west of the Lizard with a brig held where the scene puts her, the
    lookout's own look taken minute by minute."""

    def __init__(self):
        self.w = _world()
        self.w.conditions = SimpleNamespace(visibility_nm=20.0)
        self.w._position = Position(*WEST_OF_THE_LIZARD)
        self.brig = _put(self.w, "Nancy", Position(*OFF_THE_POINT))
        self.look = self.w.lookout
        self.lines = []

    def minutes(self, at, n=1, has=None):
        for _ in range(n):
            self.w.clock.tick += 60
            self.brig.position = Position(*at)
            got = self.look.look(self.w)
            self.lines += [x for x in got if (x[3] or {}).get("id") in self.ids]

    @property
    def ids(self):
        return (self.brig.id, f"sail:{self.brig.id}")

    def said(self):
        got, self.lines = [(x[1], x[2], x[0].name) for x in self.lines], []
        return got


def test_a_consort_ten_minutes_behind_a_head_is_shut_in_and_opens_as_herself():
    from freesail.api import sail_keys
    from freesail.world.reports import _sail_lost, _sighting

    c = _Scene()
    w, look, fid = c.w, c.look, f"sail:{c.brig.id}"
    c.minutes(OFF_THE_POINT, 2)
    (hail,) = [x for x in c.said() if x[0] == "lookout.sighting"]
    assert hail[1].startswith("Sail ho!")
    look._sail_ident = {fid: {"name": "the Nancy", "how": "by her pendant", "tick": w.clock.tick}}
    key, level = sail_keys.key_of(w, c.brig.id), look.made_out(c.brig.id)
    # behind the head: said once, in its own words; she is in sight of nothing that asks
    c.minutes(BEHIND_IT, 10)
    c.said_lines = list(c.lines)
    ((kind, text, severity),) = c.said()
    assert (kind, severity) == ("lookout.sail_lost", "ROUTINE")
    assert text.endswith(" is shut in behind the land.")
    lost = SimpleNamespace(data=c.said_lines[0][3], text=text)
    assert lost.data["shut_in"] and _sail_lost(lost).endswith(" shut in behind the land")
    assert look.made_out(c.brig.id) is None and look.shut_in(c.brig.id)
    assert w.readings["strangers"]["count"] == 0
    # she opens: her name, her level and her key as they were, and no second hail
    c.minutes(OFF_THE_POINT, 1)
    c.said_lines = list(c.lines)
    ((kind, text, severity),) = c.said()
    assert (kind, severity) == ("lookout.sighting", "NOTABLE")
    assert " opens clear of the land " in text and not text.startswith("Sail ho!")
    opened = SimpleNamespace(data=c.said_lines[0][3], text=text)
    assert opened.data["opens"] and " opens clear of the land " in _sighting(opened)
    assert look.ident_name(fid) == "the Nancy" and look.made_out(c.brig.id) == level
    assert sail_keys.key_of(w, c.brig.id) == key and not look.shut_in(c.brig.id)


def test_a_sail_shut_in_for_half_an_hour_is_a_stranger_when_she_comes_again():
    from freesail.api import sail_keys

    c = _Scene()
    fid = f"sail:{c.brig.id}"
    c.minutes(OFF_THE_POINT, 2)
    c.look._sail_ident = {fid: {"name": "the Nancy", "how": "by hail", "tick": 0}}
    key = sail_keys.key_of(c.w, c.brig.id)
    c.minutes(BEHIND_IT, 29)
    assert c.look.shut_in(c.brig.id) and len([x for x in c.said() if "land" in x[1]]) == 1
    c.minutes(OFF_THE_POINT, 1)  # the thirtieth minute: too late
    assert [x[1][:8] for x in c.said() if x[0] == "lookout.sighting"] == ["Sail ho!"]
    assert c.look.ident_name(fid) == "" and sail_keys.key_of(c.w, c.brig.id) != key
    # and let go in silence where she does not come
    c.minutes(BEHIND_IT, 31)
    assert len(c.said()) == 1 and not c.look.shut_in(c.brig.id) and fid not in c.look._sail_said


def test_a_sail_at_a_heads_edge_is_not_called_by_the_minute():
    """In and out for half an hour: the land's words of her ten minutes apart at the least, and
    the last of them true at the end."""
    c = _Scene()
    c.minutes(OFF_THE_POINT, 2)
    c.said()
    ticks = []
    for i in range(30):
        c.minutes(BEHIND_IT if i % 2 == 0 else OFF_THE_POINT)
        ticks += [c.w.clock.tick for x in c.said() if "land" in x[1]]
    assert 2 <= len(ticks) <= 4
    assert all(b - a >= 600 for a, b in zip(ticks, ticks[1:], strict=False))
    c.minutes(BEHIND_IT, 11)
    assert c.look._land_said[f"sail:{c.brig.id}"][0] == sight.SHUT_IN


def test_a_ship_shut_in_is_answered_as_shut_in_whatever_is_asked_of_her():
    """Player B: the captain who has just watched her go behind the Lizard was told that no sail
    was in sight, and nothing of her."""
    from freesail.orders.errors import OrderError

    c = _Scene()
    c.minutes(OFF_THE_POINT, 2)
    c.minutes(BEHIND_IT)
    words = c.look.shut_in_words(c.w)
    assert words.startswith("the ") and " is shut in behind the land, last seen bearing " in words
    c.minutes((49.0, -5.1))  # gone off behind it: the last sight of her is answered
    kind = words.removeprefix("the ").split(" is shut")[0]
    asked = ("the strangers", f"the bearing of the {kind}", f"where is the {kind}")
    orders = ("give chase", f"give chase to the {kind}", "make her out", f"hail the {kind}")
    for order in (*asked, *orders):
        try:
            said = c.w.submit(order).text
        except OrderError as e:
            said = str(e)
        assert words[1:] in said, (order, said)
        assert "cable" not in said and "mile" not in said
    for other in ("the bearing of the Lizard", "give chase to the seventy-four"):
        try:
            assert "shut in" not in c.w.submit(other).text
        except OrderError as e:
            assert "shut in" not in str(e)
    c.minutes(BEHIND_IT, 31)
    assert not c.look.shut_in_words(c.w)
    assert "shut in" not in c.w.submit("the strangers").text


def test_the_guns_a_signal_and_her_name_have_the_same_answer_of_a_ship_shut_in():
    from freesail.orders.errors import OrderError
    from freesail.orders.gunnery import _mark
    from freesail.orders.signals import sail_signalled

    c = _Scene()
    c.minutes(OFF_THE_POINT, 2)
    c.minutes(BEHIND_IT)
    words = c.look.shut_in_words(c.w)
    kind = words.removeprefix("the ").split(" is shut")[0]
    for engaged in ("her", f"the {kind}"):
        with pytest.raises(OrderError) as no:
            _mark(c.w.ship, engaged)
        assert str(no.value) == f"There is no sail in sight to engage: {words}."
    with pytest.raises(OrderError) as no:
        sail_signalled(c.w, f"the {kind}")
    assert str(no.value) == f"T{words[1:]}."
    began = len(c.w.log)
    assert c.w.submit(f"hail the {kind}").text.endswith(f"T{words[1:]}.")
    assert not [e for e in list(c.w.log)[began:] if e.kind.startswith("hail")]
    # by her name, where the deck has it
    fid = f"sail:{c.brig.id}"
    c.look._sail_ident = {fid: {"name": "Nancy", "how": "by hail", "tick": 0}}
    named = words.replace(f"the {kind}", "the Nancy", 1)
    assert c.look.shut_in_words(c.w, "the Nancy") == c.look.shut_in_words(c.w) == named
    assert c.w.submit("the strangers").text.endswith(f"no sail in sight; {named}.")


def test_she_opens_as_what_she_was_made_out_to_be():
    """Player B: a brig shut in as "The brig" opened, farther off, as "The sail"."""
    c = _Scene()
    c.brig.made_out = lambda distance_m, glass=False: (1, "a brig")
    c.minutes(OFF_THE_POINT, 2)
    c.minutes(BEHIND_IT, 12)
    c.said()
    c.brig.made_out = lambda distance_m, glass=False: (0, "a sail")
    c.minutes(OFF_THE_POINT, 2)
    (opens,) = [text for _kind, text, _ in c.said() if "opens clear of the land" in text]
    assert opens.startswith("The brig opens clear of the land ")


def test_over_the_horizon_she_is_out_of_sight_as_before():
    c = _Scene()
    c.minutes(OFF_THE_POINT, 2)
    c.said()
    c.minutes((49.0, -5.1))
    ((kind, text, _),) = c.said()
    assert kind == "lookout.sail_lost" and text.endswith(" is out of sight.")
    assert not c.look.shut_in(c.brig.id)


def test_her_topsails_over_the_land_are_said_and_nothing_of_her_deck(monkeypatch):
    c = _Scene()
    c.minutes(OFF_THE_POINT, 2)
    c.said()
    monkeypatch.setattr(S.Vessels, "look_for", lambda *a, **k: sight.TOPSAILS)
    glassed = []
    monkeypatch.setattr(type(c.look), "_glass_line", lambda *a: glassed.append(1))
    monkeypatch.setattr(type(c.look), "_making_ready", lambda *a: glassed.append(1) or [])
    c.minutes(OFF_THE_POINT, 3)
    ((kind, text, severity),) = c.said()
    assert (kind, severity) == ("lookout.made_out", "ROUTINE")
    assert text.endswith(" shows her topsails over the land, from the masthead.")
    assert not glassed and c.look.made_out(c.brig.id) is not None


def test_a_ship_keeping_station_says_her_flag_is_shut_in():
    from freesail.orders import station

    c = _Scene()
    c.minutes(OFF_THE_POINT, 2)
    c.minutes(BEHIND_IT, 1)
    kind, words, _ = station._work(c.w, {"flag": c.brig.id, "called": "the Nancy"}, True)
    assert kind == "station.lost" and words.startswith("Keeping station on ")
    assert ": she is shut in behind the land." in words  # and the course she steers for it
    c.minutes((49.0, -5.1), 31)
    _, words, _ = station._work(c.w, {"flag": c.brig.id, "called": "the Nancy"}, True)
    assert ": she is not in sight from the masthead." in words  # and the course she steers for it


def test_a_lookout_of_an_older_checkpoint_has_no_sail_shut_in():
    import pickle

    look = _Scene().look
    chart, look.chart = look.chart, None
    state = dict(look.__dict__)
    del state["_shut_in"], state["_land_said"]
    old = type(look).__new__(type(look))
    old.__setstate__(pickle.loads(pickle.dumps(state)))
    look.chart = chart
    assert old._shut_in == {} and old._land_said == {} and not old.shut_in("x")


# ---------------------------------------------------------------------------
# The chase in hand and the flagship, shut in behind a head (player A, 2 January 2027)
# ---------------------------------------------------------------------------


@pytest.fixture
def a_chase_shut_in():
    """The Fly chased and gone behind the Lizard, and the Nancy, a brig too, in the open."""
    from tests.test_known_truths import _sea_at

    w = _sea_at(
        49.97, -5.24, "data/ships/frigate-36.yaml", datetime(1805, 6, 12, 10, 0), climatology=True
    )
    fly = _put(w, "Fly", Position(49.955, -5.22), nation="france")
    nancy = _put(w, "Nancy", Position(49.945, -5.25))
    w.run(60)
    near = w.lookout.sail_of(fly.id)
    told = w.submit(f"give chase to the brig bearing {units.point_name(near.bearing_deg / 57.3)}")
    assert told.data.get("id") == fly.id, told.text
    fly.position = Position(49.97, -5.17)
    w.run(60)
    assert w.lookout.shut_in(fly.id) and w.lookout.sail_of(nancy.id) is not None
    return w, fly, nancy


def test_a_chase_shut_in_is_given_to_no_other_sail(a_chase_shut_in):
    w, fly, nancy = a_chase_shut_in
    helm = w.ship.dyn.target_heading
    for order, answer in (
        ("give chase", "The chase is shut in behind the land and is not given up yet"),
        ("give chase to the brig", "brig is shut in behind the land, last seen bearing"),
        ("make her out", "brig is shut in behind the land, last seen bearing"),
    ):
        said = w.submit(order)
        assert said.kind == "order.rejected" and answer in said.text, said.text
        assert w.ship.dyn.target_heading == helm
    said = w.submit("what is the bearing of the chase")
    assert "not in sight; the " in said.text and "brig is shut in" in said.text, said.text
    # the other by what is hers alone, her whole line, is the one meant, and is the chase then
    (item,) = w.lookout.strangers(w, float(w.ship.heading))["items"]
    hers = f"the brig {item['relative']}, bearing {item['bearing']}, distant {item['estimate']}"
    assert w.submit(f"give chase to {hers}").data["id"] == nancy.id
    assert w.submit("give chase").data["id"] == nancy.id


def test_a_chase_that_opens_is_the_chase_again(a_chase_shut_in):
    w, fly, _nancy = a_chase_shut_in
    fly.position = Position(49.955, -5.22)
    w.run(60)
    assert w.submit("give chase").data["id"] == fly.id


IN_COMPANY = """
name: a consort outside the head
seed: 7
start: 1805-06-12T10:00
position: {{lat_deg: 50.149, lon_deg: -5.032}}
region: channel-west
nation: britain
ship: {{file: data/ships/frigate-36.yaml, name: Amazon, heading_deg: 90}}
wind: {{from_deg: 0, knots: 12, gustiness: 0.0, variability: 0.0}}
ports: [falmouth, plymouth, brest]
ships:
  - id: medusa
    description: frigate
    name: Medusa
    nation: britain
    position: {{lat_deg: 50.120, lon_deg: {lon}}}
    goal: in company with the ship
    intent: cruise off the Lizard within 10 miles
    heading_deg: 90
    squadron: channel
squadrons:
  - {{id: channel, name: the Channel squadron, kind: squadron, commander: the ship,
      members: [the ship, medusa], formation: line abreast, interval_cables: 4}}
"""


def _in_company(tmp_path, lon):
    from freesail.world.scenarios import load_scenario, make_scenario_world

    path = tmp_path / "company.yaml"
    path.write_text(IN_COMPANY.format(lon=lon), encoding="utf-8")
    w = make_scenario_world(load_scenario(path))
    w.submit("let go the best bower")
    w.run(60)
    return w, next(h for h in w.hulls.values() if h.ship.name == "Medusa")


def test_a_consort_whose_flagship_lies_behind_a_head_stands_round_to_her(tmp_path):
    """At anchor inside Falmouth, the Medusa outside St Anthony's Head, in our squadron: four hours
    on she was five miles off, holding the course she had. She steers for where we were."""
    w, medusa = _in_company(tmp_path, -4.965)
    w.run(600)
    off = bearing_and_distance(medusa.position, w.position)
    held = medusa.ship.extra["station"]
    assert held["mind"]["behind"] and w.vessels.shut_in(w, medusa.position, 40.0, "the ship")
    lines = [e.text for e in medusa.log if e.kind == "station.lost"]
    assert lines and all(
        t.startswith("Keeping station on Amazon: she is shut in behind the land.") for t in lines
    )
    # the nearest that she will lie to the wind on the side we are, and no word of our place now
    turn = units.wrap_pi(math.radians(held["ordered"] - off[0]))
    assert abs(math.degrees(turn)) < 70.0
    assert not any("bears" in t for t in lines)
    w.run(3000)
    assert bearing_and_distance(medusa.position, w.position)[1] < 0.75 * off[1]


def test_our_deck_is_told_when_a_consort_shut_in_is_let_go(tmp_path):
    w, medusa = _in_company(tmp_path, -5.005)
    fid = f"sail:{medusa.vessel.id}"
    assert any(s.feature.id == fid for s in w.lookout.sightings)
    w.lookout._shut_in[fid] = w.lookout._sails_seen.pop(fid)
    w.lookout._announced[fid] = (w.clock.tick - sight.SHUT_IN_S) // 60
    lines = w.lookout._behind_the_land(w, {}, [])
    assert [t for _s, _k, t, _d in lines][0].endswith(" is out of sight.")
    assert not w.lookout.shut_in(medusa.vessel.id)


def _on_the_cells_lines(seed: int, places: int):
    """Lines of sight about Falmouth from eyes placed on the lines between cells, of each level, to
    the minute and to the tenth of it, each looking along them and across them and all but so."""
    step = GROUND.layer.step_sec / 3600.0
    rnd = random.Random(seed)
    for _ in range(places):
        size = step * rnd.choice([1, sight.MIDDLE, sight.COARSE])
        lat = round((49.9 + 90.0 + rnd.random() * 0.6) / size) * size - 90.0
        lon = round((180.0 - 5.9 + rnd.random() * 1.9) / size) * size - 180.0
        if rnd.random() < 0.3:
            lat, lon = round(lat * 600.0) / 600.0, round(lon * 600.0) / 600.0
        eye, miles = Position(lat, lon), rnd.choice([0.01, 0.5, 3.0, 12.0])
        for bearing in (0.0, 90.0, 180.0, 270.0, rnd.uniform(0.0, 360.0)):
            for off in (-1e-7, 0.0, 1e-7):
                there = destination(eye, bearing + off, miles * units.NAUTICAL_MILE)
                if off == 0.0:  # along the line to the last figure
                    there = Position(lat, there.lon_deg) if bearing in (90.0, 270.0) else there
                    there = Position(there.lat_deg, lon) if bearing in (0.0, 180.0) else there
                yield eye, there, bearing_and_distance(eye, there)[1] / units.NAUTICAL_MILE


def test_an_eye_on_a_cells_line_is_answered_as_one_a_hairs_breadth_off_it():
    """Carried fault 704, grave: from 50 0 N, a line of the coarse cells, the game stopped for good
    with a division by nothing; and where the cell behind the eye held higher ground than the eye,
    a ship in plain sight was shut in by it."""
    asked = 0
    for eye, there, miles in _on_the_cells_lines(704, 400):
        hair = 1e-9  # a tenth of a millimetre, to each side of it
        about = [
            Position(eye.lat_deg + up * hair, eye.lon_deg + along * hair)
            for up in (-1, 1)
            for along in (-1, 1)
        ]
        for eye_m in (2.0, 20.0):
            here = GROUND.hides(eye, there, miles, eye_m, 1.5, 25.0, 1.0)
            beside = {GROUND.hides(a, there, miles, eye_m, 1.5, 25.0, 1.0) >= 25.0 for a in about}
            assert (here >= 25.0) in beside, (eye, there, eye_m, here)
            asked += 1
    assert asked > 10_000


def test_an_order_for_a_ship_at_fifty_north_does_not_stop_the_clock():
    from tests.test_own_company import order

    w = _world()
    w._position = Position(50.0, -5.115)
    w._geo_last = (w.ship_x, w.ship_y)
    order(
        w,
        'ship: a merchant brig "X" of Britain at 50 0 N 5 5.4 W, bound for Falmouth, intent: bound '
        "for Falmouth",
    )
    began = w.clock.tick
    w.run(120)
    assert w.clock.tick == began + 120 and w.vessels.find("X") is not None
