"""One of OURS aboard another ship when she ends (package 151; carried fault 561, the other half
of 508; the second reader of 5793781f).

Our gunner aboard a consort that foundered was "aboard another ship" for good: nothing told our
deck, he held his post still, and `send for` said that a boat sent "to another ship" would fetch
him. Until the owner has ruled who takes to the boats when a ship goes down, he is counted among
those in her: lost with her, our deck told who, and no boat promised. Where she only leaves the
sea, he is gone in her, and that is said.

The scene is `tests/test_parted_from_her_own.py`'s: our frigate hove to off the Lizard, the Juno
lying to three cables off, our gunner sent across by the captain's order. Her end is made by the
game's own functions (`Water._founder`, `Vessel.put_out`), in the test's hand.
"""

from __future__ import annotations

from freesail.world import crews as K
from freesail.world.water import WaterState
from tests.test_parted_from_her_own import beside_the_juno


def gunner_aboard_the_juno():
    w = beside_the_juno()
    gun = w.people.find("the gunner")
    assert w.submit(f"send the boat to the Juno with {gun.name}").kind != "order.rejected"
    for _ in range(120):
        if gun.hull not in (None, w.players.id):
            break
        w.run(10)
    vessel, hull = K.station_world(w, "Juno")
    assert gun.hull == hull.id, "he never went"
    return w, vessel, hull, gun


def _said(w, kind) -> list[str]:
    return [e.text for e in w.log if e.kind == kind]


def test_561_ours_aboard_her_when_she_founders_is_lost_with_her_and_the_deck_is_told():
    w, _vessel, hull, gun = gunner_aboard_the_juno()
    with w.as_hull(hull):
        hull.water._founder(WaterState(), w.clock.tick)
    w.run(70)
    assert str(hull.id) not in w.hulls
    assert _said(w, "person.lost") == [
        f"{gun.name}, gunner, was aboard the Juno when she went down, and is lost with her."
    ]
    assert gun.dead and not gun.aboard and gun.hull is None
    where = w.submit(f"where is {gun.name}").text
    assert "lost with the Juno" in where and "aboard" not in where.split(gun.name, 1)[1], where
    sent = w.submit(f"send for {gun.name}")
    assert sent.kind == "order.rejected" and "lost with the Juno" in sent.text, sent.text
    assert "send the boat" not in sent.text and "fetches him" not in sent.text, sent.text


def test_561_with_one_of_ours_aboard_her_voyage_is_not_ended_and_he_is_fetched_as_before():
    """The rule of carried fault 408 stands beside it: a ship with a man of the player's company
    in her is not put out of the world when her voyage ends, so he is aboard her still and the
    boat that fetches him is named."""
    w, vessel, hull, gun = gunner_aboard_the_juno()
    assert not vessel.put_out()
    w.run(130)
    assert str(hull.id) in w.hulls and gun.hull == hull.id and not gun.dead
    assert _said(w, "person.lost") == [] and _said(w, "person.gone") == []
    sent = w.submit(f"send for {gun.name}")
    assert sent.kind == "order.rejected" and "fetches him" in sent.text, sent.text


def test_561_a_consorts_man_in_a_ship_that_leaves_the_sea_is_gone_in_her_and_his_deck_told():
    """Where she only leaves the sea (a consort's man in her, whom no rule keeps her for): he is
    gone in her, alive; his own ship's deck is told, and her captain's `send for` promises no
    boat. The Lynx's surgeon is sent aboard the Juno by the Lynx's boat, and the Juno's voyage
    ends."""
    from tests.test_known_by_their_ship import LYNX

    w = beside_the_juno()
    for words in (LYNX, 'ship "Lynx": order heave to for a watch'):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(60)
    _v, lynx = K.station_world(w, "Lynx")
    juno_vessel, juno = K.station_world(w, "Juno")
    hers = lynx.people.find("the surgeon")
    go = f'ship "Lynx": order send the boat to the Juno with {hers.name}'
    assert w.world_order(go).data.get("result") == "done"
    for _ in range(120):
        if hers.hull == juno.id and not lynx.dealings.boat.away:
            break
        w.run(30)
    assert hers.hull == juno.id and not lynx.dealings.boat.away, "he never went, or her boat"
    assert juno_vessel.put_out()
    w.run(130)
    assert str(juno.id) not in w.hulls
    told = [e.text for e in lynx.log if e.kind == "person.gone"]
    assert told == [
        f"{hers.name}, surgeon, was aboard the Juno when she left these waters, and is gone in "
        "her: no boat will fetch him from here."
    ], told
    assert not hers.dead
    with w.as_hull(lynx):
        where = w.submit(f"where is {hers.name}").text
        sent = w.submit(f"send for {hers.name}")
    assert "gone in the Juno, who is on the sea no more" in where, where
    assert sent.kind == "order.rejected", sent.text
    assert "send the boat" not in sent.text and "fetches him" not in sent.text, sent.text


