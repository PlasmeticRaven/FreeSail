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


# -- the officer's reader on 379fea5fa, a must: a ship BILGED ASHORE is not one gone down --------


@pytest.fixture(scope="module")
def lost_on_the_manacles():
    """By orders alone: the Nancy, a model at her captain's station and one at her officer of
    the watch's, run on to the Manacles by her captain's `steer NW` till she bilges and is
    given up. (the captain's station, the officer's, her hull)."""
    from datetime import datetime

    import tests.test_boat_command as TB
    from freesail.agents.agent import officer
    from freesail.world.geo import Position
    from tests.test_ground import FRIGATE, thick_world

    m = pytest.MonkeyPatch()
    m.setattr(TB, "EVERY", 60)
    try:
        at = datetime(1805, 6, 12, 12, 0)
        w = thick_world(FRIGATE, Position(50.01, -4.99), 315.0, at, from_deg=180.0, knots=22.0)
        w.submit("heave to")
        for words in (
            'ship: a merchant brig "Nancy" of Britain at 50 1.5 N 5 0.9 W, bound for Falmouth',
            'ship "Nancy": intent bound for Falmouth',
        ):
            assert w.world_order(words, "the test").data.get("result") == "done", words
        w.run(61)
        v = w.vessels.find("Nancy")
        hull = v.crew
        cap, off = Bid(w, hull, captain), Bid(w, hull, officer)
        cap.order("steer NW")
        for _ in range(120):
            if v.crew is None:
                break
            w.run(60)
        assert v.crew is None
        yield cap, off, hull
    finally:
        m.undo()


def test_216_the_stations_of_a_ship_bilged_ashore_are_let_go_once_each(lost_on_the_manacles):
    cap, off, hull = lost_on_the_manacles
    assert hull.ship.extra.get("aground") and hull.ship.extra.get("foundered")
    assert [e.kind for e in hull.log if e.kind in ("ship.aground", "ship.foundered")] == [
        "ship.aground",
        "ship.foundered",
    ]
    lost = [e.text for e in hull.log if e.kind == "ship.foundered"][0]
    assert "bilged on the ground" in lost and "lost where she lies" in lost
    assert cap.h.agent.released and off.h.agent.released
    assert len([e for e in hull.log if e.kind == "agent.stopped"]) == 2


def test_216_a_model_whose_ship_is_bilged_ashore_is_told_she_is_lost_on_the_ground(
    lost_on_the_manacles,
):
    """The owner's words of 2 January 2027, through the lead: inside the same release line that
    carries "the <ship> has gone down" for one that founders, a ship bilged and lost aground is
    "the <ship> is lost on the ground". Whole, once, for her captain and her officer: the reason
    as every door prints it, and the outside door's own sentence."""
    from freesail.world import crews

    cap, off, hull = lost_on_the_manacles
    assert crews.REASON_GONE_DOWN == "has gone down"
    assert crews.REASON_LOST_AGROUND == "is lost on the ground"
    for station in (cap, off):
        a = station.h.agent
        assert a.released
        assert a.released_reason == "stood down by the world: the Nancy is lost on the ground"
        seat = SimpleNamespace(phase="station", harness=station.h, words="")
        assert remote.Desk.released_words(None, seat) == (
            "The station is released: stood down by the world: the Nancy is lost on the ground. "
            "The game is saved; nothing more is asked of you here."
        )
    stopped = [e.text for e in hull.log if e.kind == "agent.stopped"]
    assert len(stopped) == 2
    assert all("stood down by the world: the Nancy is lost on the ground." in t for t in stopped)
    assert not any("gone down" in t for t in stopped)
