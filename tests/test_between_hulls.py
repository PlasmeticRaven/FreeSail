"""Package 82, step 1: the person's movement between hulls (`docs/design/
Design-BoatAndPersonAboard.md` §2; the re-brief's item 3).

Proven here: a person put aboard another hull by his ship's boat (`send the boat to the
<ship> with <person>`) is a visitor there, his station going with him as his voice (a
passenger's station under his name) and his own station standing bound to him at home; a
visitor reads the hull he is in (`where am I`, the station line), gives none of her deck's
orders and comes home by `come aboard` in her boat, his own station his again; the moves
replay by both roads to the same digests of both logs, the harness grouped in the save by
the hull of its seating; the boarders' officer stands on the deck won, his station
following; a captive put aboard the captor with his station standing down by the handover's
rule (the hook package 74 calls); the director's `person: "X" goes aboard the <ship> by the
boat`.
"""

from __future__ import annotations

import json

import pytest

from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import captain as captain_station
from freesail.agents.agent import master as master_station
from freesail.agents.model import Reply
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import movement as M
from freesail.world.seats import VOICE_KIND
from tests.test_crews import hove_to_world


def _brig_alongside(hold: str = 'ship "X": order heave to for a watch', at: str = "49 30 N 5 29 W"):
    """The frigate hove to with a merchant brig put on the sea six cables off (some seven by
    the time her captain first speaks) and promoted at the first switch, her captain held hove
    to by the director's hand so that the two lie within a boat's pull
    (`movement.BOAT_BETWEEN_NM`). `at` puts her elsewhere for a test that
    wants her nearer (within hail); every other test's brig lies where she did."""
    w = hove_to_world()
    w.record_driver("routine", "driver.book", "The book of standing orders begins empty.")
    e = w.world_order(f'ship: a merchant brig "X" of Britain at {at}, bound for Falmouth')
    assert e.data.get("result") == "done", e.text
    assert w.world_order('ship "X": intent bound for Falmouth').data.get("result") == "done"
    w.run(61)
    b = w.vessels.find("X")
    hull = b.crew
    assert hull is not None and hull.shape == "full"
    e = w.world_order(hold)
    assert e.data.get("result") == "done", e.text
    return w, b, hull


def _stages():
    """The fake at the brig's captain's station: sent aboard the frigate in his own boat,
    reads where he is and tries her helm, then comes home. He orders his boat to "the
    frigate", as his own lookout has her: a stranger six cables off, her name not had on his
    deck (carried fault 175: he said "the Amazon" here before, and was obeyed only because
    the door never asked a deck for the player's ship's name)."""
    stage = {"n": 0, "results": []}

    def act(last, turns):
        if "tool_results" in last:
            told = str(last["tool_results"])
            if stage["n"] == 1 and "not carried out" in told:
                # his lookout had not yet raised her (the hull is a minute old): he asks again
                stage["n"] = 0
                return Reply()
            stage["results"].append(told)
            return Reply()
        log = last.get("log") or []
        kinds = {str(e.get("kind")) for e in log}
        text = " ".join(str(e.get("text", "")) for e in log).lower()
        s, orders = stage["n"], []
        if s == 0:
            orders, s = ["send the boat to the frigate with the captain"], 1
        elif s == 1 and "person.aboard" in kinds and "came aboard" in text:
            orders, s = ["where am i", "steer west", "the ship"], 2
        elif s == 2:
            orders, s = ["come aboard"], 3
        elif s == 3 and "person.aboard" in kinds:
            orders, s = ["where am i"], 4
        stage["n"] = s
        if not orders:
            return Reply(text="Nothing to add; carrying on.")
        return Reply(calls=tuple(call("submit_order", text=o) for o in orders))

    return stage, act


def _seat(hull, act):
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    h = Harness(hull, captain_station(policy, 3600, world=hull), Fake([act], loop=True))
    h.model_name, h.door = "the fake", "runner"
    h.start()
    return h


def _run_until(w, cond, hours: float, step: int = 60) -> None:
    for _ in range(int(hours * 3600 / step)):
        w.run(step)
        if cond():
            return
    raise AssertionError(f"not reached in {hours} h")


def _round_trip():
    """The brig's captain sent aboard the frigate in his own boat and home again in hers,
    every assertion of the first test on the way."""
    w, b, hull = _brig_alongside()
    frigate = w.ship.name
    stage, act = _stages()
    h = _seat(hull, act)
    captain = hull.people.captain
    # his voice there named by his own station, his ship and hers (package 82b, item 2)
    voice = M.visitor_name(w, captain, w.own, "captain")
    assert voice == f"captain, of the x, aboard the {frigate.lower()}"
    assert h.seated_on == b.id and not h.visiting
    # the boat away for the frigate with him: a job of the port's kind at the boat's pace
    _run_until(w, lambda: hull.dealings.boat.away, 0.5)
    assert stage["n"] >= 1 and hull.dealings.boat.errand == "to_ship"
    assert captain.where == "boat" and captain.hull is None
    # alongside her: he is aboard the frigate, his harness with him as his voice
    _run_until(w, lambda: captain.hull == w.own.id, 1.0)
    assert captain.home == b.id and captain.aboard
    assert h.visiting and h.world is w.own and w.agents[voice] is h
    assert "captain" not in hull.agents
    assert hull.stations.holder("captain") is captain  # his own station stands bound to him
    assert w.stations.kind_of(voice) == VOICE_KIND and w.stations.holder(voice) is captain
    came = [e for e in w.log if e.kind == "person.aboard" and captain.name in e.text]
    assert came and "from the X's boat" in came[0].text
    assert any(e.kind == "person.moved" and "went aboard" in e.text for e in hull.log)
    assert h.line() is not None and "as a visitor" in h.line()
    # he reads where he is, and her deck is not his
    _run_until(w, lambda: stage["n"] >= 3, 0.5)
    results = " ".join(stage["results"]).lower()
    assert f"aboard the {frigate.lower()}" in results and "a visitor" in results
    assert "steer west" in results and "a visitor aboard another ship gives no order" in results
    # his acts there carry the frigate's hull (none for the player's own: the id rule)
    assert any(a["station"] == voice and "ship" not in a for a in w.station_acts)
    # home again by the frigate's boat: his own station his, the voice unbound
    _run_until(w, lambda: captain.hull == b.id, 1.5)
    assert captain.where == "quarterdeck"  # landed by the frigate's boat, as a visitor is
    assert not h.visiting and h.world is hull and hull.agents["captain"] is h
    assert voice not in w.agents and not w.stations.aboard(voice)
    _run_until(w, lambda: stage["n"] >= 4 and not w.dealings.boat.away, 0.5)
    assert "aboard the x" in " ".join(stage["results"][-2:]).lower()
    assert not hull.dealings.boat.away
    return w, b, hull, h


