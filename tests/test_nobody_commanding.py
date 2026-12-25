"""Truth 7-1128, carried fault 425: a ship left with nobody to command her by an older build. A
model captain had let his station go aboard another ship, and his own was not told (carried fault
391): her rules' captain was marked as held for good, in play and in the checkpoint, and in a day
beside the player she drifted on to the Lizard. As such a checkpoint is opened he is told; and one
whose station anybody has is let alone."""

from __future__ import annotations

import gzip
from pathlib import Path
from typing import Any

import pytest

from freesail.agents import Harness, Reply, SamplingPolicy
from freesail.agents import tools as T
from freesail.agents.agent import CAPTAIN, captain
from freesail.agents.fake import Fake
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from freesail.world.movement import with_no_captain_at_load
from tests.test_between_hulls import _brig_alongside, _run_until

# Of gate m8a's making (a945f8c2): the X's captain, a model, aboard the Amazon by his boat, stood
# down there; the X held hove to by the director for a watch, six cables off, on the way to Falmouth
OF_M8A = Path(__file__).parent / "fixtures" / "saves" / "m8a-captain-let-go-on-a-visit.json"
HOUR = 3600


def _opened(path: Path) -> tuple[World, Any, Any]:
    game, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    return game, report, game.vessels.find("X").crew


def _marks(hull: Any) -> tuple[bool, bool, bool]:
    c = hull.captain
    return c.seated, c.stand_in, c.station_paused


def _told(report: Any) -> list[str]:
    return [ln for ln in report.words if "nobody commanded her" in ln]


def _silent() -> Fake:
    return Fake([Reply()], loop=True)


def test_truth_7_1128_a_ship_an_older_build_left_uncommanded_is_commanded_again(tmp_path):
    """It is said by the load and not in her log, which is the one saved; and once, for the game
    saved from here has nothing left to mend."""
    with gzip.open(replay.checkpoint_path(OF_M8A), "rb") as f:
        assert b"captain, of the x, aboard the amazon" in f.read()
    _header, as_saved = replay.read_checkpoint(replay.checkpoint_path(OF_M8A))
    hers = as_saved.vessels.find("X").crew
    assert _marks(hers) == (True, False, False)  # the fault, as the older build left it
    game, report, x = _opened(OF_M8A)
    assert _told(report) == [
        "The X's captain's station was let go in an older build, which left it marked as held, and "
        "nobody commanded her. The rules-based captain has her again."
    ]
    assert _marks(x) == (False, False, False)
    assert x.log.digest() == hers.log.digest() and game.log.digest() == as_saved.log.digest()
    assert not any("parted" in ln for ln in report.words)
    replay.save_to_file(game, tmp_path / "next.json")
    again, report, y = _opened(tmp_path / "next.json")
    assert not _told(report) and _marks(y) == (False, False, False)
    assert not with_no_captain_at_load(again)


def test_truth_7_1128_she_goes_on_her_way_and_is_not_on_the_shore_in_a_day():
    """The trial that made it grave: kept near, by the driver's following her, she took the ground
    near the Lizard twenty-two hours on, with nobody to give her an order."""
    game, _report, x = _opened(OF_M8A)
    game.follow("X")
    game.run(5 * HOUR)  # (the director's hold is for a watch)
    assert x.captain.commands and x.captain.state == "on passage"
    game.run(19 * HOUR)
    aground = [e.text for e in x.log.all() if e.kind == "ship.aground"]
    assert not aground, aground


def _visiting() -> tuple[World, Any, Harness]:
    """The X's captain, a model, aboard the Amazon as a visitor, his station his."""
    w, _vessel, x = _brig_alongside()
    h = Harness(x, captain(SamplingPolicy.in_lockstep(300, "urgent"), world=x), _silent())
    h.model_name, h.door, h.save_fn = "her captain", "runner", lambda *_: None
    h.start()
    him = x.people.captain
    assert x.submit("send the boat to the Amazon with the captain").kind != "order.rejected"
    _run_until(w, lambda: him.hull == w.own.id and not x.dealings.boat.away, 2.0)
    assert h.visiting
    return w, x, h


def _paused(h: Harness) -> None:
    h.pause("a test")


def _lent(h: Harness) -> None:
    T.call(h.world, CAPTAIN, "hand_over", {"note": "to sleep"})


def _door_silent(h: Harness) -> None:
    h._lose_deck("silent", "no reply for an hour")


@pytest.mark.parametrize("how", [None, _paused, _lent, _door_silent])
def test_truth_7_1128_a_station_that_somebody_has_is_let_alone(how, tmp_path):
    """Aboard her, and paused, or silent, or his deck lent."""
    w, _vessel, x = _brig_alongside()
    h = Harness(x, captain(SamplingPolicy.in_lockstep(300, "urgent"), world=x), _silent())
    h.model_name, h.door, h.save_fn = "her captain", "runner", lambda *_: None
    h.start()
    w.run(5)
    if how is not None:
        how(h)
    was = _marks(x)
    assert was[0] and was[1:] == (how is not None, how is _paused)
    replay.save_to_file(w, tmp_path / "held.json")
    _game, report, y = _opened(tmp_path / "held.json")
    assert _marks(y) == was and not _told(report)


def _stands_down(h: Harness) -> None:
    h.door_act("stand_down", "to rest", "its own word")


def _leaves(h: Harness) -> None:
    h.door_act("leave", "enough", "its own word", final=True)


def _taken_again(h: Harness) -> None:
    _stands_down(h)
    h.reseat(_silent(), identity="another", door="runner")


def test_truth_7_1128_this_build_leaves_no_ship_so(tmp_path):
    """No new leak is hidden: of a captain away on a visit, his station kept, or let go there in
    whatever way, or taken again, the checkpoint as it is read has the mark that is so."""
    w, x, h = _visiting()
    for n, act in enumerate((None, _stands_down, _taken_again, _leaves)):
        if act is not None:
            if h.agent.released:
                h.reseat(_silent(), identity="another", door="runner")
            act(h)
            h.save_fn = lambda *_: None
            w.run(5)
        path = tmp_path / f"{n}.json"
        replay.save_to_file(w, path)
        _header, raw = replay.read_checkpoint(replay.checkpoint_path(path))
        hers = raw.vessels.find("X").crew
        assert hers.captain.seated is (not h.agent.released), act
        assert not with_no_captain_at_load(raw), act
        _game, report, y = _opened(path)
        assert not _told(report) and _marks(y) == _marks(x), act


def test_truth_7_1128_the_player_as_a_prizes_captain_has_her():
    """The player's seat goes into a prize with them as a model's does: told by whose post it is,
    and not by who sits."""
    from freesail.agents.seat import seat_player
    from freesail.world import prizes

    w, _vessel, x = _brig_alongside()
    seat = seat_player(w, "officer of the watch")
    prizes._put_master(w, w.stations.holder("officer of the watch"), w.own, x, {})
    assert seat.world is x and seat.station.name == CAPTAIN
    x.captain.seated = True
    assert not with_no_captain_at_load(w) and x.captain.seated
    seat.agent.state = "released"
    assert with_no_captain_at_load(w) and not x.captain.seated
