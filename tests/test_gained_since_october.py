"""Truth 7-1132, carried fault 438: two things the game has gained since October, which the register
of such things had not (`core.gained`): the regions the sea's business has peopled (package 72), and
the ship's own hold of her boat (package 84). A checkpoint without them opened, and stopped in its
first minute."""

from __future__ import annotations

from typing import Any

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.gained import give_what_is_missing
from freesail.core.world import World
from freesail.world.ports import Ports
from tests.test_business import world_with
from tests.test_ports import CARRICK_ROAD, at_anchor_in


def _older(world: World, tmp_path: Any) -> World:
    replay.save_to_file(world, tmp_path / "older.json")
    game, report = replay.load_report(tmp_path / "older.json", ship_factory)
    assert report.how == "checkpoint", report.words
    return game


@pytest.mark.parametrize("since", [False, True], ids=["in her region", "come to another since"])
def test_truth_7_1132_the_business_knows_the_region_it_was_begun_in(since, tmp_path):
    """It was peopled once, and is not peopled again as if the player came to it now. Another that
    they had come to since, which the business did not follow them to then, is: once, as it is
    today."""
    w = world_with("on")
    here = w.business.region
    begun_in = "biscay-north" if since else here
    w.business.region = begun_in
    w.squadrons.sets.clear()  # (nor did October's draw any)
    del vars(w.business)["regions_entered"], vars(w.business)["looked_at"]  # an October business
    game = _older(w, tmp_path)
    assert game.business.regions_entered == [begun_in] and game.business.looked_at == set()
    drawn = len(game.business.drawn)
    game.run(180)
    assert game.fault is None
    assert game.business.regions_entered == ([begun_in, here] if since else [here])
    assert (len(game.business.drawn) > drawn + 5) is since


def _october_boat(world: World) -> Any:
    """The boat away on her errand, her work having hold of the ports, as it had before they were
    parted: what is left of that object has nothing of the ship's in it."""
    (work,) = [i for i in world.ship.extra["evolutions"].instances if i.evo.id == "send_boat"]
    assert work.script.ports is world.dealings
    husk = Ports.__new__(Ports)
    husk.world, husk.ports = world, world.ports.ports
    work.script.ports = husk
    return work


def test_truth_7_1132_a_boat_away_is_her_ships_still(tmp_path):
    w = at_anchor_in(CARRICK_ROAD)
    assert w.submit("send the boat ashore").kind != "order.rejected"
    w.run(300)
    assert w.dealings.boat.away
    _october_boat(w)
    game = _older(w, tmp_path)
    (work,) = [i for i in game.ship.extra["evolutions"].instances if i.evo.id == "send_boat"]
    assert work.script.ports is game.dealings
    for _ in range(180):
        game.run(60)
        if not game.dealings.boat.away:
            break
    assert game.fault is None and not game.dealings.boat.away  # she is back


def test_truth_7_1132_a_game_of_today_is_given_nothing():
    w = world_with("on")
    was = list(w.business.regions_entered), set(w.business.looked_at)
    w.business.looked_at.add("ship-9")
    assert give_what_is_missing(w) == []
    assert (w.business.regions_entered, w.business.looked_at) == (was[0], was[1] | {"ship-9"})
