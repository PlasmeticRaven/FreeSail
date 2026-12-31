"""Truth 7-998, carried fault 223: a save written by a station's own door loads from its
checkpoint. A harness's `world` is its hull, and the checkpoint was of what it was given: read
back, the World was built before the hull had one, and the game was replayed from its start."""

from __future__ import annotations

import contextlib
import io
from pathlib import Path
from types import SimpleNamespace

import pytest

from freesail.agents import Harness, Reply, SamplingPolicy
from freesail.agents.agent import officer
from freesail.agents.fake import Fake, call
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.hulls import at_rest
from tests.test_crews import hove_to_world


def _game(aboard: str, every: int = 300):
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
        hull,
        officer(SamplingPolicy.in_lockstep(every, "urgent"), world=hull),
        Fake([act], loop=True),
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
    if door != "the runner":
        assert game.name == "freesail-seed7-tick261.json"  # the game's, whichever ship is hers
    # the game as it stood, and then second by second the one that was sailed on
    for _ in range(301):
        assert back.clock.tick == w.clock.tick
        for hid, hull in w.hulls.items():
            assert back.hulls[hid].log.digest() == hull.log.digest(), (hid, w.clock.tick)
            assert back.hulls[hid].ship.dyn.heading == hull.ship.dyn.heading
        w.tick()
        back.tick()


def _desk(folder, said):
    from freesail.agents import remote

    desk = SimpleNamespace(saves_dir=folder, say=said.append)
    return remote.Desk._saver(desk, SimpleNamespace(saves=[]))


def _at_once(folder, said):
    """A save written where it is asked, in the middle of the second, as no door's is now."""

    def save(world, _reason):
        path, words = replay.save_and_say(world, folder / "at-once.json")
        with at_rest(world) as game:
            said.append(f"{game.log.digest()[:16]} {words}")
        return str(path)

    return save


HOUR = 3600
SAVES = Path(__file__).resolve().parent / "fixtures" / "saves"
STANDS_DOWN = Reply(calls=(call("stand_down", note="Off."),))


@pytest.mark.parametrize("followed", ["the frigate", "the brig"])
@pytest.mark.parametrize("aboard", ["the frigate", "the brig"])
def test_truth_7_998_a_station_that_stands_down_in_its_own_turn_leaves_the_game_played(
    aboard, followed, tmp_path
):
    """Its turn comes within its ship's own tick, in the middle of the World's second: here at
    eleven of the forenoon, with six bells still to strike and the log to heave aboard the other
    ship. A checkpoint of that began at the next second without them, and at noon the account was
    eight cables out. The save is written when the second is whole, and is the game played, taken
    from its checkpoint and replayed alike. The digest the door tells and the file's name are the
    game's, whichever ship is followed."""
    w, h = _game(aboard, every=HOUR - 61)  # her turn falls on the hour
    if followed == "the brig":
        w.follow("X")
        assert w.own is w.vessels.find("X").crew.own
    said = []
    h.save_fn = _desk(tmp_path, said)

    def act(last, turns):
        if "tool_results" in last:
            return Reply()
        return STANDS_DOWN if w.clock.tick >= HOUR else Reply(calls=(call("journal", note="W."),))

    h.model = Fake([act], loop=True)
    w.run(HOUR + 60 - w.clock.tick)
    assert h.agent.released and h.agent.released_tick == HOUR, h.agent.words()
    (game,) = tmp_path.glob("*.json")
    assert game.name == f"freesail-seed7-tick{HOUR}.json"
    (alone := tmp_path / "alone").mkdir()
    (alone / game.name).write_bytes(game.read_bytes())
    backs = []
    for path, how in ((game, "checkpoint"), (alone / game.name, "replay")):
        back, report = replay.load_report(path, ship_factory)
        assert report.how == how and back.clock.tick == HOUR, report.checkpoint
        assert not any("parted" in t or "differ" in t for t in report.words), report.words
        assert said[0].endswith(f"the log's digest is {back.log.digest()[:16]}."), said
        backs.append(back)
    for world in (w, *backs):
        world.run(HOUR + 1800 - world.clock.tick)
    for back in backs:
        for hid, hull in w.hulls.items():
            play = [(e.tick, e.kind, e.text) for e in hull.log]
            assert [(e.tick, e.kind, e.text) for e in back.hulls[hid].log] == play, hid
        ours = back.hulls["the ship"].log
        bells = [e for e in ours if e.kind == "clock.bell" and e.tick == HOUR]
        assert bells and "bells" in bells[0].text