def test_a_stationed_person_sent_aboard_another_hull_is_a_visitor_there_and_home_again():
    _round_trip()


def test_the_moves_replay_by_both_roads_to_the_same_digests_with_the_harness_seated_at_home():
    w, b, hull, h = _round_trip()
    data = json.loads(json.dumps(w.save()))
    # the save groups the harness by the hull of its seating, wherever it was
    assert data["agents"] == [] and [blk["id"] for blk in data["hulls"]] == [b.id]
    assert data["hulls"][0]["agents"][0]["seated_on"] == b.id
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        ch = copy.hulls[b.id]
        assert ch.log.digest() == hull.log.digest(), road
        assert "captain" in ch.agents and ch.agents["captain"].world is ch, road
        assert not ch.agents["captain"].visiting, road


def _let_go_abroad(role: str = "captain"):
    """The brig's man seated, sent aboard the frigate, and his station let go there."""
    from freesail.agents.agent import officer as officer_station

    w, b, hull = _brig_alongside()
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    made = (
        captain_station(policy, 3600, world=hull)
        if role == "captain"
        else officer_station(policy, world=hull)
    )
    h = Harness(hull, made, Fake([lambda last, turns: Reply()], loop=True))
    h.model_name, h.door = "the first", "runner"
    h.start()
    man = hull.stations.holder(h.station.name)
    M.put_aboard(w, man, w.own, "quarterdeck")
    assert h.visiting and h.world is w.own
    h.stand_down("to mend my seat", by="its own word")
    assert h.agent.released
    return w, b, hull, h, man


def _seated_anew(hull, name: str, identity: str = "another"):
    """As the harbour's desk takes a station again (`remote.Desk._take_station`)."""
    from freesail.agents.remote import home_harness

    h = home_harness(hull, name)
    h.reseat(Fake([lambda last, turns: Reply()], loop=True), identity=identity, door="mcp")
    return h


@pytest.mark.parametrize("role", ["captain", "officer of the watch"])
def test_a_station_let_go_abroad_is_taken_again_at_home_when_its_man_is_home(role):
    """Carried fault 318, the owner's squadron of 23 December: the San Josef's captain stood down
    while he was a visitor in the Bellerophon and was brought home by a boat; a model seated at his
    station was given the visitor's, with nobody at it: `where am i` "no people are kept", `come on
    deck` "Nobody is named". Any station's, not a captain's alone."""
    from freesail.agents import tools

    w, b, hull, h, man = _let_go_abroad(role)
    voice = h.station.name
    M.put_aboard(w, man, hull, "quarterdeck")
    # let go, it comes home with him as a held one does, and is nobody's till it is taken
    assert man.hull == b.id and hull.agents[role] is h and h.agent.released
    again = _seated_anew(hull, role)
    assert again is h and not h.visiting and h.world is hull and hull.agents[role] is h
    assert h.station.name == role and hull.stations.holder(role) is man
    assert voice not in w.own.agents and not w.own.stations.aboard(voice)
    assert "a visitor" not in M.where_am_i(hull, man)
    said = str(tools.call(hull, role, "submit_order", {"text": "go below"}))
    assert "Nobody is named" not in said and man.where not in M.DECK_PLACES, said
    assert any(e.kind == "agent.stationed" and f"The {role} takes" in e.text for e in hull.log)
    # let go once more, at home, and taken again: his own as before
    h.stand_down("enough", by="its own word")
    assert _seated_anew(hull, role, "a third") is h and hull.agents[role] is h


def test_a_station_let_go_abroad_is_a_visitors_while_its_man_is_abroad():
    """...and while he is there still, a visitor's: `come aboard` takes him home, and his station
    is whole."""
    from freesail.agents import tools

    w, b, hull, h, man = _let_go_abroad()
    again = _seated_anew(hull, "captain")
    assert again is h and h.visiting and h.world is w.own and h.agent.seatings == 2
    tools.call(w.own, h.station.name, "submit_order", {"text": "come aboard"})
    _run_until(w, lambda: man.hull == b.id, 1.5)
    assert not h.visiting and hull.agents["captain"] is h


def _a_third_ship(w):
    e = w.world_order(
        'ship: a merchant brig "Third" of Britain at 49 30.3 N 5 29 W, bound for Falmouth'
    )
    assert e.data.get("result") == "done", e.text
    assert w.world_order('ship "Third": intent bound for Falmouth').data.get("result") == "done"
    w.run(61)
    third = w.vessels.find("Third").crew
    assert third is not None and third.shape == "full"
    return third


@pytest.mark.parametrize("role", ["captain", "officer of the watch"])
def test_a_station_let_go_abroad_goes_on_with_its_man_to_a_third_ship(role):
    """The journals' reader on f8be637e: let go in one ship, and the man sent on to a third, it
    stayed listed in the first, and whoever took it was seated there with nobody at it. The owner's
    squadron sends its captains from ship to ship."""
    from freesail.agents import tools

    w, b, hull, h, man = _let_go_abroad(role)
    voice = h.station.name
    third = _a_third_ship(w)
    M.put_aboard(w, man, third, "quarterdeck")
    assert h.agent.released and h.world is third and h.visiting
    assert voice not in w.own.agents and not w.own.stations.aboard(voice)
    assert _seated_anew(hull, role) is h and h.world is third
    said = str(tools.call(third, h.station.name, "submit_order", {"text": "where am i"}))
    assert "aboard the Third" in said and "a visitor" in said, said
    M.put_aboard(w, man, hull, "quarterdeck")
    assert not h.visiting and hull.agents[role] is h and h.station.name == role
    assert not third.agents


def test_a_station_gone_on_to_a_third_ship_replays_by_both_roads():
    w, b, hull = _brig_alongside()
    third = _a_third_ship(w)
    stage, act = _stages()
    h = _seat(hull, act)
    man = hull.people.captain
    _run_until(w, lambda: man.hull == w.own.id, 1.5)
    h.door_act("stand_down", "to mend my seat", "its own word")
    e = w.world_order(f"person: {man.name} comes aboard the Third")
    assert e.data.get("result") == "done", e.text
    w.run(60)
    assert _seated_anew(hull, "captain") is h and h.world is third and h.visiting
    w.run(60)
    e = w.world_order(f"person: {man.name} comes aboard the X")
    assert e.data.get("result") == "done", e.text
    w.run(60)
    assert hull.agents["captain"] is h and not h.visiting
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        for mine, its in ((w, copy), (hull, copy.hulls[b.id]), (third, copy.hulls[third.id])):
            assert its.log.digest() == mine.log.digest(), road
        assert not copy.hulls[b.id].agents["captain"].visiting, road


