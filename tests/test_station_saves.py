"""Truth 7-998, carried fault 223: a save written by a station's own door loads from its
checkpoint. A harness's `world` is its hull, and the checkpoint was of what it was given: read
back, the World was built before the hull had one, and the game was replayed from its start."""

from __future__ import annotations

import contextlib
import io
from types import SimpleNamespace

import pytest

from freesail.agents import Harness, Reply, SamplingPolicy
from freesail.agents.agent import officer
from freesail.agents.fake import Fake, call
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_crews import hove_to_world


def _game(aboard: str):
    """The frigate and a brig, crewed; an officer who writes a note a turn aboard one of them."""
    w = hove_to_world()
    w.world_order(
        'ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth, intent: '
        "bound for Falmouth"
    )
    w.run(61)
    hull = w if aboard == "the frigate" else w.vessels.find("X").crew

    def act(last, turns):
        return Reply() if "tool_results" in last else Reply(calls=(call("journal", note="Well."),))

    h = Harness(
        hull, officer(SamplingPolicy.in_lockstep(300, "urgent"), world=hull), Fake([act], loop=True)
    )
    h.model_name, h.door = "the fake", "runner"
    h.start()
    w.run(200)
    return w, h


def _by_the_runner(tmp_path):
    from freesail.agents import repl

    return repl._save_fn(str(tmp_path / "game.json"))


def _by_the_desk(tmp_path):
    from freesail.agents import remote

    return remote.Desk._saver(
        SimpleNamespace(saves_dir=tmp_path, say=lambda _line: None), SimpleNamespace(saves=[])
    )


def _by_default(tmp_path):
    from freesail.agents import remote

    desk = SimpleNamespace(saves_dir=tmp_path, say=lambda _line: None)
    return lambda world, reason: remote.Desk._default_save(desk, world, reason)


def _by_the_console(tmp_path):
    from freesail.ui import console

    saver = console.station_watcher(hove_to_world(), "fake", out=io.StringIO()).save_fn

    def save(world, reason):  # it saves in the folder the game was started in
        with contextlib.chdir(tmp_path):
            return saver(world, reason)

    return save


DOORS = {
    "the runner": _by_the_runner,
    "a seat at the desk": _by_the_desk,
    "the desk": _by_default,
    "the console's watcher": _by_the_console,
}


@pytest.mark.parametrize("aboard", ["the frigate", "the brig"])
@pytest.mark.parametrize("door", DOORS)
def test_truth_7_998_a_stations_own_save_loads_from_its_checkpoint_and_sails_on(
    door, aboard, tmp_path
):
    w, h = _game(aboard)
    h.save_fn = DOORS[door](tmp_path)
    h.stand_down("the driver stopped", by="the door")  # the save comes last
    (game,) = tmp_path.glob("*.json")
    back, report = replay.load_report(game, ship_factory)
    assert report.how == "checkpoint", report.checkpoint
    # the game as it stood, and then second by second the one that was sailed on
    for _ in range(301):
        assert back.clock.tick == w.clock.tick
        for hid, hull in w.hulls.items():
            assert back.hulls[hid].log.digest() == hull.log.digest(), (hid, w.clock.tick)
            assert back.hulls[hid].ship.dyn.heading == hull.ship.dyn.heading
        w.tick()
        back.tick()
