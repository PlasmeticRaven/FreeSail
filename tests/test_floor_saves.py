"""The floor of waking in a save (package 139; truth 7-1057): a game played on this build
with stations standing by on the floor, with a clause and through an action in sight, saved,
loaded, saved again and loaded again is the same game; and it replays by its inputs to the
same log.

Everything that happens here comes from the game's own inputs (orders and the owner's world
orders), so that a replay makes it again; no line is written by the test's hand.
"""

from __future__ import annotations

import json

import pytest

from freesail.agents.agent import officer, watcher
from freesail.api.session import ship_factory
from freesail.core import replay as replay_mod
from tests.test_floor_of_waking import an_action_in_sight, firing_lines, seat, the_frigate, wakes


def _a_game_on_the_floor():
    """The frigate with an officer of the watch (the deck his, a span of his own asked for
    a thing that goes on) and a watcher (the floor lowered), a sail put on the sea and
    sighted, and sail made: notable lines that wake the one and not the other."""
    w = the_frigate()
    deck = seat(w, "eight bells; keep me told every 2 minutes", make=officer)
    deck.give_deck()
    low = seat(w, "eight bells; not to be called for less", make=watcher)
    w.run(5)
    w.world_order(
        'ship: a merchant brig "Ann" of Britain at 49 32 N 5 31 W, bound for Falmouth', "the test"
    )
    w.run(200)
    w.submit("set the royals")
    w.run(400)
    return w, deck, low


def test_truth_7_1057_a_game_on_the_floor_saved_and_loaded_twice_is_the_same_game(tmp_path):
    w, deck, low = _a_game_on_the_floor()
    assert wakes(deck), "the officer was never woken: the scene is empty"
    assert not [r for _, r in wakes(low) if r.startswith("a notable event")]
    first = replay_mod.save_to_file(w, tmp_path / "floor.json")
    digest = w.log.digest()
    loaded, report = replay_mod.load_report(first, ship_factory)
    assert report.how == "checkpoint", report.words
    assert loaded.clock.tick == w.clock.tick and loaded.log.digest() == digest
    # the stand-bys came through with their clauses
    by = {name: h.agent.stand_by for name, h in loaded.agents.items()}
    assert by["officer of the watch"].told == 120 and not by["officer of the watch"].lowered
    assert by["watcher"].lowered and by["watcher"].told is None
    # carried on, the loaded game is the game that was never saved
    w.submit("take in the royals")
    loaded.submit("take in the royals")
    w.run(600)
    loaded.run(600)
    assert loaded.log.digest() == w.log.digest()
    second = replay_mod.save_to_file(loaded, tmp_path / "floor-again.json")
    again, report = replay_mod.load_report(second, ship_factory)
    assert report.how == "checkpoint" and report.words == []
    assert again.clock.tick == w.clock.tick and again.log.digest() == w.log.digest()


def test_truth_7_1057_and_it_replays_by_its_inputs_to_the_same_log(tmp_path):
    w, deck, low = _a_game_on_the_floor()
    path = replay_mod.save_to_file(w, tmp_path / "floor.json", checkpoint=False)
    copy = replay_mod.replay(json.loads(path.read_text()), ship_factory)
    assert copy.clock.tick == w.clock.tick and copy.log.digest() == w.log.digest()


@pytest.fixture(scope="module")
def an_action_saved(tmp_path_factory):
    w, third, h, t0 = an_action_in_sight("eight bells", run=False)
    w.run(200)
    path = replay_mod.save_to_file(w, tmp_path_factory.mktemp("floor") / "action.json")
    return w, third, h, t0, path


def test_truth_7_1057_an_action_in_sight_saved_in_its_midst_goes_on_the_same(an_action_saved):
    """The firing a third ship has seen is the lookout's own state and the things that go
    on a station's: both are in the checkpoint, so the game loaded in the midst of the
    action writes the same lines and wakes the same station at the same ticks."""
    w, third, h, t0, path = an_action_saved
    assert firing_lines(third, t0)
    loaded, report = replay_mod.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    assert loaded.log.digest() == w.log.digest()
    w.run(500)
    loaded.run(500)
    assert loaded.log.digest() == w.log.digest()
    hull = next(x for x in loaded.hulls.values() if x.id == third.id)
    assert [e.text for e in firing_lines(hull, t0)] == [e.text for e in firing_lines(third, t0)]
    assert hull.log.digest() == third.log.digest()