def test_a_station_let_go_at_home_goes_abroad_with_its_man():
    """...and one he let go in his own ship before he went visiting."""
    from freesail.agents import tools

    w, b, hull = _brig_alongside()
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    made = captain_station(policy, 3600, world=hull)
    h = Harness(hull, made, Fake([lambda last, turns: Reply()], loop=True))
    h.start()
    man = hull.stations.holder(h.station.name)
    h.stand_down("to rest", by="its own word")
    M.put_aboard(w, man, w.own, "quarterdeck")
    again = _seated_anew(hull, "captain")
    said = str(tools.call(again.world, again.station.name, "submit_order", {"text": "where am i"}))
    assert "Nobody is named" not in said and "a visitor, of the X" in said, said
    M.put_aboard(w, man, hull, "quarterdeck")
    assert hull.agents["captain"] is h and not h.visiting


@pytest.mark.parametrize("home", ["before he is seated", "as he is seated"])
def test_a_captain_let_go_abroad_and_seated_again_at_home_has_his_ship(home, monkeypatch):
    """Package 152 (carried fault 388), where it meets carried fault 318: a captain seated again
    has the ship, by the post he has at home and not by where his station was as he was asked;
    in a save from before 318 it comes home in the act of being taken again."""
    w, b, hull = _brig_alongside()
    h = _seat(hull, lambda last, turns: Reply())
    man = hull.people.captain
    M.put_aboard(w, man, w.own, "quarterdeck")
    assert h.visiting
    h.stand_down("to rest", by="its own word")
    with monkeypatch.context() as older:
        if home == "as he is seated":
            older.setattr(M, "_what_he_let_go_follows", lambda *a: None)
        M.put_aboard(w, man, hull, "quarterdeck")
    assert h.visiting is (home == "as he is seated")
    h.reseat(Fake([lambda last, turns: Reply()], loop=True), identity="another", door="mcp")
    assert not h.visiting and hull.agents["captain"] is h
    assert h.agent.has_deck and hull.captain.seated and not hull.captain.stand_in


def _our_officer_let_go(w):
    h, man = _an_officer_of_ours(w)
    h.stand_down("to rest", by="its own word")
    return h, man


def _she_can_be_given_the_deck(w, h) -> None:
    again = _seated_anew(w.own, "officer of the watch")
    assert again is h and not h.visiting and w.own.agents["officer of the watch"] is h
    assert w.submit("you have the deck").kind != "order.rejected" and h.agent.has_deck


@pytest.mark.parametrize("before", [True, False], ids=["let go, then sent", "sent, then let go"])
def test_the_watch_is_manned_in_her_when_her_officer_has_gone_into_a_prize(before):
    """The code reader on efd4f2fb, and the lead's ruling: a station is its ship's post. Let go at
    home, it left her with the man who had held it, who was another ship's now, and whoever took the
    Amazon's watch was put in the prize as a passenger."""
    w, b, hull = _brig_alongside()
    if before:
        h, man = _our_officer_let_go(w)
    else:
        man = w.stations.holder("officer of the watch")
    w.registry.rehome(man, b.id)  # as a prize master is made hers (`prizes._put_master`)
    M.put_aboard(w, man, hull, "quarterdeck")
    if not before:
        h, _ = _our_officer_let_go(w)
    assert h.world is w.own or h.world is w
    _she_can_be_given_the_deck(w, h)
    assert not [n for n in hull.agents if "officer of the watch" in n]


def test_a_prizes_captains_seat_is_the_prizes_and_the_watch_he_left_is_his_ships():
    """The journals' reader on d0ee5acf, and the lead's ruling (nudge 521): which ship's post a
    station is, is told by the station. The X's captain's seat, let go by our officer who had her as
    prize master, was sent home to our watch, and a model that asked for the X's captain's was put
    there; and the X's was refused to everybody else as held."""
    from freesail.agents.remote import home_harness
    from freesail.world import prizes

    w, b, hull = _brig_alongside()
    h, man = _an_officer_of_ours(w)
    prizes._put_master(w, man, w.own, hull, {})
    assert h.world is hull and h.station.name == "captain"
    assert home_harness(hull, "captain") is h
    assert home_harness(w.own, "officer of the watch") is None  # nobody holds our watch
    h.stand_down("to rest", by="its own word")
    again = _seated_anew(hull, "captain")
    assert again is h and h.world is hull and hull.agents["captain"] is h
    assert "aboard the X" in _order(hull, "captain", "where am i")
    assert "not the deck" not in _order(hull, "captain", "heave to")
    # our watch is manned in our ship meanwhile, and he turns nobody out of it as he comes home
    other, _man = _an_officer_of_ours(w)
    assert other is not h and w.own.agents["officer of the watch"] is other
    w.registry.rehome(man, w.own.id)
    M.put_aboard(w, man, w.own, "quarterdeck")
    assert w.own.agents["officer of the watch"] is other and other.world is w.own
    # ...and he is home without a post, and told so (nudge 546). By hand: no order of the game's
    # brings a man home so with his seat still held (his prize burnt or retaken, it is let go)
    assert h.world is w.own and h.station.name == man.name.lower()
    assert "without a post in her" in h.station.brief and "visitor" not in h.station.brief
    said = _order(w.own, h.station.name, "heave to")
    assert "gives no order" in said and "another ship" not in said
    # the watch let go is free: to a door that asks, though he is in her
    other.stand_down("to rest", by="its own word")
    assert home_harness(w.own, "officer of the watch") is other
    assert _seated_anew(w.own, "officer of the watch") is other and not other.agent.released


