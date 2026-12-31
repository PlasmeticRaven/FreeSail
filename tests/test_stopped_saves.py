"""Truth 7-998, where the clock's guard (`core.fault`) and the saves meet: what a save of a game
stopped by a fault is, and one written inside the second that stopped it."""

from __future__ import annotations

from pathlib import Path

import pytest

from freesail.agents import Harness, Reply, SamplingPolicy
from freesail.agents.agent import watcher
from freesail.agents.fake import Fake, call
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.fault import player_words
from freesail.core.world import World
from tests.test_clock_fault import SAID, SAVED_WORDS, Broken, frigate_world, raises, tick_breaks

SAVES = Path(__file__).resolve().parent / "fixtures" / "saves"
SLOWER = "A stopped game has no checkpoint, so it will be slower to load."


def _stopped(world, monkeypatch) -> None:
    with monkeypatch.context() as m:
        m.setattr(world.ship, "step", raises)
        tick_breaks(world)


def test_truth_7_998_a_stopped_games_save_says_both_things_and_is_whole(monkeypatch, tmp_path):
    w = frigate_world()
    w.run(90)
    _stopped(w, monkeypatch)
    path, alone = replay.save_and_say(w, tmp_path / "game.json")
    assert alone == SLOWER
    assert player_words(w.fault).endswith(
        "'save NAME' keeps the game as it stood before it, and the save loads as any other."
    )
    held = replay.load_file(path)
    assert held["end_tick"] == 90 and held["log_end"]  # of a whole second, and held to its end
    back, report = replay.load_report(path, ship_factory)
    assert report.how == "replay" and back.clock.tick == 90
    assert back.log.digest() == w.log.digest()


def test_truth_7_998_an_older_builds_game_that_stops_keeps_its_older_pair(monkeypatch, tmp_path):
    """A game this build replays only when asked, stopped by a fault, has no checkpoint and
    would not load unasked: over an older save it is refused, and that pair stands; under a new
    name it is written, and what it wants is said."""
    kept = SAVES / "m5c-c-37d-officer-tick5400.json"
    w, _report = replay.load_report(kept, ship_factory)
    game = replay.save_to_file(w, tmp_path / "game.json")
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    w.run(5)
    _stopped(w, monkeypatch)
    assert player_words(w.fault).endswith(
        "'save NAME', under a new name, keeps the game as it stood before it, and the save loads "
        "only by a replay you ask for."
    )
    with pytest.raises(OSError) as refused:
        replay.save_to_file(w, game)
    assert refused.value.strerror == (
        "a stopped game has no checkpoint, and without it this game would not load unasked; the "
        "older save stands"
    )
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before
    path, alone = replay.save_and_say(w, tmp_path / "new.json")
    assert alone == (
        "A stopped game has no checkpoint. It will load only by a replay you ask for, and may "
        f'not come back as you played it: add --load "{path}" --replay-anyway to the line that '
        "starts the game."
    )
    assert not replay.checkpoint_path(path).exists()
    assert replay.load_report(path, ship_factory, replay_anyway=True)[0].clock.tick == 5405


def test_truth_7_998_the_page_says_both_of_a_stopped_game(monkeypatch, tmp_path):
    from freesail.ui.server import Driver

    w = frigate_world()
    d = Driver(w)
    monkeypatch.chdir(tmp_path)
    w.run(10)
    _stopped(w, monkeypatch)
    said = d.save("kept")
    assert said.text.endswith(SAVED_WORDS)  # in the ship's log
    assert said.data["alone"] == SLOWER  # beside it, for the player
    assert SLOWER not in said.text


def test_truth_7_998_a_save_inside_the_second_that_breaks_has_no_checkpoint(monkeypatch, tmp_path):
    """A station stands down in its own turn, saving as it goes, and a later part of the same
    second raises (carried fault 236). Its save has no checkpoint of the half-done second; and
    the next, of the stopped game, is of the whole second before, the mark of the second gone."""
    w = frigate_world()
    seen = []

    def act(last, turns):
        if "tool_results" in last or w.clock.tick < 60:
            return Reply()
        return Reply(calls=(call("stand_down", note="Off."),))

    h = Harness(
        w, watcher(SamplingPolicy.in_lockstep(60, "urgent"), world=w), Fake([act], loop=True)
    )
    h.model_name, h.door = "the fake", "runner"
    h.save_fn = lambda world, _why: seen.append(
        replay.save_and_say(world, tmp_path / "within.json")
    )
    h.start()
    w.run(59)
    whole = World._second

    def whole_and_raises(self):
        whole(self)
        if self.is_followed:
            raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", whole_and_raises)
        tick_breaks(w)
    ((path, said),) = seen
    assert "in the middle of a second" in said and not replay.checkpoint_path(path).exists()
    assert "log_end" not in replay.load_file(path)
    after = replay.load_file(replay.save_to_file(w, tmp_path / "after.json"))
    assert after["end_tick"] == 59 and after["log_end"]


def test_truth_7_998_a_nobodys_journal_has_nothing_of_the_broken_second(monkeypatch):
    """A nobody's journal is its station's own, and is in no list of the game's once a named man
    has the station: what was written in it in the broken second is taken out all the same."""
    w = frigate_world()
    every = SamplingPolicy.in_lockstep(300, "urgent")
    h = Harness(w, watcher(every, world=w), Fake([Reply()], loop=True))
    h.model_name, h.door = "the fake", "runner"
    h.start()
    h.note("Before it.")
    w.run(5)
    h.door_act("stand_down", "the driver stopped", "the door")
    man = w.stations.holder("officer of the watch")
    w.submit("tell the officer of the watch to mind the glass")  # so he has a journal of his own
    e = w.world_order(f'person: "{man.name}" comes aboard as watcher')
    assert e.data["result"] == "done", e.text
    w.submit("tell the watcher to mind the glass")
    h.reseat(Fake([Reply()], loop=True), identity="another", door="runner")
    listed = [*w.agent_journals.values(), *w.person_journals.values()]
    assert not any(h.journal is j for j in listed)

    def writes_and_raises(*_a, **_k):
        h.note("Of the broken second.")
        raise Broken(SAID)

    monkeypatch.setattr(w.ship, "step", writes_and_raises)
    tick_breaks(w)
    texts = [e.text for e in h.journal.entries]
    assert "Before it." in texts and "Of the broken second." not in texts
