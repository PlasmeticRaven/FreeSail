"""The beating book of a rules captain, and his fixes in pilot water (carried faults 570, 598
and 601).

OLD: a pilot's hail was answered on passage alone, and his boat bore away from a captain who was
on a board; the order of the offing was fired the second after the book was loaded, whichever
board she was on, and put her about to stand in; and a king's ship, a cruiser and a commodore's
fixed their place in pilot water once a glass, and a merchant every five minutes.
"""

from __future__ import annotations

import math
import re
from datetime import datetime

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import captains as C

DOCTRINES = (
    "merchant packet indiaman privateer prize-master kings-ship cruiser revenue commodore".split()
)


def _named(role: str, state: str) -> dict[str, str]:
    lines = C.load_doctrine(role).books[state]
    return {re.search(r'"([^"]+)"', line).group(1): line for line in lines}


@pytest.mark.parametrize("role", DOCTRINES)
def test_he_answers_the_pilot_on_a_board_as_on_passage(role):
    """In the same words in the two books. The order that heaves her to when the pilot asks to be
    put off is the passage's alone: on a board that stands out he asks it of her in the middle of
    his pilotage."""
    passage, beating = _named(role, "on passage"), _named(role, "beating")
    for name in ("the pilot boards", "the pilot aboard", "the pilot off"):
        assert beating.get(name) == passage.get(name)
    assert ("the pilot boards" in passage) is (role != "commodore")
    assert "the pilot put off" not in beating


def test_in_pilot_water_every_captain_bound_to_a_port_fixes_her_every_five_minutes():
    """In the same words, but for the revenue cutter's, who keeps a station on her own coast."""
    said = {role: _named(role, "on passage").get("pilot water") for role in DOCTRINES}
    assert said.pop("revenue") is None
    assert len(set(said.values())) == 1
    assert "every 5 minutes, if the distance to {road} is under 14 miles" in said["merchant"]


@pytest.fixture(scope="module")
def brig():
    """A naval brig bound in to Falmouth by her own captain, on a board off the Dodman, the wind
    north."""
    w = make_world(
        7,
        "data/ships/brig.yaml",
        Scenario(
            start_time=datetime(1805, 6, 14, 9, 0),
            wind_from_deg=350.0,
            wind_speed_kn=12.0,
            gustiness=0.0,
            variability=0.0,
            region="channel-west",
            ports=["falmouth"],
            position={"lat_deg": 50.07, "lon_deg": -4.97},
            ship_heading_deg=70.0,
            ship_speed_kn=4.0,
        ),
    )
    w.submit("set plain sail")
    w.captain.set_intent("bound for Falmouth")
    w.run(120)
    w.captain._enter("beating")
    return w


@pytest.mark.parametrize(
    ("board", "land", "spent"),
    [
        ("the board that stands in", 20.0, False),
        ("the board that stands off", 120.0, True),
        ("the land under her lee on either", 0.0, True),
    ],
)
def test_the_offing_is_spent_on_the_board_that_stands_off(brig, board, land, spent, monkeypatch):
    """The land a mile off, so many degrees from her head away from the wind, when his book is
    loaded for a new leg. On the board that stands in to it he goes about for it at once, as he
    did; on the other, not till she has been clear of it and it is near again."""
    p = C.Perception.read(brig)
    lee = math.copysign(1.0, units.wrap_pi(math.radians(p.heading_deg - p.wind_from_deg)))
    if "either" in board:
        bears = p.wind_from_deg + 180.0
    else:
        bears = p.heading_deg + lee * land
    near = {"metres": units.NAUTICAL_MILE, "bearing": units.point_name(math.radians(bears % 360))}
    monkeypatch.setattr(brig.lookout, "nearest_land", lambda heading: near)
    brig.readings._cache.clear()
    brig.captain._reload_leg_book()
    assert brig.standing.book.get("the offing").armed is not spent


@pytest.mark.slow
def test_on_a_board_she_takes_the_pilot_at_his_first_hail(brig):
    """OLD: the cutter hailed twice, was not answered, and bore away for the outer road, and no
    pilot came off for six hours."""
    brig.run(6300 - brig.clock.tick)
    log = [(e.tick, e.kind) for e in brig.log if e.kind.startswith("port.pilot")]
    assert brig.captain.state == "beating"
    assert [kind for _, kind in log[:3]] == [
        "port.pilot_hail",
        "port.pilot_answered",
        "port.pilot_aboard",
    ]
    assert log[1][0] == log[0][0]