@pytest.mark.slow
@pytest.mark.parametrize("held", [True, False], ids=["held still", "let go and taken again"])
def test_a_prize_master_and_our_watch_are_both_seated_by_every_road_of_a_load(held):
    """The lead's ruling (nudge 530): when her officer goes into a prize with his seat it is the
    prize's captain's, and our watch is a post nobody holds. A load by the transcripts STOPPED ("a
    game has one harness to a station"): it makes every seat at the game's start, and these two
    began at one station. The second waits until the first has gone. Every step an order's own."""
    from tests.test_prizes import _frigate

    watch = "officer of the watch"
    w = _frigate(7)
    w.submit("set plain sail")
    w.submit("heave to")
    w.world_order('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest')
    w.world_order('ship "X": intent bound for Brest')
    w.run(61)
    w.world_order('ship "X": order heave to for a watch')
    w.run(120)
    w.world_order('ship "X": order strike the colours')
    w.run(5)
    # the mate who is sent as her prize master, given our watch, and a model at it
    w.world_order(f"person: Mr Ward comes aboard as {watch}")
    h, man = _an_officer_of_ours(w)
    assert man.name == "Mr Ward"
    w.run(60)
    assert w.submit("take possession of her").kind == "prize.taken"
    hull = w.vessels.find("X").crew
    assert hull.agents["captain"] is h
    w.run(30)
    if not held:
        h.door_act("stand_down", "to rest", "its own word")
        w.run(30)
        assert _seated_anew(hull, "captain") is h and h.world is hull
        w.run(30)
    other, _man = _an_officer_of_ours(w)
    manned = w.clock.tick
    assert other is not h and other.world is w.own
    w.run(330)

    def seats(g) -> list:
        return sorted(
            (hid, name, a.ident, a.agent.state, a.agent.seatings, len(a.transcript))
            for hid, there in g.hulls.items()
            for name, a in there.agents.items()
        )

    assert [(hid, name) for hid, name, *_ in seats(w)] == [(hull.id, "captain"), (w.own.id, watch)]
    data = json.loads(json.dumps(w.save()))
    # to a moment before our watch was manned: the prize's captain's seat alone, and nobody waits
    # to take the watch from one whom a door has given it to since (nudge 547)
    early = replay.replay(data, ship_factory, road=replay.BY_TRANSCRIPT, until_tick=manned - 5)
    assert [(hid, name) for hid, name, *_ in seats(early)] == [(hull.id, "captain")]
    since, _man = _an_officer_of_ours(early)
    early.run(60)
    assert early.own.agents[watch] is since and [n for n in early.own.agents] == [watch]
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert seats(copy) == seats(w), road
        assert not copy.__dict__.get("replay_partings"), road
        for hid, there in w.hulls.items():
            assert copy.hulls[hid].log.digest() == there.log.digest(), (road, hid)


@pytest.mark.slow
def test_a_seat_not_taken_yet_goes_nowhere_with_the_man_who_will_have_it():
    """The local reader on 24eda90b (nudge 546), older for a single seat. Our officer goes aboard
    the X by the boat and comes home, and a model is seated at our watch after that. A load by the
    transcripts makes the seat at the game's start, and it was carried aboard the X with him, for a
    station he held: the X's log was another."""
    w, b, hull = _brig_alongside()
    man = w.stations.holder("officer of the watch")
    assert w.submit(f"send the boat to the X with {man.name}").kind != "order.rejected"
    _run_until(w, lambda: man.hull == b.id and not w.dealings.boat.away, 2.0)
    assert w.submit(f"send the boat to the X for {man.name}").kind != "order.rejected"
    _run_until(w, lambda: man.hull == w.own.id and not w.dealings.boat.away, 2.0)
    h, him = _an_officer_of_ours(w)
    assert him is man
    w.run(330)
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert not copy.__dict__.get("replay_partings"), road
        assert [(n, a.ident) for n, a in copy.agents.items()] == [(h.station.name, h.ident)], road
        for hid, there in w.hulls.items():
            assert copy.hulls[hid].log.digest() == there.log.digest(), (road, hid)


def _an_officer_of_ours(w):
    from freesail.agents.agent import officer as officer_station

    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    made = officer_station(policy, world=w.own)
    h = Harness(w.own, made, Fake([lambda last, turns: Reply()], loop=True))
    h.start()
    return h, w.stations.holder(h.station.name)


def _order(hull, station: str, text: str) -> str:
    from freesail.agents import tools

    return str(tools.call(hull, station, "submit_order", {"text": text}))


def test_a_post_another_man_is_bound_to_is_his_and_not_the_visitors():
    w, b, hull = _brig_alongside()
    h, man = _our_officer_let_go(w)
    M.put_aboard(w, man, hull, "quarterdeck")
    assert h.visiting and h.world is hull  # on a visit, and the post is his still
    other = next(p for p in w.people.people if p is not man and p is not w.people.captain)
    w.stations.bind("officer of the watch", other)
    _she_can_be_given_the_deck(w, h)
    assert w.stations.holder("officer of the watch") is other


def test_the_owners_hand_fetches_home_one_of_ours_from_another_ship():
    """The journals' reader's third may: "comes aboard the Amazon" said that he was aboard already,
    he being in another ship. It is the way round that was given for a station let go abroad."""
    w, b, hull = _brig_alongside()
    ours = w.stations.holder("officer of the watch")
    M.put_aboard(w, ours, hull, "quarterdeck")
    e = w.world_order(f'person: "{ours.name}" comes aboard the {w.ship.name}')
    assert e.data.get("result") == "done" and str(ours.hull) == str(w.own.id), e.text
    again = w.world_order(f'person: "{ours.name}" comes aboard the {w.ship.name}')
    assert "aboard already" in again.text


def test_a_station_taken_again_while_its_man_is_in_the_boat_is_his_when_she_lands_him():
    w, b, hull, h, man = _let_go_abroad()
    w.submit(f"send the boat to the X with {man.name}")
    _run_until(w, lambda: man.where == "boat", 0.5)
    again = _seated_anew(hull, "captain")
    assert again is h and h.visiting
    _run_until(w, lambda: man.hull == b.id, 1.5)
    assert not h.visiting and hull.agents["captain"] is h


def test_a_station_let_go_abroad_in_a_save_of_before_is_taken_again_at_home(tmp_path):
    """The owner's own: saved with the visitor's station let go and left abroad, its man home."""
    w, b, hull, h, man = _let_go_abroad()
    man.hull, man.where = b.id, "quarterdeck"  # as the build before brought him home, alone
    assert h.world is w.own and "captain" not in hull.agents
    w.run(60)
    saved = replay.save_to_file(w, tmp_path / "before.json")
    copy, report = replay.load_report(saved, ship_factory)
    assert report.how == "checkpoint"
    there = copy.hulls[b.id]
    again = _seated_anew(there, "captain")
    assert there.agents["captain"] is again and not again.visiting


def test_a_station_let_go_abroad_and_taken_again_at_home_replays_by_both_roads():
    """...and with nothing done but by orders and the doors, both roads come to the same logs."""
    w, b, hull = _brig_alongside()
    stage, act = _stages()
    h = _seat(hull, act)
    man = hull.people.captain
    _run_until(w, lambda: man.hull == w.own.id, 1.5)
    h.door_act("stand_down", "to mend my seat", "its own word")
    e = w.world_order(f"person: {man.name} comes aboard the X")
    assert e.data.get("result") == "done", e.text
    w.run(60)
    assert man.hull == b.id and hull.agents["captain"] is h and not h.visiting
    assert _seated_anew(hull, "captain") is h
    w.run(120)
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        there = copy.hulls[b.id]
        assert copy.log.digest() == w.log.digest(), road
        assert there.log.digest() == hull.log.digest(), road
        assert not there.agents["captain"].visiting, road


