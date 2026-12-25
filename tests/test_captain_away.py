"""Carried fault 439: a ship whose captain is a visitor aboard another. Nobody commanded her while
he was away, whether he was awake there, paused, silent, or had lent his deck: she ran on by her
standing orders alone. By the design (`Design-BoatAndPersonAboard.md` section 2, point 3) her rules'
captain sails her by his intent the while, and stands aside when her captain is home."""

from __future__ import annotations

import json
from typing import Any

import pytest

from freesail import units
from freesail.agents import Fake, Harness, Reply, SamplingPolicy, call
from freesail.agents.agent import captain as captain_station
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.geo import bearing_and_distance, destination
from tests.test_between_hulls import _run_until
from tests.test_crews import hove_to_world

BELLS = Reply(calls=[call("stand_by", until="eight bells")])
ANOTHER = {"name": "another", "rules": "0" * 16}


def _his_ship_and_he_away(*first: str) -> tuple[Any, Any, Harness]:
    """The X, a merchant brig bound for Falmouth, half a mile from our frigate, and her captain, a
    model's, come aboard us in his boat by his own orders: `first`, and then the boat."""
    w = hove_to_world()
    at = destination(w.position, 200.0, 900.0)
    lat, lon = at.lat_deg, -at.lon_deg
    w.world_order(
        f'ship: a merchant brig "X" of Britain at {int(lat)} {lat % 1 * 60:.2f} N '
        f"{int(lon)} {lon % 1 * 60:.2f} W, bound for Falmouth, intent: bound for Falmouth"
    )
    w.run(60)
    x = w.vessels.find("X").crew
    orders = [*first, "send the boat to the Amazon with the captain"]

    def gives(_last: Any, _turns: Any) -> Reply:
        if not orders:
            return BELLS
        given = [call("submit_order", text=orders.pop(0)) for _ in range(len(orders))]
        return Reply(calls=given)

    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    h = Harness(x, captain_station(policy, world=x), Fake([gives], loop=True))
    h.save_fn = lambda *_: None
    h.start()
    him = x.people.captain
    _run_until(w, lambda: str(him.hull) == w.own.id and not x.dealings.boat.away, 2.0)
    assert h.visiting and not orders
    return w, x, h


def _marks(hull: Any) -> tuple[bool, bool, bool]:
    c = hull.captain
    return c.seated, c.stand_in, c.commands


def _by_her_rules(hull: Any) -> list[str]:
    return [e.text for e in hull.log if e.actor.startswith("captain's rule ")]


def _off(a: Any, b: Any) -> float:
    return bearing_and_distance(a, b)[1] / units.NAUTICAL_MILE


def _paused(h: Harness) -> None:
    h.pause("a test")


def _silent(h: Harness) -> None:
    h._lose_deck("silent", "no reply for an hour")


def _seated_again(h: Harness) -> None:
    h.door_act("stand_down", "to rest", "its own word")
    h.reseat(Fake([BELLS], loop=True), identity="another", door="mcp")


def _by_every_road(w: Any, path: Any) -> list[Any]:
    """The game as each road of a load gives it, a save of another build's among them."""
    replay.save_to_file(w, path)
    data = json.loads(path.read_text(encoding="utf-8"))
    games = [replay.load_report(path, ship_factory)[0]]
    games += [
        replay.replay(data, ship_factory, road=road)
        for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS)
    ]
    path.write_text(json.dumps(data | {"build": ANOTHER, "builds": [ANOTHER]}), encoding="utf-8")
    replay.checkpoint_path(path).unlink()
    return [*games, replay.load_report(path, ship_factory, replay_anyway=True)[0]]


@pytest.mark.parametrize("how", [None, _paused, _silent, _seated_again])
def test_fault_439_away_her_rules_captain_sails_her_by_his_intent(how, tmp_path):
    """He leaves her steering south, and goes. OLD: nobody stood in, in any of the four, and she
    ran on to the south. NEW: her rules' captain has her as he comes aboard us, lays her for
    Falmouth, and she is on her way there; by every road of a load as in play."""
    w, x, h = _his_ship_and_he_away("steer south")
    if how is not None:
        how(h)
    assert _marks(x) == (True, True, True)
    road = x.dealings.ports["falmouth"].outer_road.position
    off = _off(x.position, road)
    w.run(3600)
    assert any("shaping a course for" in text for text in _by_her_rules(x)), "nobody commanded her"
    assert _off(x.position, road) < off - 2.0 and not x.captain.intent.done
    for game in _by_every_road(w, tmp_path / "away.json"):
        there = game.hulls[x.id]
        assert _marks(there) == (True, True, True)
        assert there.log.digest() == x.log.digest()
        # (the pause and the silence are laid on by the test's hand, and no act of the game's)
        assert how in (_paused, _silent) or game.log.digest() == w.log.digest()
    # home again, her captain has her: at once where the deck is his, and else by his first order
    if how is _paused:
        h.resume()
    w.world_order(f"person: {x.people.captain.name} comes aboard the X")
    assert not h.visiting and _marks(x) == (True, not h.agent.deck, not h.agent.deck)
    assert h.agent.deck is (how in (None, _paused))


def test_fault_439_hove_to_by_his_own_order_she_is_where_he_left_her():
    """He heaves her to and goes: who stands in lets her lie, and he can come home to her."""
    w, x, h = _his_ship_and_he_away("heave to")
    assert _marks(x) == (True, True, True)
    w.run(3 * 3600)
    assert x.ship.extra.get("hove_to") is not None and _off(w.position, x.position) < 2.0
    assert not [text for text in _by_her_rules(x) if "shaping a course" in text]


def test_fault_439_at_anchor_in_port_she_lies_there_and_her_purse_is_let_alone():
    """Who stands in neither sails her from port nor trades (carried fault 381), on a visit too."""
    from tests.test_visitor_ashore import at_falmouth

    w, lynx = at_falmouth()
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    order = call("submit_order", text="send the boat to the Amazon with the captain")
    sent = [Reply(calls=[order])]
    model = Fake([lambda last, turns: sent.pop() if sent else BELLS], loop=True)
    h = Harness(lynx, captain_station(policy, world=lynx), model)
    h.start()
    him = lynx.people.captain
    _run_until(w, lambda: str(him.hull) == w.own.id and not lynx.dealings.boat.away, 2.0)
    purse = lynx.readings.value("purse")["pounds"]
    assert h.visiting and _marks(lynx) == (True, True, True)
    w.run(4 * 3600)
    assert lynx.dealings.anchored and not lynx.captain.intent.done
    assert lynx.readings.value("purse")["pounds"] == purse


def test_fault_439_taken_while_he_is_away_she_is_her_new_captains():
    """Our officer, a model's, has her as a prize: what comes to the visitor marks her no more."""
    from freesail.world import prizes
    from tests.test_ship_lost_in_the_replay import _held_by

    w, x, h = _his_ship_and_he_away("heave to")
    watch = "officer of the watch"
    ours = _held_by(w, watch, "our officer")
    prizes._put_master(w, w.stations.holder(watch), w.own, x, {})
    assert ours.world is x
    ours.world.captain.stand_in = False  # as his first order leaves it
    _paused(h)
    assert _marks(x) == (True, False, False) and not x.captain.station_paused
    h.stand_down("enough", by="its own word")
    assert _marks(x) == (True, False, False)
