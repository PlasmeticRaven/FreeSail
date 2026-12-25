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


COMPANY = (under_our_orders, we_under_hers, both_under_a_third, of_our_squadron)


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


def test_two_of_the_games_captains_of_one_company_speak_and_no_hail_is_heard():
    """Two cruisers four miles and a half from us, both in our lookout's sight and neither
    crewed, the one under the other's orders. She closes her consort and speaks her; no hail
    comes across the water, and she knows her nation as before. (Two that are strangers are
    heard: `tests/test_brains.py`.)"""
    w = hove_to_world()
    a = put(w, "Active", "49 34.6 N 5 30 W")
    b = put(w, "Racoon", "49 34.6 N 5 27.4 W")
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