def test_a_captive_put_aboard_the_captor_stands_his_station_down_by_the_handovers_rule():
    """The hook package 74 calls: `seat="stands down"`."""
    w, b, hull = _brig_alongside()
    h = _seat(hull, lambda last, turns: Reply(text="Carrying on."))
    captain = hull.people.captain
    w.run(300)
    kind, text, data = M.put_aboard(
        w,
        captain,
        w.own,
        "quarterdeck",
        seat="stands down",
        why="taken in the prize",
        by="the captor",
    )
    assert kind == "person.aboard" and captain.hull == w.own.id
    assert h.agent.released and hull.agents["captain"] is h  # released, kept for a reseat
    assert any(e.kind == "agent.stopped" and "stood down by the captor" in e.text for e in hull.log)
    assert hull.stations.holder("captain") is captain  # the binding stands; the deck the book's


def test_the_boarders_officer_stands_on_the_deck_won_and_his_station_follows_him():
    from freesail.agents.agent import officer as officer_station
    from freesail.combat import boarding as B
    from tests.test_fight import _laid_aboard

    # the officer's survival is the fight's draw. Package 115 D1 (the lead's ruling (A)): the
    # deck won is a privateer brig's, laid aboard within the throw (`_laid_aboard`), a French
    # frigate at her own temper holding her deck (truth 7-181a). OLD: the frigate at seed 1,
    # Mr Freeman standing (the default seed's Mr Pearce killed at 530). NEW: the brig at seed
    # 1, Mr Freeman by the same muster standing; he stands at seeds 1 to 59 alike, the deck
    # carried in the second round at each
    w, v, enemy = _laid_aboard("privateer brig", seed=1)
    lieutenant = B.boarders_officer(w)
    assert lieutenant is not None and lieutenant.role == "first lieutenant"
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    h = Harness(
        w,
        officer_station(policy, world=w),
        Fake([lambda last, turns: Reply(text="Aye.")], loop=True),
    )
    h.start()
    assert w.stations.holder("officer of the watch") is lieutenant
    w.submit("serve out the small arms")
    w.run(400)
    assert w.submit("boarders away").kind == "action.boarders"
    for _ in range(B.CONTEST_ROUNDS + 1):
        w.run(60)
        f = B.fight_of(w.ship)
        if f is not None and f.over:
            break
    assert f is not None and f.over == "carried"
    # package 74 (the design's §2.3): the officer on the deck won takes possession of her
    # and is her prize master, her `captain`'s station his and his harness carried into it,
    # his home the prize (`registry.rehome`) with his own ship's station written for his
    # return. The pin moved by 74: on the trunk he stood on her deck as a visitor at the
    # voice station of 82b, his home his own ship.
    from freesail.world import prizes as P

    assert lieutenant.hull == v.id and lieutenant.home == v.id
    assert (P.record_of(v) or {}).get("master") == lieutenant.name
    assert h.world is enemy and enemy.agents["captain"] is h and h.station.name == "captain"
    assert h._home is not None and h._home[0] == w.own.id  # his own ship's station kept
    assert enemy.stations.holder("captain") is lieutenant and enemy.people.captain is lieutenant
    assert any(e.kind == "person.moved" and "leads the boarders" in e.text for e in w.log)
    assert any(e.kind == "person.aboard" and "with the boarders" in e.text for e in enemy.log)
    assert any(e.kind == "person.aboard" and "as prize master" in e.text for e in enemy.log)
    assert "a visitor" not in M.where_am_i(w, lieutenant)


def test_the_boarders_officer_killed_in_the_round_leaves_the_deck_carried_and_the_party_leads_on():
    """Package 97: under the default seed the first lieutenant falls in the boarding (her
    Health reads her own people since the binding; on the trunk it read the running block's,
    the Medusa's, and killed her man of the same post): the deck is carried all the same.
    Package 74 (the design's §2.3, on the same function `boarding._officer_on_her_deck`):
    the senior standing of the party on her deck leads on and takes possession of her as
    her prize master. The pin moved by 74: on the trunk none led on."""
    from freesail.agents.agent import officer as officer_station
    from freesail.combat import boarding as B
    from tests.test_fight import _laid_aboard

    # package 115 D1 (the lead's ruling (A)): the privateer brig laid aboard within the throw
    # (`_laid_aboard`); OLD the French frigate at the default seed 7, Mr Pearce killed at 530
    # by a tomahawk and Mr Ward leading on; NEW the brig at seed 60, the first seed from 1 at
    # which the first lieutenant falls in her boarding
    w, v, enemy = _laid_aboard("privateer brig", seed=60)
    lieutenant = B.boarders_officer(w)
    assert lieutenant is not None and lieutenant.name == "Mr Gordon"
    h = Harness(
        w,
        officer_station(SamplingPolicy.in_lockstep(300, "notable", "urgent"), world=w),
        Fake([lambda last, turns: Reply(text="Aye.")], loop=True),
    )
    h.start()
    w.submit("serve out the small arms")
    w.run(400)
    assert w.submit("boarders away").kind == "action.boarders"
    for _ in range(B.CONTEST_ROUNDS + 1):
        w.run(60)
        f = B.fight_of(w.ship)
        if f is not None and f.over:
            break
    assert f is not None and f.over == "carried"
    assert lieutenant.dead and lieutenant.hull == w.own.id
    # OLD (the frigate, seed 7): (530, "Mr Pearce is killed: a blow of a tomahawk.")
    killed = [e for e in w.log if e.kind == "person.killed" and "Mr Gordon" in e.text]
    assert [(e.tick, e.text) for e in killed] == [
        (701, "Mr Gordon is killed: a pistol ball in the breast.")
    ]
    assert B.boarders_officer(w) is None
    from freesail.world import prizes as P

    led = [e.text for e in w.log if "leads the boarders on, their officer fallen" in e.text]
    # OLD (the frigate, seed 7): Mr Ward led on
    assert len(led) == 1 and led[0].startswith("Mr Bowen ")
    rec = P.record_of(v) or {}
    assert rec.get("master") == "Mr Bowen" and rec.get("how") == "carried by boarding"
    leader = enemy.people.find("Mr Bowen")
    assert leader is not None and leader.hull == v.id and leader.home == v.id
    assert enemy.stations.holder("captain") is leader


def test_the_director_sends_a_person_aboard_another_ship_by_the_boat_and_doubts_it_far_off():
    from freesail.world import orders as WO

    w, b, hull = _brig_alongside()
    assert (
        w.world_order('person: make "Mr Veale", a clerk, aboard in the cabin', "the test").data[
            "result"
        ]
        == "done"
    )
    veale = w.people.find("Mr Veale")
    assert WO.doubt(w, WO.parse('person: "Mr Veale" goes aboard the X by the boat')) is None
    e = w.world_order('person: "Mr Veale" goes aboard the X by the boat', "the test")
    assert e.data.get("result") == "done", e.text
    assert veale.where == "boat" and w.dealings.boat.away
    w.run(1500)
    assert veale.hull == b.id and veale.home == w.own.id
    assert "aboard the X" in M.where_am_i(w, veale) and "a visitor" in M.where_am_i(w, veale)
    assert hull.people.find_aboard("Mr Veale") is veale and hull.people.find("Mr Veale") is None
    # far off, the move is doubted and not refused
    far = hove_to_world()
    far.world_order('ship: a merchant brig "Far" of Britain at 49 45 N 5 30 W, bound for Falmouth')
    far.world_order('ship "Far": intent bound for Falmouth')
    far.world_order('person: make "Mr Veale", a clerk, aboard in the cabin', "the test")
    far.run(60)
    doubt = WO.doubt(far, WO.parse('person: "Mr Veale" goes aboard the Far by the boat'))
    assert doubt is not None and "not sent so far" in doubt


