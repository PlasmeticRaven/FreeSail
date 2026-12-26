"""Truth 7-1129, carried fault 433: carried fault 381 left standing in an older checkpoint. A model
captain is seated again and has given no order yet; the older build did not tell her rules' captain,
who is marked as if nobody had the station, and trades with that captain's purse. As the checkpoint
is opened he is told. The marks are the same where the station was let go and he rightly has her:
that one is left commanding."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from freesail.agents import Harness, Reply
from freesail.agents import tools as T
from freesail.agents.agent import CAPTAIN
from freesail.agents.fake import Fake
from freesail.agents.harness import HER_CAPTAIN_TOLD
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from freesail.world.movement import with_a_captain_at_load, with_no_captain_at_load
from tests.test_between_hulls import _brig_alongside
from tests.test_captain import INTENT, captain_of_the_ship, scenario_world, seated
from tests.test_ship_lost_in_the_replay import ANOTHER, _held_by

MINUTES_25 = 1500


def _purse(world: World) -> float:
    return world.readings.value("purse")["pounds"]


def _marks(hull: Any) -> tuple[bool, bool, bool]:
    c = hull.captain
    return c.seated, c.stand_in, c.commands


def _told(report: Any) -> list[str]:
    return [ln for ln in report.words if "captain's station" in ln]


def _opened(world: World, path: Path) -> tuple[World, Any]:
    replay.save_to_file(world, path)
    game, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    return game, report


def _in_port(again: str = "") -> tuple[World, Harness]:
    """The Speedwell at Falmouth, bound to trade, with £6,000: her captain, a model, stood down;
    and seated again as an older build did it (its act has no word that he was told), as one did
    from there to package 152 (he was told, and that captain had the ship from his first order), or
    by a door of this one, from which he has her at once."""
    world = scenario_world(INTENT)
    h, _ = seated(world, captain_of_the_ship(then_silent=True), patience=10**6)
    h.save_fn = lambda *_: None
    world.run(30)
    h.door_act("stand_down", "to rest", "its own word")
    if again == "of old":
        h.model = Fake([lambda last, turns: Reply()], loop=True)
        h.door_act("reseat", "another", "mcp")
    elif again == "before package 152":
        h.model = Fake([lambda last, turns: Reply()], loop=True)
        h.door_act("reseat", "another", "mcp", note=HER_CAPTAIN_TOLD)
    elif again:
        h.reseat(Fake([lambda last, turns: Reply()], loop=True), identity="another", door="mcp")
        h.save_fn = lambda *_: None
    return world, h


def test_truth_7_1129_a_captain_seated_again_in_an_older_game_keeps_his_purse(tmp_path):
    world, h = _in_port("of old")
    assert not h.agent.released and _marks(world) == (False, False, True)  # the fault
    game, report = _opened(world, tmp_path / "older.json")
    assert _told(report) == [
        f"The {world.ship.name}'s captain's station is held, and an older build left it marked as "
        "held by nobody, so that the rules-based captain went on with her business. He stands in "
        "now till the first order, and neither trades nor sails her from port."
    ]
    assert _marks(game) == (True, True, True) and game.log.digest() == world.log.digest()
    game.run(MINUTES_25)
    assert _purse(game) == 6000 and not [e for e in game.log if e.kind.startswith("market.")]
    # the game saved from here has nothing left to mend; and alone, as another build's, it is
    # given by its acts, in which he was told, and is the same game
    path = tmp_path / "next.json"
    again, report = _opened(game, path)
    assert not _told(report) and _purse(again) == 6000
    replay.checkpoint_path(path).unlink()
    data = replay.load_file(path) | {"build": ANOTHER, "builds": [ANOTHER]}
    alike = replay.replay(data, ship_factory, road=replay.BY_ACTS)
    assert alike.log.digest() == game.log.digest() and _purse(alike) == 6000
    # and his first order takes the deck back, as it did
    said = T.call(game, CAPTAIN, "submit_order", {"text": "buy 10 tons of tin"})
    assert "Bought 10 tons" in said and _marks(game) == (True, False, False)


def test_truth_7_1129_where_the_station_was_let_go_her_own_captain_has_her_still(tmp_path):
    """The same marks, and nobody there: he does her business, as he should."""
    world, h = _in_port()
    assert h.agent.released and _marks(world) == (False, False, True)
    game, report = _opened(world, tmp_path / "let-go.json")
    assert not _told(report) and _marks(game) == (False, False, True)
    game.run(MINUTES_25)
    assert _purse(game) == 360


SEATED = {
    "seated by this build": ("by a door", (True, False, False)),  # she is his from his seating
    "seated before package 152": ("before package 152", (True, True, True)),
}


@pytest.mark.parametrize("who", ["nobody ever seated", "her officer alone", *SEATED])
def test_truth_7_1129_no_other_is_told_anything(who, tmp_path):
    if who in SEATED:
        world, _h = _in_port(SEATED[who][0])
    else:
        world = scenario_world(INTENT)
        if who == "her officer alone":
            _held_by(world, "officer of the watch", "our officer")
        world.run(30)
    was = _marks(world)
    assert was == (SEATED[who][1] if who in SEATED else (False, False, True))
    _header, raw = replay.read_checkpoint(
        replay.checkpoint_path(replay.save_to_file(world, tmp_path / "raw.json"))
    )
    assert not with_a_captain_at_load(raw) and not with_no_captain_at_load(raw)
    game, report = _opened(world, tmp_path / "game.json")
    assert not _told(report) and _marks(game) == was


@pytest.mark.parametrize("when", SEATED)
def test_truth_7_1129_nobody_trades_with_the_purse_of_one_seated_again(when):
    world, _h = _in_port(SEATED[when][0])
    world.run(MINUTES_25)
    assert _purse(world) == 6000 and not [e for e in world.log if e.kind.startswith("market.")]


@pytest.mark.parametrize("whose", ["a model's", "the player's"])
def test_truth_7_1129_a_prizes_captain(whose):
    """A model with a prize has her captain's station, and is told of as he is in this build as he
    goes into her; the player's own seat marks nobody."""
    from freesail.agents.seat import seat_player
    from freesail.world import prizes

    w, _vessel, x = _brig_alongside()
    watch = "officer of the watch"
    seat = _held_by(w, watch, "our officer") if whose == "a model's" else seat_player(w, watch)
    prizes._put_master(w, w.stations.holder(watch), w.own, x, {})
    assert seat.world is x and seat.station.name == CAPTAIN
    in_play = _marks(x)
    assert in_play[0] is (whose == "a model's")
    x.captain.seated = x.captain.stand_in = False  # as an older build left it
    assert len(with_a_captain_at_load(w)) == (whose == "a model's")
    assert _marks(x) == in_play
