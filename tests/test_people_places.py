"""Everything that speaks of a person says which ship he is in (package 151, step 1; the
standard's first point; the squadron's game, the owner's note 7 of 24 December 2026).

Mr Murray of the Nimble, sent aboard the San Josef, could not be found, spoken of or sent for by
his host ("Nobody aboard answers to 'mr murray'"), while his own ship listed him "on the
quarterdeck" and answered `send for Mr Murray` with "Mr Murray is on the quarterdeck already".
The same here with the Nancy's mate aboard the frigate, sent by his own ship's boat at her
captain's order; every answer is read from the door.
"""

from __future__ import annotations

from tests import test_boat_command as T


def _visiting():
    w = T._made()
    hull = w.vessels.find("Nancy").crew
    mate = next(p for p in hull.people.all if p.role == "mate")
    order = f'ship "Nancy": order send the boat to the frigate with {mate.name}'
    assert w.world_order(order).data.get("result") == "done"
    T.until(w, lambda: mate.hull == w.players.id, "he never came aboard the frigate")
    return w, hull, mate


def test_a_host_finds_lists_and_sends_for_a_visitor_who_holds_no_station():
    w, _hull, mate = _visiting()
    found = w.submit(f"where is {mate.name}").text
    assert f"{mate.name}, mate of the merchant brig, a visitor aboard, on the quarterdeck" in found
    listed = w.submit("the people").text
    assert (
        f"{mate.name}, mate of the merchant brig, a visitor aboard: on the quarterdeck." in listed
    )
    sent = w.submit(f"send for {mate.name}")
    assert sent.kind != "order.rejected" or "already" in sent.text, sent.text
    assert "Nobody aboard answers" not in sent.text


def test_his_own_ship_says_that_he_is_aboard_the_other_and_how_he_is_fetched():
    w, hull, mate = _visiting()
    with w.as_hull(hull):
        where = w.submit(f"where is {mate.name}").text
        listed = w.submit("the people").text
        sent = w.submit(f"send for {mate.name}")
    assert f"{mate.name}, aboard the frigate, on the quarterdeck" in where
    assert f"{mate.name}, mate: aboard the frigate, on the quarterdeck." in listed
    assert sent.kind == "order.rejected"
    assert "he cannot be sent for from here" in sent.text
    assert f"'send the boat to the frigate for {mate.name}' fetches him" in sent.text
    assert "on the quarterdeck already" not in sent.text


def test_a_man_in_his_ships_manned_boat_is_listed_away_in_her():
    """The frigate's captain gone down into her launch: her own list says where he is."""
    from tests.test_crews import hove_to_world

    w = hove_to_world()
    w.run(60)
    frigate = w.players
    me = frigate.people.captain
    w.submit("go to the boat")
    with w.as_hull(frigate):
        listed = "\n".join(frigate.people.describe())
    assert f"{me.name}: away in the Amazon's launch" in listed
