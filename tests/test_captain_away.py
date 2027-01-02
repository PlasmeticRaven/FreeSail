"""Carried fault 439: a ship whose captain is a visitor aboard another. Nobody commanded her while
he was away, whether he was awake there, paused, silent, or had lent his deck: she ran on by her
standing orders alone. By the design (`Design-BoatAndPersonAboard.md` section 2, point 3) her rules'
captain sails her by his intent the while, and stands aside when her captain is home. One left hove
to or at anchor he keeps so, till her captain is back or she stands into danger (nudge 702)."""

from __future__ import annotations

import json
from dataclasses import replace
from typing import Any

import pytest

from freesail import units
from freesail.agents import Fake, Harness, Reply, SamplingPolicy, call
from freesail.agents.agent import captain as captain_station
from freesail.agents.harness import WITH_THE_SHIP, harnesses_of
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.captains import TILL_HE_IS_BACK, Perception
from freesail.world.geo import bearing_and_distance, destination
from tests.test_between_hulls import _run_until
from tests.test_captains import world_at
from tests.test_crews import hove_to_world

BELLS = Reply(calls=[call("stand_by", until="eight bells")])
ANOTHER = {"name": "another", "rules": "0" * 16}
FRIGATE = "data/ships/frigate-36.yaml"


def _his_ship_and_he_away(*first: str, at: Any = None) -> tuple[Any, Any, Harness]:
    """The X, a merchant brig bound for Falmouth, half a mile from our frigate, and her captain, a
    model's, come aboard us in his boat by his own orders: `first`, and then the boat. We lie hove
    to `at` a place, south of the Lizard if none is said."""
    w = hove_to_world() if at is None else world_at(*at, FRIGATE)
    if at is not None:
        w.submit("set plain sail")
        w.submit("heave to")
    at = destination(w.position, 200.0, 900.0)
    lat, lon = at.lat_deg, -at.lon_deg
    w.world_order(
        f'ship: a merchant brig "X" of Britain at {int(lat)} {lat % 1 * 60:.2f} N '
        f"{int(lon)} {lon % 1 * 60:.2f} W, bound for Falmouth, intent: bound for Falmouth"
    )
    # (her lookout makes the frigate out, and the boat goes to her as she is seen: her name is not
    # had on the brig's deck, and by package 148's rule a model's order may not use it)
    w.run(120)
    x = w.vessels.find("X").crew
    orders = [*first, "send the boat to the frigate with the captain"]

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
    # (seated again aboard us he had not, until carried fault 426: the two entries of his own deck
    # were `None` and `_paused`, and her rules' captain stood in for him at home)
    assert h.agent.deck is (how is not _silent)


def test_fault_439_let_go_he_marks_nothing_while_another_has_her_from_aboard_us_too():
    """Her captain is aboard us as our officer, a model's, has her as a prize; and he comes aboard
    us as well. OLD (65d8d899): her old captain let go, she was marked as held by nobody while our
    officer had her station still, and her rules' captain was free to trade and end her voyage."""
    from freesail.world import movement, prizes
    from tests.test_ship_lost_in_the_replay import _held_by

    w, x, h = _his_ship_and_he_away("heave to")
    watch = "officer of the watch"
    ours = _held_by(w, watch, "our officer")
    prizes._put_master(w, w.stations.holder(watch), w.own, x, {})
    him = next(p for p in w.registry.persons() if p.name == ours.station.person)
    movement.put_aboard(w, him, w.own)
    w.run(60)
    assert h.visiting and ours.visiting and _marks(x)[:2] == (True, True)
    n = len(x.log.all())
    h.stand_down("enough", by="its own word")
    w.run(60)
    assert _marks(x)[:2] == (True, True) and x.captain.left == "hove to"
    assert not [e for e in x.log.all()[n:] if "station of this ship was let go" in e.text]
    ours.stand_down("enough", by="its own word")
    w.run(60)
    assert _marks(x) == (False, False, True) and x.captain.left is None
    assert [e for e in x.log.all()[n:] if "station of this ship was let go" in e.text]


def _hove_to(x: Any) -> bool:
    return x.ship.extra.get("hove_to") is not None


def _kept(x: Any, how: str) -> bool:
    """Whether she is kept as her captain left her: who stands in is there, and gives no order."""
    c = x.captain
    return (c.seated, c.stand_in, c.left, c.commands) == (True, True, how, False)


def _taken_up(x: Any) -> list[str]:
    return [e.text for e in x.log if "he takes her up, her captain aboard another" in e.text]


LEFT_LYING = [("heave to",), ("steer south", "heave to"), ("wear ship", "heave to")]