def test_from_a_strangers_deck_the_players_ship_is_not_found_by_her_name():
    """The door's reader of carried fault 175's firing, an older hole: from the brig's deck,
    which has the frigate only as "a frigate", a captain's `chase the Amazon` gave chase to
    her, a bearing of her by name was given, and a standing order fired on her; a name of no
    ship was refused. Her name is refused from that deck now as a name of no ship is, typed
    and fired, and "the frigate" finds her."""
    from freesail.agents import tools
    from freesail.agents.agent import CAPTAIN
    from freesail.api import sail_keys

    w, b, hull = _brig_alongside()
    _seat(hull, lambda last, turns: Reply())
    amazon = w.vessels.get(w.own.id)
    assert amazon.name == "Amazon" and not sail_keys.name_known(hull, amazon)

    def said(text: str) -> str:
        return str(tools.call(hull, CAPTAIN, "submit_order", {"text": text}))

    for form in ("chase the {}", "make out the {}", "take a bearing of the {}"):
        hers, nobodys = said(form.format("Amazon")), said(form.format("Qwerty"))
        assert hers.replace("Amazon", "Qwerty").replace("amazon", "qwerty") == nobodys, form
        assert "not carried out" in hers
    done = len(hull.log.of_kind("helm.set"))
    assert "entered" in said('standing order "x": every 3 minutes then chase the Amazon')
    w.run(400)
    fired = [e for e in hull.log.all() if e.actor == "standing order 'x'"]
    assert fired and {e.kind for e in fired} == {"order.rejected"}
    assert len(hull.log.of_kind("helm.set")) == done
    assert "not carried out" not in said("make out the frigate")


def _until_visiting():
    """The brig's captain aboard the frigate as a visitor, his orders given there."""
    w, b, hull = _brig_alongside()
    stage, act = _stages()
    h = _seat(hull, act)
    captain = hull.people.captain
    _run_until(w, lambda: captain.hull == w.own.id and stage["n"] >= 2, 1.5)
    assert h.visiting and h.world is w.own
    return w, b, hull, h, captain, stage


def _replays_alike(w, b, hull):
    data = json.loads(json.dumps(w.save()))
    assert data["agents"] == [] and [blk["id"] for blk in data["hulls"]] == [b.id]
    record = data["hulls"][0]["agents"][0]
    assert record["seated_on"] == b.id and record["station"]["name"] == "captain"
    out = {}
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert copy.hulls[b.id].log.digest() == hull.log.digest(), road
        out[road] = copy
    return out


def test_a_save_taken_mid_visit_replays_by_both_roads_with_the_harness_visiting():
    """The lead's finding on step 1: a save taken while his person is a visitor carried the
    voice as his station and was grouped under his own hull, so the transcript road seated a
    passenger on the brig and his orders had no deck. The save carries the station of his
    seating; both roads give both logs the same digests, the copy's harness visiting on the
    copy's own hull; and a save taken while he is in the host's boat on the way home, the
    harness still on the host, replays the same."""
    w, b, hull, h, captain, stage = _until_visiting()
    voice = M.visitor_name(w, captain, w.own, "captain")  # package 82b, item 2
    for road, copy in _replays_alike(w, b, hull).items():
        ch = copy.agents.get(voice)
        assert ch is not None and ch.visiting and ch.world is copy.own, road
        assert "captain" not in copy.hulls[b.id].agents, road
        assert copy.hulls[b.id].stations.holder("captain").name == captain.name, road
    # in the host's boat on the way home: his whereabouts a boat's, the harness on the host
    _run_until(w, lambda: captain.hull is None and captain.where == "boat" and h.visiting, 1.0)
    assert h.world is w.own
    for road, copy in _replays_alike(w, b, hull).items():
        assert copy.agents.get(voice) is not None and copy.agents[voice].visiting, road
    # and home: the harness his own station's again on his hull
    _run_until(w, lambda: captain.hull == b.id and not h.visiting, 1.0)
    for road, copy in _replays_alike(w, b, hull).items():
        assert copy.hulls[b.id].agents["captain"].world is copy.hulls[b.id], road
        assert not copy.hulls[b.id].agents["captain"].visiting, road


def test_a_boat_refused_beyond_the_pull_leaves_no_hull_made_for_nothing():
    """The lead's second finding: the player's `send the boat to the <ship>` named a far body
    beyond a boat's pull, was refused in words, and left her promoted to a hull. Refused by
    her far body's distance, she keeps no hull; within reach her hull is made as the boat
    goes."""
    w = hove_to_world()
    w.world_order('ship: a merchant brig "Far" of Britain at 49 45 N 5 30 W, bound for Falmouth')
    w.world_order('ship "Far": intent bound for Falmouth')
    w.run(60)
    far = w.vessels.find("Far")
    assert far.crew is None
    e = w.submit("send the boat to the Far with the master")
    assert e.kind == "order.rejected" and "beyond a boat's pull" in e.text, e.text
    assert far.crew is None and far.id not in w.hulls
    assert w.people.find("the master").aboard and not w.dealings.boat.away


