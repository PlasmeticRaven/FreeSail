"""A ship makes no first hail to one of her own company, and does not ask back what ship hails her
(the lead's ruling, nudge 565; found by its question on a consort and her flagship's name).

"What ship is that?" is a stranger's question. A ship under one another's orders, under one
commander's, or of one squadron or convoy (`signalling.one_company`) is known for what she is. In
every scene a King's ship of no company of ours stands beside the consort and does as she always
did. The expected words are written here, and not taken from the table that chose them.
"""

from __future__ import annotations

import pytest

from freesail.world import crews as K
from freesail.world import signalling as SG
from freesail.world import signals as S
from tests.test_crews import hove_to_world

ACTIVE = "His Majesty's sloop Active."
RACOON = "His Majesty's sloop Racoon."
BACK = " And what ship is that?"
WHERE = {"Active": "49 30.2 N 5 30 W", "Racoon": "49 29.8 N 5 30 W"}


def order(w, words: str) -> None:
    e = w.world_order(words)
    assert e.data.get("result") == "done", e.text


def put(w, name: str, at: str = "", intent: str = "cruise off the Lizard within 5 miles"):
    order(
        w,
        f'ship: a brig-sloop "{name}" of Britain at {at or WHERE[name]}, cruising off the '
        f"Lizard, intent: {intent}",
    )
    return w.vessels.find(name)


def under_our_orders(w) -> None:
    order(w, 'ship "Active": under the orders of the ship')


def we_under_hers(w) -> None:
    order(w, 'ship "Active": under the orders of nobody')
    w.under_orders_of = w.vessels.find("Active").id


def both_under_a_third(w) -> None:
    put(w, "Medusa", "49 20 N 5 30 W")
    order(w, 'ship "Active": under the orders of the Medusa')
    w.under_orders_of = w.vessels.find("Medusa").id


def of_our_squadron(w) -> None:
    order(
        w,
        'squadron: "the division" of Britain under the ship with the Active, patrolling off the '
        "Lizard within 5 miles",
    )


def her_commodore_under_ours(w) -> None:
    """The lead's second case (nudge 571): we, and a ship whose commodore is under our orders."""
    put(w, "Medusa", "49 20 N 5 30 W")
    order(w, 'ship "Active": under the orders of the Medusa')
    order(w, 'ship "Medusa": under the orders of the ship')


COMPANY = (
    under_our_orders,
    we_under_hers,
    both_under_a_third,
    of_our_squadron,
    her_commodore_under_ours,
)


def within_hail(w, v) -> str:
    said = [e.text for e in w.log if e.kind == "sail.within_hail" and e.data["id"] == v.id]
    assert len(said) == 1, said
    return said[0]


@pytest.mark.parametrize("company", COMPANY, ids=lambda f: f.__name__)
def test_a_consort_makes_no_first_hail_and_a_stranger_does(company):
    w = hove_to_world()
    ours, stranger = put(w, "Active"), put(w, "Racoon")
    company(w)
    w.run(61)
    assert "She hails" not in within_hail(w, ours)
    assert within_hail(w, stranger).endswith("She hails: 'What ship is that?'.")
    assert w.ship.extra["hail_pending"]["from"] == stranger.id  # the one hail there was


def test_a_consort_comes_within_hail_and_nothing_waits_for_an_answer():
    w = hove_to_world()
    ours = put(w, "Active")
    under_our_orders(w)
    w.run(61)
    assert within_hail(w, ours) and "hail_pending" not in w.ship.extra


@pytest.mark.parametrize("crewed", (False, True), ids=("a far ship", "a crewed ship"))
def test_a_consort_we_hail_gives_her_name_and_asks_nothing_back(crewed):
    """The hail is ours to give, and she answers it; a stranger asks what ship we are."""
    w = hove_to_world()
    put(w, "Active"), put(w, "Racoon")
    under_our_orders(w)
    if crewed:
        assert K.station_world(w, "Active") and K.station_world(w, "Racoon")
    for name, answer in (("Active", ACTIVE), ("Racoon", RACOON + BACK)):
        e = w.submit(f"hail the {name}: what ship is that?")
        assert e.kind == "hail.answered" and e.text.endswith(f"answers: '{answer}'"), e.text
    e = w.submit("hail the Active: what ship is that, and what news?")
    assert ACTIVE in e.text and BACK.strip() not in e.text


def test_a_consorts_captain_who_hails_of_himself_is_heard():
    """The words a captain gives are his own: her captain's own order is no first hail."""
    w = hove_to_world()
    put(w, "Active")
    under_our_orders(w)
    crew = K.station_world(w, "Active")[1]
    w.run(61)
    e = crew.submit("hail the frigate: what ship is that?", actor="the captain")
    assert e.kind != "order.rejected", e.text
    made = [e.data["words"] for e in crew.log if e.kind == "hail.made" and e.actor == "sim"]
    assert made == ["what ship is that?"]