@pytest.mark.parametrize("first", LEFT_LYING, ids=["on one tack", "on the other", "worn round"])
def test_fault_439_left_hove_to_she_is_where_he_left_her(first):
    """OLD (f6bc02c7): he laid his course for Falmouth in his first minute, and on the other tack
    she wore round for it and was gone. NEW: she lies till her captain is home, and he has her as
    she was, her standing book as it was."""
    w, x, h = _his_ship_and_he_away(*first)
    book = x.standing.books_loaded()
    assert _kept(x, "hove to") and _hove_to(x)
    w.run(3 * 3600)
    assert _kept(x, "hove to") and _hove_to(x) and not _taken_up(x)
    assert not [text for text in _by_her_rules(x) if "shaping a course" in text]
    w.world_order(f"person: {x.people.captain.name} comes aboard the X")
    w.run(120)
    assert not h.visiting and _marks(x) == (True, False, False) and x.captain.left is None
    assert _hove_to(x) and x.captain.over_head_until is None and x.standing.books_loaded() == book


def test_fault_439_left_hove_to_she_is_kept_so_by_every_road_of_a_load(tmp_path):
    w, x, _h = _his_ship_and_he_away("steer south", "heave to")
    w.run(900)
    for game in _by_every_road(w, tmp_path / "lying.json"):
        there = game.hulls[x.id]
        assert _kept(there, "hove to") and there.captain.over_head_until == TILL_HE_IS_BACK
        assert there.log.digest() == x.log.digest() and game.log.digest() == w.log.digest()
        game.run(1800)
        assert _kept(there, "hove to") and _hove_to(there)


def test_fault_439_for_twenty_hours_awake_and_asleep():
    """OLD: under way after thirteen and a half. She is asleep at far detail for most of it."""
    w, x, _h = _his_ship_and_he_away("heave to")
    w.run(20 * 3600)
    assert _kept(x, "hove to") and _hove_to(x) and not _taken_up(x)


def test_fault_439_let_go_aboard_us_he_takes_her_up_as_his_own():
    w, x, h = _his_ship_and_he_away("heave to")
    w.run(600)
    h.door_act("stand_down", "to rest", "its own word")
    assert _marks(x) == (False, False, True) and x.captain.left is None
    w.run(900)
    assert not _hove_to(x) and [t for t in _by_her_rules(x) if "shaping a course" in t]


def test_fault_439_drifting_on_the_land_he_takes_her_up_and_she_is_not_ashore():
    """Hove to in Mount's Bay with the Lizard's land six miles under her lee, the wind at west: a
    mile and a half from it he fills and is off, and her log says why."""
    w, x, _h = _his_ship_and_he_away("heave to", at=(50.04, -5.42))
    assert _kept(x, "hove to")
    w.run(5 * 3600)
    assert _kept(x, "hove to") and not _taken_up(x)
    w.run(7 * 3600)
    assert ["the land is close under her lee" in text for text in _taken_up(x)] == [True]
    assert x.captain.left == "" and x.captain.stand_in
    assert not [e for e in x.log if e.kind == "ship.aground"]


def test_fault_439_a_signal_to_her_since_is_obeyed():
    w, x, _h = _his_ship_and_he_away("heave to")
    w.world_order('ship "X": under the orders of the ship')
    w.run(900)
    assert _kept(x, "hove to")
    assert w.submit("make the signal to make sail").kind != "order.rejected"
    w.run(900)
    assert len(_taken_up(x)) == 1 and "a signal is made to her" in _taken_up(x)[0]
    assert not _hove_to(x) and [t for t in _by_her_rules(x) if "(the signal from the ship" in t]


@pytest.mark.parametrize("silent", [False, True], ids=["with the deck", "without it"])
def test_fault_439_home_to_a_ship_that_was_taken_up_he_is_told_why(silent):
    """And only what is so: his standing book has gained the rules' captain's leg, and one who fell
    silent aboard us comes home without the deck (the officer's reader on 4b6f5967: "your book
    stands as it was; the deck is yours again")."""
    w, x, h = _his_ship_and_he_away("heave to")
    w.world_order('ship "X": under the orders of the ship')
    w.run(900)
    had = {r.name for r in x.standing.book.rules}
    if silent:
        _silent(h)
    w.submit("make the signal to make sail")
    w.run(900)
    assert _taken_up(x)
    w.world_order(f"person: {x.people.captain.name} comes aboard the X")
    (told,) = [n for n in h.agent.notices if "took her up" in n]
    assert told.startswith("You left her hove to. While you were away the rules-based captain took")
    assert "a signal is made to her" in told and x.captain.taken_up == ""
    assert {r.name for r in x.standing.book.rules} - had == {"the leg"}
    assert "In her standing book since you left her: the leg." in told
    deck = "He commands still, till you give an order." if silent else "The deck is yours again."
    assert told.endswith(deck) and x.captain.commands is silent


