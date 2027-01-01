"""Carried fault 216 (package 151): a model who is captain of another ship was told nothing when
she sank, and its station was never released: her World was dropped with the station held."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from freesail.agents import remote
from freesail.agents.agent import captain
from freesail.world.water import WaterState
from tests import test_hails as H
from tests.test_boat_command import Bid, nancy


@pytest.fixture(scope="module")
def ships(tmp_path_factory):
    at = tmp_path_factory.mktemp("model-captain-sunk")
    return {"crewed": H._within_hail(H.CREWED, at / "crewed.ckpt")}


def test_216_a_model_captain_of_another_ship_is_stood_down_with_the_reason_when_she_sinks(ships):
    w, v = H.scene(ships)
    hull = nancy(w)
    cap = Bid(w, hull, captain)
    w.run(30)
    assert not cap.h.agent.released
    with w.as_hull(hull):
        hull.water._founder(WaterState(), w.clock.tick)  # (her end by the test's hand)
    w.run(180)
    assert str(v.id) not in w.hulls and v.crew is None
    assert cap.h.agent.released
    assert cap.h.agent.released_reason == "stood down by the world: the Nancy has gone down"
    assert not cap.h.agent.notices  # nothing left waiting that nobody will read
    seat = SimpleNamespace(phase="station", harness=cap.h, words="")
    assert remote.Desk.released_words(None, seat) == (
        "The station is released: stood down by the world: the Nancy has gone down. "
        "The game is saved; nothing more is asked of you here."
    )
    stopped = [e.text for e in hull.log if e.kind == "agent.stopped"]
    assert len(stopped) == 1 and "the Nancy has gone down" in stopped[0], stopped
