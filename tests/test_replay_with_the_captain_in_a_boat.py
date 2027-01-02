"""Carried fault 656 (the door's reader on abb550de2; package 151): another build's save, opened
by its journal while the captain is in a boat, left his ship's stations driven by the replay for
good. The replay handed the stations of the save's first block back to the game by the hull the
drivers followed, which was his boat, and not by the game's first ship."""

from __future__ import annotations

import pytest

from freesail.agents.agent import officer
from freesail.core import replay
from freesail.world import boats as B
from tests.test_boat_command import Bid
from tests.test_crews import hove_to_world
from tests.test_ship_lost_in_the_replay import _loaded, _saved


@pytest.mark.parametrize("in_the_boat", [True, False], ids=["in her launch", "aboard"])
def test_656_his_ships_stations_are_handed_back_when_the_replay_ends_with_him_in_a_boat(
    in_the_boat, tmp_path
):
    w = hove_to_world()
    model = Bid(w, w.first_hull, officer)
    name = model.h.station.name
    w.run(60)
    if in_the_boat:
        for words in ("go to the boat", "out oars", "give way", "steer north"):
            assert w.submit(words).kind != "order.rejected", words
    w.run(240)
    assert B.is_boat(w.own) == in_the_boat and not model.h.agent.released
    copy, _report = _loaded(_saved(w), tmp_path, replay.BY_ACTS)
    assert B.is_boat(copy.own) == in_the_boat
    h = copy.first_hull.agents[name]
    assert not h.agent.released
    assert not h.driven, "the station is the replay's still, and no door can take it"
    assert [e["tick"] for e in h.transcript if "reply" in e], "its record is the save's transcript"
