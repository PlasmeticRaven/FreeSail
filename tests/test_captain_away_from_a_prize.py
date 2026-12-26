"""Carried fault 439, of prizes (the officer's reader on 4b6f5967). A ship left hove to by her
captain, a model's, who is aboard another ship, is kept so till he is back, and who stands in keeps
a watch. By her own judgement a prize goes on being of the nation she was (carried fault 448), and
the watch asked it: our own frigate was a hostile stranger to our own prize. And she was kept so
for her old captain, who is our prisoner."""

from __future__ import annotations

from typing import Any

import pytest

from freesail.agents import Fake, Harness, Reply, SamplingPolicy
from freesail.agents import tools as T
from freesail.agents.agent import CAPTAIN
from freesail.agents.agent import captain as captain_station
from freesail.core.world import World
from freesail.world import movement, prizes
from freesail.world.captains import till_he_is_back
from tests.test_between_hulls import _run_until
from tests.test_captain_away import _his_ship_and_he_away, _hove_to, _kept, _marks, _taken_up
from tests.test_prizes import _frigate, _struck_brig
from tests.test_ship_lost_in_the_replay import _held_by

WATCH = "officer of the watch"


def _under_way(w: World, x: Any) -> None:
    """Her heaving to of before, slow with eight hands, at its end; and she is free for another."""
    _run_until(w, lambda: x.readings.value("manoeuvre_in_hand") == "none", 1)


def _aboard_us(w: World, name: str) -> None:
    movement.put_aboard(w, next(p for p in w.registry.persons() if p.name == name), w.own)
    w.run(60)


def _our_officers_prize() -> tuple[World, Any]:
    """The X, of France, is ours: Mr Ward, a model's, is her prize master, has left her hove to, and
    is aboard us."""
    w, _b, x = _struck_brig()
    w.world_order(f"person: Mr Ward comes aboard as {WATCH}")
    _held_by(w, WATCH, "our officer")
    assert w.submit("take possession of her").kind == "prize.taken"
    x.captain.take_up_again()  # (the scene's own order over his head, to heave to for a watch)
    _under_way(w, x)
    T.call(x, CAPTAIN, "submit_order", {"text": "heave to"})
    _run_until(w, lambda: _hove_to(x), 1)
    assert _marks(x) == (True, False, False) and _hove_to(x)
    _aboard_us(w, "Mr Ward")
    return w, x


AT = "at 49 33 N 5 30 W, bound for Brest"
NEAR = {
    "our frigate alone": "",
    "a second ship of ours": f'ship: a frigate "Amethyst" of Britain {AT}',
}


@pytest.mark.parametrize("near", NEAR.values(), ids=NEAR)
def test_fault_439_our_officers_prize_left_hove_to_beside_us_lies_there(near):
    """OLD: "a hostile stranger is near", a minute after he came aboard us; and she filled away."""
    w, x = _our_officers_prize()
    if near:
        assert w.world_order(near).data.get("result") == "done"
    w.run(3600)
    assert x.vessel.nation == "britain" and _kept(x, "hove to")
    assert _hove_to(x) and not _taken_up(x)


def test_fault_439_our_officers_prize_is_taken_up_for_an_enemy_of_ours():
    """She was of France: a frigate of France is an enemy to her now."""
    w, x = _our_officers_prize()
    enemy = f'ship: a frigate "Renommee" of France {AT}'
    assert w.world_order(enemy).data.get("result") == "done"
    w.run(1200)
    assert ["a hostile stranger is near" in text for text in _taken_up(x)] == [True]
    assert _marks(x) == (True, True, True)


def test_fault_439_a_prize_is_not_kept_lying_for_her_old_captain_our_prisoner():
    """OLD: the hold was laid on her for him, and her prize master, a rules' officer of ours, might
    give no order."""
    w = _frigate()
    w.submit("set plain sail")
    w.submit("heave to")
    w.world_order('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest')
    w.world_order('ship "X": intent bound for Brest')
    w.run(61)
    w.world_order('ship "X": order heave to for a watch')
    w.run(60)
    x = w.vessels.find("X").crew
    policy = SamplingPolicy.in_lockstep(300, "urgent")
    h = Harness(x, captain_station(policy, world=x), Fake([Reply()], loop=True))
    h.save_fn = lambda *_: None
    h.start()
    w.run(60)
    old = h.station.person
    x.submit("strike the colours")
    w.run(65)
    w.world_order(f"person: Mr Ward comes aboard as {WATCH}")
    assert w.submit("take possession of her").kind == "prize.taken"
    x.captain.take_up_again()
    assert x.readings.value("manoeuvre_in_hand") == "heaving to"
    assert x.stations.holder(CAPTAIN).name == "Mr Ward"
    _aboard_us(w, old)
    assert h.visiting and x.captain.left is None and x.captain.over_head_until is None
    w.run(1200)
    assert x.captain.commands and not _taken_up(x)


def test_fault_439_taken_while_her_captain_is_away_she_is_kept_for_him_no_longer():
    w, x, h = _his_ship_and_he_away("heave to")
    assert _kept(x, "hove to")
    w.world_order(f"person: Mr Ward comes aboard as {WATCH}")
    prizes._put_master(w, w.stations.holder(WATCH), w.own, x, {})
    assert x.captain.left is None and x.captain.over_head_until is None
    # nor is she marked as held by him, till he is next told of (the officer's reader on 06a10ae2)
    assert _marks(x) == (False, False, True) and not x.captain.station_paused
    h.pause("a test")  # what comes to him lays it on her no more
    w.run(120)
    assert h.visiting and x.captain.left is None and x.captain.commands


def test_fault_439_an_order_over_his_head_that_runs_out_leaves_her_kept_as_he_left_her():
    """The director's order to her, given before, is on her still as he goes."""
    w, x, _h = _his_ship_and_he_away("steer south", "heave to")
    c = x.captain
    c.over_his_head("heave to", x.clock.tick + 300)
    assert not till_he_is_back(c.over_head_until)
    w.run(600)
    assert till_he_is_back(c.over_head_until) and _kept(x, "hove to")
    w.run(3600)
    assert _hove_to(x) and not _taken_up(x)


def test_fault_439_our_prisoner_is_not_counted_as_one_who_has_her():
    """Our officer, her prize master, and her old captain are both aboard us. The officer let go,
    she is her rules' captain's, and not held for the prisoner. (Two visitors of one name are bound
    one over the other, carried fault 446, which hid it: here both are of the game.)"""
    w, x, h = _his_ship_and_he_away("heave to")
    w.world_order(f"person: Mr Ward comes aboard as {WATCH}")
    ours = _held_by(w, WATCH, "our officer")
    prizes._put_master(w, w.stations.holder(WATCH), w.own, x, {})
    _aboard_us(w, "Mr Ward")
    w.own.agents.setdefault("her old captain", h)
    assert h.visiting and ours.visiting and _marks(x)[:2] == (True, True)
    h.pause("a test")
    assert _marks(x)[:2] == (True, True) and not x.captain.station_paused
    ours.stand_down("enough", by="its own word")
    w.run(60)
    assert _marks(x) == (False, False, True) and x.captain.left is None
