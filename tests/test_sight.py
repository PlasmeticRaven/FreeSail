"""Truth 7-1155: one rule for whether a ship is seen (package 154, step 1), `freesail.world.sight`.

The far captain's look, the awake lookout's and the doubt of a ship put into the world by order
give one answer at the reach's edge, by day, in thick weather, by night and for a boat; and the
horizon of two heights is worked out for a ship in `sight.py` alone.
"""

from __future__ import annotations

import ast
import math
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import orders, sight
from freesail.world import ships as S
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


def _put(world, name: str, pos: Position):
    spec = {
        "description": "merchant brig",
        "name": name,
        "nation": "britain",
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
    ],
)
def test_every_looker_has_one_answer_at_the_reachs_edge(light, visibility_nm, boat_nm):
    w = _world(10 if light == "day" else 23)
    assert (w.daylight == "day") == (light == "day")
    w.conditions = SimpleNamespace(visibility_nm=visibility_nm)
    looker = _put(w, "Looker", OPEN_WATER)
    other = _put(w, "Other", OPEN_WATER)
    other.seen_within_nm = boat_nm
    # the sum by hand, in the test's own words
    edge = min(
        2.08 * (math.sqrt(looker.eye_m) + math.sqrt(other.height_m)),
        visibility_nm,
        boat_nm if boat_nm is not None else math.inf,
        1.0 if light == "night" else math.inf,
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
        rule = sight.sees(
            looker.eye_m, other.height_m, nm, visibility_nm, w.daylight, other.seen_within_nm
        )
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


def test_no_weather_known_leaves_the_horizon():
    assert sight.reach_nm(25.0, 16.0, None, "day") == pytest.approx(2.08 * 9.0)


def test_the_horizon_of_two_heights_is_worked_out_in_one_place():
    """No looker keeps a sum of its own again: `geo.horizon_nm` is called by the rule, and by the
    chart for its marks, land and lights (package 78a's second step). `sea.py` has a horizon of
    its own name, the sea's under one eye."""
    callers = set()
    for path in sorted((ROOT / "freesail").rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call):
                name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
                if name == "horizon_nm":
                    callers.add(path.relative_to(ROOT).as_posix())
    assert callers == {"freesail/world/chart.py", "freesail/world/sight.py"}
