"""A captain whose ship has left the sea commands none (package 151; carried fault 668, player
B's play).

His second ship lost, he boarded his first, which he had left to Mr Pearce. Her deck answered
"You are a visitor aboard the Amazon" and `take command of her` answered "You command the
Amazon already": both said of one man, and an order giving her to him changed nothing. The
ship he commanded being gone, `World.players` falls back on the game's first hull; the taking
up read that for his command.

Her end here is by the test's hand (`Water._founder`), so no replay is made of this scene.
"""

from __future__ import annotations

from freesail.world.knowledge import players_person, players_visitor
from freesail.world.water import WaterState
from tests.test_ship_changed import _wo, fly_given_at_falmouth


def _his_second_ship_lost_and_he_aboard_his_first():
    """The Fly given him at Falmouth and taken up, the Amazon left to her first lieutenant; he
    in the Fly's boat when she goes down; pulled back to the Amazon and aboard her."""
    w, fly = fly_given_at_falmouth()
    him, first = players_person(w), w.first_hull
    assert w.submit("go to the boat").kind == "person.aboard"
    assert w.submit("come alongside the Fly").kind == "boat.alongside"
    for _ in range(120):
        w.run(30)
        if str(him.hull) == str(fly.id):
            break
    assert w.submit("take command of her").kind == "ship.taken_up"
    w.run(60)
    hers = w.hulls[str(fly.id)]
    assert w.submit("go to the boat").kind == "person.aboard"
    for words in ("out oars", "give way"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(60)
    with w.as_hull(hers):
        hers.water._founder(WaterState(), w.clock.tick)  # (her end by the test's hand)
    for _ in range(40):
        if str(fly.id) not in w.hulls:
            break
        w.run(10)
    assert str(fly.id) not in w.hulls
    assert w.submit("come alongside the Amazon").kind == "boat.alongside"
    for _ in range(200):
        w.run(30)
        if str(him.hull) == str(first.id):
            break
    assert str(him.hull) == str(first.id) and players_visitor(w) is him
    return w, him, first


def test_668_aboard_his_first_ship_he_is_a_visitor_and_is_not_told_he_commands_her():
    w, him, first = _his_second_ship_lost_and_he_aboard_his_first()
    deck = w.submit("make sail")
    assert deck.kind == "order.rejected" and "You are a visitor aboard the Amazon" in deck.text
    taken = w.submit("take command of her")
    assert taken.kind == "order.rejected"
    assert "already" not in taken.text, taken.text
    assert "not yours to take up again by your own word" in taken.text
    assert first.people.command_passed_to != him.id


def test_668_given_her_by_an_order_he_takes_her_up_and_her_deck_is_his():
    w, him, first = _his_second_ship_lost_and_he_aboard_his_first()
    _wo(w, 'command: a new command for Captain Bowen: the frigate "Amazon" at Falmouth')
    taken = w.submit("take command of her")
    assert taken.kind == "ship.taken_up", taken.text
    assert taken.text == "Captain Bowen takes command of the Amazon."
    assert w.players is first and first.people.command_passed_to == him.id
    assert players_person(w) is him and players_visitor(w) is None
    assert w.submit("make sail").kind == "order.accepted"
    assert "Captain Bowen" in w.submit("who commands").text
    again = w.submit("take command of her")
    assert again.kind == "order.rejected" and "You command the Amazon already" in again.text