def test_561_the_players_own_person_in_a_ship_going_down_is_told_at_once_and_how_to_leave():
    """The lead's ruling of 1 January 2027, until who takes to the boats is built: our captain,
    the player's own person, a visitor aboard the Nancy when the water beats her pumps. His own
    ship's log tells him at once that she is going down under him and that `come aboard` takes
    him off; said once. He says it, and is home alive when she is gone. He was told nothing."""
    from freesail.world import knowledge
    from tests import test_boat_command as T

    w = T._made()
    assert w.submit("send the boat to the Nancy with the captain").kind != "order.rejected"
    nancy = w.vessels.find("Nancy").crew
    me = knowledge.players_person(w)
    for _ in range(80):
        if str(me.hull) == str(nancy.id):
            break
        w.run(60)
    assert str(me.hull) == str(nancy.id), "he never came aboard the Nancy"
    with w.as_hull(nancy):
        nancy.water._founder(WaterState(), w.clock.tick)
    w.run(2)
    told = [e for e in w.players.log if e.kind == "person.in_a_sinking_ship"]
    assert len(told) == 1 and told[0].severity.value == "urgent", [e.text for e in told]
    assert "is going down under you" in told[0].text and "'come aboard' takes you off her" in (
        told[0].text
    ), told[0].text
    assert w.submit("come aboard").kind != "order.rejected"
    for _ in range(80):
        if str(me.hull) == str(w.players.id):
            break
        w.run(30)
    assert str(me.hull) == str(w.players.id) and not me.dead and me.aboard
    # (Whether she then leaves the sea is not asked here: kept for him while he was aboard her,
    # by carried fault 408's rule, she is not let go when he has left; found by this test and
    # sent to the lead to be numbered.)
    assert len([e for e in w.players.log if e.kind == "person.in_a_sinking_ship"]) == 1
    assert _said(w, "person.lost") == []


def test_561_two_of_hers_pulling_to_us_in_her_boat_when_she_founders_come_aboard_us():
    """Player A's edge 2 on the stack. The Lynx's boatswain and gunner are in her boat, a
    minute and a half on their way to us, when she founders. They stayed "in the boat" for
    ever: `where is` found nobody and the director could neither move them nor bring them
    aboard. Her boat comes alongside us, they are aboard us and our deck is told what became
    of their ship; they are found, sent for and moved as any visitor is."""
    from tests.test_known_by_their_ship import two_frigates

    w, _vessel, lynx = two_frigates()
    bos, gun = lynx.people.find("the boatswain"), lynx.people.find("the gunner")
    with w.as_hull(lynx):
        sent = lynx.submit("send the boat to the Amazon with the boatswain and the gunner")
    assert sent.kind != "order.rejected", sent.text
    w.run(100)
    assert (bos.where, bos.hull, gun.where, gun.hull) == ("boat", None, "boat", None)
    with w.as_hull(lynx):
        lynx.water._founder(WaterState(), w.clock.tick)
    w.run(70)
    assert str(lynx.id) not in w.hulls
    assert _said(w, "person.off_her_boat") == [
        f"The Lynx's boat is alongside: {bos.name}, boatswain, and {gun.name}, gunner, come "
        "aboard. The Lynx has gone down behind them."
    ]
    for p in (bos, gun):
        assert p.hull == w.players.id and p.aboard and not p.dead and p.where == "quarterdeck"
    where = w.submit(f"where is {bos.name}").text
    assert f"{bos.name}, boatswain of the Lynx" in where and "quarterdeck" in where, where
    moved = w.world_order(f'person: "{gun.name}" goes to the gunroom')
    assert moved.data.get("result") == "done", moved.text
    sent = w.submit(f"send for {bos.name}")
    assert sent.kind == "person.sent_for" and "on the quarterdeck already" in sent.text, sent.text
    w.run(120)
    assert gun.where == "gunroom", gun.where