def test_fault_439_aground_at_her_anchor_is_said_as_that(monkeypatch):
    """At low water in Falmouth she took the ground at her anchor, and it was logged, and told him,
    as "at anchor no longer"."""
    _w, x, _h = _his_ship_and_he_away("heave to")
    c = x.captain
    c.left = "at anchor"
    aground = replace(Perception.read(x), aground=True, anchor_down=False)
    monkeypatch.setattr(Perception, "read", lambda *_a, **_k: aground)
    monkeypatch.setattr(x.clock, "tick", x.clock.tick // 60 * 60)
    assert c._left_lying_no_longer()
    assert "she is aground" in _taken_up(x)[-1] and "she is aground" in c.taken_up


def test_fault_439_why_a_ship_left_lying_is_not_left_so(monkeypatch):
    _w, x, _h = _his_ship_and_he_away("heave to")
    c, p = x.captain, Perception.read(x)
    assert c.may_not_lie(p) == ""
    assert c.may_not_lie(replace(p, wind_kn=40.0)) == "it blows a gale"
    assert c.may_not_lie(replace(p, lee_land_nm=1.4)) == "the land is close under her lee"
    assert c.may_not_lie(replace(p, lee_land_nm=1.6)) == ""
    assert c.may_not_lie(replace(p, aground=True)) == "she is aground"
    # at anchor neither the wind nor the land about her moves her
    assert c.may_not_lie(replace(p, anchor_down=True, wind_kn=40.0, lee_land_nm=0.2)) == ""
    for on, said in (
        ("hostile stranger", "a hostile stranger is near"),
        ("enemy in range", "an enemy is within range"),
    ):
        monkeypatch.setattr(c, "_stimulus", lambda name, _p, on=on: name == on)
        assert c.may_not_lie(p) == said and c.may_not_lie(replace(p, anchor_down=True)) == said


def test_fault_439_at_anchor_in_port_she_lies_there_and_her_purse_is_let_alone():
    """Who stands in neither sails her from port nor trades (carried fault 381), on a visit too."""
    from tests.test_visitor_ashore import at_falmouth

    w, lynx = at_falmouth()
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    order = call("submit_order", text="send the boat to the frigate with the captain")
    sent = [Reply(calls=[order])]
    model = Fake([lambda last, turns: sent.pop() if sent else BELLS], loop=True)
    h = Harness(lynx, captain_station(policy, world=lynx), model)
    h.start()
    him = lynx.people.captain
    _run_until(w, lambda: str(him.hull) == w.own.id and not lynx.dealings.boat.away, 2.0)
    purse = lynx.readings.value("purse")["pounds"]
    assert h.visiting and _kept(lynx, "at anchor")
    w.run(4 * 3600)
    assert lynx.dealings.anchored and not lynx.captain.intent.done and _kept(lynx, "at anchor")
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


@pytest.mark.parametrize("identity", ["", "another"], ids=["the one that was", "another"])
def test_fault_426_seated_again_aboard_us_he_has_her_as_he_comes_home(identity, tmp_path):
    """OLD: seated again on his visit he had nothing of her, and at home her rules' captain went on
    in his place till his first order. NEW: he has her as he comes home, as one never let go has;
    and while he is away she is in her rules' captain's hands as before. By every road of a load,
    saved while he is away and when he is home."""
    w, x, h = _his_ship_and_he_away("steer south")
    h.door_act("stand_down", "to rest", "its own word")
    h.reseat(Fake([BELLS], loop=True), identity=identity, door="mcp")
    assert h.visiting and h.agent.deck and _marks(x) == (True, True, True)
    w.run(60)

    def held(game: Any) -> tuple[Any, ...]:
        (him,) = [s for _, s in harnesses_of(game) if s.model_name == identity]
        return him.visiting, him.agent.deck, him.agent.seatings, _marks(game.hulls[x.id])

    for where in ("away", "home"):
        if where == "home":
            w.world_order(f"person: {x.people.captain.name} comes aboard the X")
            assert not h.visiting and _marks(x) == (True, False, False)
            rules, orders = _by_her_rules(x), [e for e in x.log if e.actor == "captain"]
            w.run(600)
            assert _by_her_rules(x) == rules and _marks(x) == (True, False, False)
            assert [e for e in x.log if e.actor == "captain"] == orders  # nor by her captain's hand
        for game in _by_every_road(w, tmp_path / f"{where}.json"):
            assert held(game) == held(w), where
            assert game.log.digest() == w.log.digest()
            assert game.hulls[x.id].log.digest() == x.log.digest()


def test_fault_426_a_game_from_before_is_replayed_as_it_was_played(tmp_path):
    """Its act says that he has the ship, which gave a visitor nothing: it gives him nothing."""
    w, x, h = _his_ship_and_he_away("steer south")
    h.door_act("stand_down", "to rest", "its own word")
    h.model = Fake([BELLS], loop=True)
    h.door_act("reseat", "another", "mcp", note=WITH_THE_SHIP)
    assert not h.agent.deck
    w.run(60)
    w.world_order(f"person: {x.people.captain.name} comes aboard the X")
    assert _marks(x) == (True, True, True)  # her rules' captain in his place, as it was
    w.run(60)
    for game in _by_every_road(w, tmp_path / "before.json"):
        assert _marks(game.hulls[x.id]) == (True, True, True)
        assert game.hulls[x.id].log.digest() == x.log.digest()