@pytest.mark.parametrize("through", (False, True), ids=("directly", "through another ship"))
def test_two_of_the_games_captains_of_one_company_speak_and_no_hail_is_heard(through):
    """Two cruisers four miles and a half from us, both in our lookout's sight and neither
    crewed, the one under the other's orders, or under those of a ship who is. She closes her
    consort and speaks her; neither makes the other the private signal; no hail comes across the
    water; and she knows her nation as before. (Two that are strangers are heard:
    `tests/test_brains.py`.)"""
    w = hove_to_world()
    a = put(w, "Active", "49 34.6 N 5 30 W")
    b = put(w, "Racoon", "49 34.6 N 5 27.4 W")
    if through:
        put(w, "Medusa", "49 20 N 5 30 W")
        order(w, 'ship "Active": under the orders of the Medusa')
        order(w, 'ship "Medusa": under the orders of the Racoon')
    else:
        order(w, 'ship "Active": under the orders of the Racoon')
    for _ in range(40):
        w.run(60)
        if b.id in a.brain.spoken_ids:
            break
    assert b.id in a.brain.spoken_ids and a.brain.recognised[b.id]["nation"] == "britain"
    seen = w.lookout._sails_seen
    assert f"sail:{a.id}" in seen and f"sail:{b.id}" in seen
    w.run(60)
    assert not [e.text for e in w.log if e.kind == "sail.spoke"]
    assert not S.vessel_locker(a).challenges and not S.vessel_locker(b).challenges


# -- whose company a ship is of: the orders followed up (the lead's ruling, nudge 571) ----------


def company(w, a, b) -> bool:
    """`one_company` asked from each of the two about the other: it is one answer."""
    said = {SG.one_company(w, w, x.id, y.id, y) for x, y in ((a, b), (b, a))}
    assert len(said) == 1
    return said.pop()


def convoy(w) -> tuple:
    """A merchant brig under the Active, the Active under the Medusa; a stranger beside them."""
    order(w, 'ship: a merchant brig "Nancy" of Britain at 49 20 N 5 34 W, bound for Falmouth')
    active, medusa = put(w, "Active", "49 20 N 5 32 W"), put(w, "Medusa", "49 20 N 5 30 W")
    order(w, 'ship "Nancy": under the orders of the Active')
    order(w, 'ship "Active": under the orders of the Medusa')
    return w.vessels.find("Nancy"), active, medusa, put(w, "Racoon", "49 20 N 5 28 W")


def test_a_commodore_and_her_escorts_merchant_are_of_one_company():
    """The lead's first case. And so are we with them all, when the Medusa is put under us; and a
    King's ship of the same nation, in the same water, under nobody, is of nobody's."""
    w = hove_to_world()
    nancy, active, medusa, stranger = convoy(w)
    us = w.vessels.player_shadow(w)
    assert company(w, nancy, medusa) and company(w, nancy, active) and company(w, active, medusa)
    assert not any(company(w, us, v) for v in (nancy, active, medusa))
    order(w, 'ship "Medusa": under the orders of the ship')
    assert all(company(w, us, v) for v in (nancy, active, medusa))
    assert not any(company(w, stranger, v) for v in (us, nancy, active, medusa))


@pytest.mark.parametrize("ring", ("two", "three", "herself"))
def test_a_ring_of_orders_ends_and_takes_in_no_stranger(ring):
    """The Active under the Medusa under the Active; the Medusa under the merchant whose orders
    come from her; and the Active under herself, which no order can make (it is refused) and a
    scenario's file might. Each ends, and the minutes run on."""
    w = hove_to_world()
    nancy, active, medusa, stranger = convoy(w)
    if ring == "herself":
        active.under_orders_of = active.id
    else:
        order(w, f'ship "Medusa": under the orders of the {"Active" if ring == "two" else "Nancy"}')
    assert company(w, nancy, active)
    assert company(w, nancy, medusa) is (ring != "herself")
    assert not any(company(w, stranger, v) for v in (nancy, active, medusa))
    w.run(61)
    assert company(w, nancy, active) and not company(w, stranger, active)


def test_a_captured_escorts_merchant_is_not_of_her_captors_company():
    """The Active taken by a Frenchman and under his orders: her merchant is under nobody."""
    w = hove_to_world()
    nancy, active, _, _ = convoy(w)
    order(w, 'ship: a frigate "Hortense" of France at 49 21 N 5 34 W, bound for Brest')
    captor = w.vessels.find("Hortense")
    order(w, 'ship "Active": a prize of the Hortense')
    assert company(w, active, captor)
    assert not company(w, nancy, captor) and not company(w, nancy, active)