def test_the_save_written_when_a_model_leaves_a_consort_opens_in_a_new_process(tmp_path):
    """Carried fault 294, from the owner's squadron game (23 December): the game writes a save when
    a model leaves its station, handed the ship the station was in. Aboard a consort that was a
    hull, the checkpoint's root a hull and the file named by her seed, and none of them opened. The
    save is the game's whichever ship is asked for, and a process just started takes it up from its
    checkpoint; so is any other of a hull, by the one road every save passes."""
    import subprocess
    import sys
    import threading

    from freesail.agents.remote import Desk
    from freesail.core import replay

    w, _b, hull = _brig_alongside()
    desk = Desk(threading.RLock(), lambda: w, saves_dir=tmp_path / "saves")
    desk.mark(w)
    h = _seat(hull, lambda last, turns: Reply())
    w.run(30)
    h.stand_down("the test")
    (left,) = (tmp_path / "saves").glob("*.json")
    assert left.name == f"freesail-seed{w.seed}-tick{w.clock.tick}.json"
    handed = replay.save_to_file(hull, tmp_path / "handed.json")
    code = (
        "import sys; from freesail.core.replay import load_report\n"
        "for p in sys.argv[1:]:\n"
        "    w, r = load_report(p); print(type(w).__name__, r.how, w.clock.tick, len(w.hulls))"
    )
    read = subprocess.run(
        [sys.executable, "-c", code, str(left), str(handed)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    line = f"World checkpoint {w.clock.tick} {len(w.hulls)}"
    assert read.stdout.splitlines() == [line, line], (read.stdout, read.stderr[-600:])


@pytest.mark.parametrize(
    ("aboard", "more_s"),
    [
        ("a consort", 900),
        ("the first ship", 900),
        ("a consort, the first ship's speaking", 0),
        ("the first ship, her master asked in the same second", 0),
    ],
)
def test_the_save_of_a_model_that_leaves_by_its_own_reply_is_of_a_whole_second(
    aboard, more_s, tmp_path, monkeypatch
):
    """The code reader of 23 December on the save above: a model that calls `opt_out` itself is
    heard within the tick, with its ship current and the followed ship's second half played. The
    file was named by the consort's seed and held a log it had not the digest of. It is written
    when the second is whole: named by the game's seed, read from its checkpoint by a new process,
    and at the same second a quarter of an hour on what the game played on is, every ship of it.
    Where a model aboard the first ship speaks in the second the consort's leaves, after it, the
    save has its words: written at once it had the half of that second."""
    import json
    import subprocess
    import sys
    import threading

    from freesail.agents import call
    from freesail.agents.remote import Desk
    from freesail.core import replay

    w, _b, hull = _brig_alongside()
    said: list[str] = []
    desk = Desk(threading.RLock(), lambda: w, saves_dir=tmp_path / "saves", say=said.append)
    desk.mark(w)
    asked: list[int] = []

    def leaves(last, turns):  # type: ignore[no-untyped-def]
        asked.append(w.clock.tick)
        return Reply(calls=(call("opt_out"),)) if len(asked) == 2 else Reply()

    h = _seat(w.own if aboard.startswith("the first ship") else hull, leaves)
    heard: list[int] = []
    if "her master" in aboard:
        # two stations of one ship are asked in the same seconds, the one that leaves first

        def noted(last, turns):  # type: ignore[no-untyped-def]
            heard.append(w.clock.tick)
            return Reply(text=f"The {len(heard)}. word of the master's.")

        policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
        Harness(w.own, master_station(policy, world=w.own), Fake([noted], loop=True)).start()
    if "speaking" in aboard:
        # the first ship's stations come last in the second, the consort's tick being within it:
        # her captain says a word in the second the consort's model leaves in
        hers, on_tick = _seat(w.own, lambda last, turns: Reply()), Harness.on_tick

        def heard(self):  # type: ignore[no-untyped-def]
            on_tick(self)
            if self is hers and h.agent.released and w.clock.tick == asked[-1]:
                w.submit("say all is well", actor="the captain")

        monkeypatch.setattr(Harness, "on_tick", heard)
    for _ in range(900):
        w.tick()
        if h.agent.released:
            break
    assert h.agent.released and len(asked) == 2
    (left,) = (tmp_path / "saves").glob("*.json")
    assert left.name == f"freesail-seed{w.seed}-tick{w.clock.tick}.json" == replay.save_name(hull)
    assert w.clock.tick == asked[-1]
    digest = w.log.digest()
    assert any(str(left) in s and digest[:16] in s for s in said), said
    read = subprocess.run(
        [sys.executable, "-c", WHOLE_GAME, str(left), str(more_s)],
        capture_output=True,
        text=True,
        timeout=240,
    )
    assert read.returncode == 0, read.stderr[-800:]
    how, why, at_first, after = json.loads(read.stdout.splitlines()[-1])
    assert how == "checkpoint", why
    assert at_first == _whole_game(w)
    if "speaking" in aboard:
        assert any(e.tick == asked[-1] and "all is well" in e.text for e in w.own.log)
    if "her master" in aboard:
        assert heard[-1] == asked[-1] and len(heard) == 2  # and it is in the save, as compared
    w.run(more_s)
    assert after == _whole_game(w)


def test_a_save_asked_in_a_second_that_is_never_finished_is_of_the_last_whole_one(
    tmp_path, monkeypatch
):
    """The clock stopped by a fault in the second a model leaves in, after it (`core.fault`: that
    second is out of the record): what is written is the game to its last whole second, with no
    checkpoint of half a one beside it, and it opens."""
    import threading

    from freesail.agents.remote import Desk

    w, _b, hull = _brig_alongside()
    desk = Desk(threading.RLock(), lambda: w, saves_dir=tmp_path)
    desk.mark(w)
    asked: list[int] = []

    def leaves(last, turns):  # type: ignore[no-untyped-def]
        asked.append(w.clock.tick)
        return Reply(calls=(call("opt_out"),)) if len(asked) == 2 else Reply()

    h = _seat(hull, leaves)
    hers, on_tick = _seat(w.own, lambda last, turns: Reply()), Harness.on_tick

    def breaks(self):  # type: ignore[no-untyped-def]
        on_tick(self)
        if self is hers and h.agent.released:
            raise RuntimeError("planted")

    monkeypatch.setattr(Harness, "on_tick", breaks)
    with pytest.raises(RuntimeError, match="planted"):
        w.run(300)
    assert w.fault is not None and w.clock.tick == asked[-1] - 1
    (left,) = tmp_path.iterdir()
    assert left.suffix == ".json"
    monkeypatch.setattr(Harness, "on_tick", on_tick)
    again, report = replay.load_report(left, ship_factory)
    assert report.how == "replay" and again.clock.tick == w.clock.tick
    assert again.log.digest() == w.log.digest()


@pytest.mark.parametrize("why", ["no space left", "no folder can be made"])
def test_a_disk_that_will_not_take_a_leaving_save_is_told_and_is_nothing_in_the_game(
    why, tmp_path, monkeypatch
):
    """Nudges 456 and 459: a model leaves by its own reply and the save asked then cannot be
    written, for want of space or because a file stands where its folder should be. The
    owner is told on the server's window, the seat keeps no name of a file that is not there, the
    clock goes on, and nothing of it is in the game: saved later, its replay is the same."""
    import threading
    from types import SimpleNamespace

    from freesail.agents.remote import Desk

    w, _b, hull = _brig_alongside()
    said: list[str] = []
    (tmp_path / "a file").write_text("in the way", encoding="utf-8")
    place = tmp_path / ("saves" if why == "no space left" else "a file/saves")
    desk = Desk(threading.RLock(), lambda: w, saves_dir=place, say=said.append)
    seat = SimpleNamespace(saves=["an earlier one"])
    asked: list[int] = []

    def leaves(last, turns):  # type: ignore[no-untyped-def]
        asked.append(w.clock.tick)
        return Reply(calls=(call("opt_out"),)) if len(asked) == 2 else Reply()

    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    model = Fake([leaves], loop=True)
    h = Harness(hull, captain_station(policy, 3600, world=hull), model, save=desk._saver(seat))
    h.model_name, h.door = "the fake", "runner"
    h.start()

    def full(*_a, **_k):  # type: ignore[no-untyped-def]
        raise OSError(28, "No space left on device")

    if why == "no space left":
        monkeypatch.setattr(replay, "save_and_say", full)
    w.run(300)
    assert h.agent.released and w.fault is None
    assert seat.saves == ["an earlier one"]
    assert len(said) == 1 and "could not be saved" in said[0], said
    assert why != "no space left" or "No space left" in said[0]
    # asked between ticks it is the asker's to hear, as it was
    monkeypatch.setattr(replay, "save_and_say", full)
    with pytest.raises(OSError):
        replay.save_to_file(w, tmp_path / "now.json", failed=lambda e: None)
    monkeypatch.undo()
    w.run(60)
    path = replay.save_to_file(w, tmp_path / "later.json", checkpoint=False)
    again, report = replay.load_report(path, ship_factory)
    assert report.how == "replay" and _whole_game(again)[1] == _whole_game(w)[1]
    assert not any("space" in e.text.lower() for x in w.hulls.values() for e in x.log)


def _whole_game(w):
    """Every ship's place, heading, reckoning and log, what each of her stations has been asked
    and has written, and the time."""
    ships = {}
    for name, h in sorted(w.hulls.items()):
        p = h.position
        stations = {
            who: [a.agent.samples, a.agent.released, len(a.journal.entries), a.agent.word]
            for who, a in sorted(h.agents.items())
        }
        nav = getattr(h, "navigation", None)
        by_account = nav.account_now() if nav is not None else None
        account = [by_account.lat_deg, by_account.lon_deg] if by_account is not None else None
        at = [p.lat_deg, p.lon_deg, float(h.ship.heading)]
        ships[name] = [at, account, h.log.digest(), stations]
    return [w.clock.tick, ships]


WHOLE_GAME = """
import json, sys
from freesail.api.session import ship_factory
from freesail.core.replay import load_report
from tests.test_between_hulls import _whole_game
w, r = load_report(sys.argv[1], ship_factory)
first = _whole_game(w)
w.run(int(sys.argv[2]))
print(json.dumps([r.how, r.checkpoint, first, _whole_game(w)]))
"""


@pytest.mark.slow
def test_a_hosts_captains_word_is_no_leave_for_a_visitors_own_ship_and_ends_none():
    """The officer's reader on de02c661 (nudge 557), where the visitor's line and the leave's meet.
    Our officer has our captain's leave to tack, and goes aboard the X. Her captain, a model, tells
    him to set the royals, and he might set OURS when he was home; or answers him "do not tack
    ship", and our captain's leave was gone. Nothing in normal play gives anyone another ship's
    captain's voice (carried fault 343). A game saved while he is aboard her has the same leave."""
    from freesail.agents import tools
    from freesail.agents.agent import captain as captain_station
    from freesail.world import reports

    w, b, hull = _brig_alongside()
    h, man = _an_officer_of_ours(w)
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    script = [lambda last, turns: Reply()]
    hers = Harness(hull, captain_station(policy, world=hull), Fake(script, loop=True))
    hers.start()
    w.run(5)

    def stands(harness) -> list[str]:
        return [x.text for x in reports.leaves_of(harness.world.ship, harness.agent)]

    def captain(tool, **said) -> str:
        return str(tools.call(hull, "captain", tool, said))

    assert w.submit("you may tack ship").kind != "order.rejected" and stands(h) == ["tack ship"]
    assert w.submit(f"send the boat to the X with {man.name}").kind != "order.rejected"
    _run_until(w, lambda: man.hull == b.id and not w.dealings.boat.away, 2.0)
    his = h.station.name
    assert "set the royals" in captain("submit_order", text=f"tell the {his} to set the royals")
    assert stands(h) == ["tack ship"]
    captain("submit_order", text=f"tell the {his} not to tack ship")
    assert stands(h) == ["tack ship"]
    ask = "ask the captain may I set the royals and tack ship?"
    assert "asks the captain" in str(tools.call(hull, his, "submit_order", {"text": ask}))
    w.run(3)
    assert captain("answer", text="Yes, set the royals, but do not tack ship") == "Heard."
    assert stands(h) == ["tack ship"]
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert stands(copy.hulls[hull.id].agents[his]) == ["tack ship"], road
    # a checkpoint of an older build, which kept no leave as he spoke: it is read again in HIS OWN
    # ship's log, by the name of his station in her, and stands
    kept = (h.agent.leaves, h.agent.bidden, h.agent.ordered, h.agent.heard_upto)
    h.agent.leaves, h.agent.bidden, h.agent.allowances = None, [], {"tack ship": ""}
    assert reports.heard_at_load(w) == [], h.agent.notices
    assert [tuple(x)[1] for x in h.agent.leaves] == ["tack ship"]
    h.agent.leaves, h.agent.bidden, h.agent.ordered, h.agent.heard_upto = kept
    assert w.submit(f"send the boat to the X for {man.name}").kind != "order.rejected"
    _run_until(w, lambda: man.hull == w.own.id and not w.dealings.boat.away, 2.0)
    assert h.station.name == "officer of the watch" and stands(h) == ["tack ship"]


def test_a_prize_master_of_an_older_save_is_told_of_no_leave_that_has_lapsed(tmp_path):
    """The officer's reader on de02c661 (nudge 574): our officer had leave from his captain, and is
    given a prize. An older build's save of it said, "Leave the captain had given the captain has
    lapsed: tack ship; set the royals": he is a captain now, and needs none."""
    from freesail.world import prizes, reports
    from tests.test_knowledge import _of_an_older_build

    w, _boat, hull = _brig_alongside()
    h, man = _an_officer_of_ours(w)
    w.submit(f"tell the {h.station.name} to set the royals")
    w.submit("you may tack ship")
    prizes._put_master(w, man, w.own, hull, {})
    assert h.station.name == "captain" and h.world is hull
    _of_an_older_build(w, h.agent, ["tack ship"], ["set the royals"])
    path = tmp_path / "older.json"
    replay.save_to_file(w, path)
    copy, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    assert not [x for x in report.words if "lapsed" in x], report.words
    again = copy.hulls[hull.id].agents["captain"]
    assert again.agent.leaves == [] and not [n for n in again.agent.notices if "lapsed" in n]
    assert reports.heard_at_load(copy) == []