@pytest.mark.parametrize("how", ["in its own turn", "by a door, between two ticks"])
def test_truth_7_998_a_station_stood_down_and_loaded_is_taken_again(how, tmp_path, monkeypatch):
    """The save is made while the reply that stands it down is being taken, and the checkpoint
    kept the mark of that: loaded, the station's next model was asked for nothing, ever."""
    from freesail.agents import remote

    w, h = _game("the frigate")
    said = []
    h.save_fn = _desk(tmp_path, said)
    if how == "in its own turn":
        # as a game this build would not replay unasked, whose one road is its checkpoint
        monkeypatch.setattr(replay, "_replays", lambda *_a, **_k: False)
        h.model = Fake([STANDS_DOWN], loop=True)
        w.run(400)
    else:
        h.model = remote.RemoteModel()
        w.run(400)
        assert h.open_sample is not None
        h.deliver(STANDS_DOWN)
    assert h.agent.released
    (game,) = tmp_path.glob("*.json")
    back, report = replay.load_report(game, ship_factory)
    assert report.how == "checkpoint", report.checkpoint
    asked = []
    for world in (w, back):
        world.run(w.clock.tick - world.clock.tick)
        signals = []
        model = remote.RemoteModel(lambda signals=signals: signals.append(1))
        again = world.agents["officer of the watch"]
        again.reseat(model, identity="another", door="runner")
        for _ in range(4):
            world.run(300)
            if again.open_sample is not None:
                again.deliver(Reply())
        asked.append((model.asked, len(signals)))
    assert asked[0] == asked[1] and asked[0][1] >= 4, asked


@pytest.mark.parametrize("saver", [_desk, _at_once], ids=["by a door", "at once"])
@pytest.mark.parametrize("aboard", ["the frigate", "the brig"])
def test_truth_7_998_a_save_in_a_second_keeps_its_checkpoint_where_it_has_no_other_road(
    aboard, saver, tmp_path, monkeypatch
):
    """A game this build would not replay unasked has nothing but its checkpoint: it is written,
    and loads, whichever ship the station is aboard. A door's is of the whole second, and has
    nothing to say of it; one written at once is a second short, and says so."""
    monkeypatch.setattr(replay, "_replays", lambda *_a, **_k: False)
    w, h = _game(aboard)
    said = []
    h.save_fn = saver(tmp_path, said)
    h.model = Fake([STANDS_DOWN], loop=True)
    w.run(400)
    (game,) = tmp_path.glob("*.json")
    back, report = replay.load_report(game, ship_factory)
    assert report.how == "checkpoint", report.checkpoint
    assert back.log.digest()[:16] in said[0]
    short = saver is _at_once
    assert said[0].endswith(SHORT) is short and (SHORT in report.words) is short


SHORT = (
    "It was made in the middle of a second. What the other ships had still to do in that second "
    "(a bell, a heave of the log, a standing order due then) is not in it, and the game loaded "
    "goes on without it."
)


def test_truth_7_998_a_save_a_second_short_says_so_at_the_save_and_at_the_load(tmp_path):
    """The lead's reader's case: an older build's game, which this one replays only when asked,
    a brig put in it and her captain stood down on the hour. The frigate's six bells are not in
    the save, and everything looked right. (Written at once, as every door's was then.)"""
    import gzip
    import json

    from freesail.agents.agent import captain
    from freesail.ui.console import loaded_words
    from freesail.world.crews import station_world

    kept = SAVES / "m5c-c-37d-officer-tick5400.json"
    w, _report = replay.load_report(kept, ship_factory)
    for order in (
        'ship: a merchant brig "X" of Britain at 48 37 N 5 02 W, bound for Falmouth',
        'ship "X": intent bound for Falmouth',
    ):
        assert w.world_order(order).data["result"] == "done"
    _vessel, brig = station_world(w, "X")
    served = []

    def act(last, turns):
        served.append(str([t.content for t in turns]))
        if "tool_results" in last or w.clock.tick < 2 * HOUR:
            return Reply()
        return STANDS_DOWN

    every = SamplingPolicy.in_lockstep(2 * HOUR - w.clock.tick, "urgent")
    h = Harness(brig, captain(every, 3600, world=brig), Fake([act], loop=True))
    h.model_name, h.door = "the fake", "runner"
    said = []
    h.save_fn = _at_once(tmp_path, said)
    h.start()
    w.run(2 * HOUR - w.clock.tick)
    assert h.agent.released and h.agent.released_tick == 2 * HOUR, h.agent.words()
    (game,) = tmp_path.glob("*.json")
    with gzip.open(game.with_suffix(".checkpoint")) as f:
        assert json.loads(f.readline())["second_short"] is True
    back, report = replay.load_report(game, ship_factory)
    assert report.how == "checkpoint"
    back.load_report = report
    assert said[0].endswith(SHORT) and SHORT in loaded_words(back, str(game))

    def bells(world):
        return [e for e in world.log if e.kind == "clock.bell" and e.tick == 2 * HOUR]

    assert bells(w) and not bells(back)  # what the line says is not in it
    assert not any("middle of a second" in e.text for e in [*w.log, *brig.log, *back.log])
    assert not any("middle of a second" in t for t in served)
    # and one made between two seconds has no such mark
    replay.save_and_say(w, tmp_path / "whole.json")
    with gzip.open(tmp_path / "whole.checkpoint") as f:
        assert "second_short" not in json.loads(f.readline())
