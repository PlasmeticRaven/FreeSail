"""A ship is not given up while the player's person is in a boat of hers (package 151; carried
fault 692, player B on d79acd3c0).

He says `go ashore`; her launch is pulling for the shore with him in her; the player looks at
another ship (`follow`); his ship founders. On that errand he is in no hull, so she was given
up at the next minute with her boat and him in it: three hours on he was "in the boat, pulling
for the shore", and `come aboard`, `go ashore`, `go to the tavern` and `follow` of his own ship
were all refused. His second ship, the same. Now her boat lands him, pulls back, finds no ship
and is left at the quay (the ships session's rule), and then she goes; looking away or not.

Her end is by the test's hand (`Water._founder`), so no replay is made of these scenes.
"""

from __future__ import annotations

import pytest

from freesail.world.hulls import gone
from freesail.world.knowledge import players_person
from freesail.world.water import WaterState
from tests.test_boat_hull import CARRICK_ROAD, at_anchor_in
from tests.test_ship_changed import _wo, fly_given_at_falmouth

RAVEN = (
    'ship: a merchant brig "Raven" of Britain at 50 09.9 N 5 02.3 W, bound for Falmouth, '
    "intent: bound for Falmouth"
)


def _founders(w, hull) -> None:
    with w.as_hull(hull):
        hull.water._founder(WaterState(), w.clock.tick)  # (her end by the test's hand)


def _in_her_boat_for_the_shore(w, ship, him) -> None:
    assert w.submit("go ashore").kind != "order.rejected"
    w.run(120)
    assert him.where == "boat" and not him.aboard and not him.hull
    assert ship.dealings.boat.away and not ship.dealings.boat.hull


def _landed_and_his_own_man(w, him) -> None:
    assert players_person(w) is him and him in list(w.registry.persons())
    assert him.where == "shore" and him.ashore_at == "quay"
    assert w.submit("where am I").text == "Where am i: ashore at Falmouth, on the quay."
    assert w.submit("go to the tavern").kind == "person.moved"


@pytest.mark.parametrize("looking", ["at his own ship", "at another"])
def test_692_his_first_ship_founders_with_him_in_her_boat_and_he_is_landed(looking):
    w = at_anchor_in(CARRICK_ROAD)
    _wo(w, RAVEN)
    w.run(120)
    him, first = players_person(w), w.first_hull
    _in_her_boat_for_the_shore(w, first, him)
    if looking == "at another":
        w.follow("Raven")
    _founders(w, first)
    w.run(180)
    assert not gone(first) and him.where == "boat"  # she is kept while he is in her boat
    for _ in range(12):
        w.run(600)
        if gone(first):
            break
    assert gone(first)
    found = [e.text for e in first.log if e.kind == "boat.no_ship"]
    if looking == "at his own ship":
        # her boat lands him, pulls back and finds no ship, and then she goes (piece (a))
        assert not first.dealings.boat.away and found == [
            "The launch found no Amazon: she has gone down. She pulled back, and lies at the "
            "quay at Falmouth."
        ]
    else:
        # looked away from, she goes the minute after he is landed, and her launch at the quay
        # never pulls back: listed, player B's should, and not mended here
        assert not found
    _landed_and_his_own_man(w, him)
    if looking == "at his own ship":  # (looking at another, his words go to her deck)
        aboard = w.submit("come aboard")
        assert aboard.kind == "order.rejected" and "The Amazon has gone down" in aboard.text


@pytest.mark.parametrize("looking", ["at his own ship", "at another"])
def test_692_his_second_ship_founders_with_him_in_her_boat_and_he_is_landed(looking):
    w, fly = fly_given_at_falmouth()
    assert w.submit("go to the boat").kind == "person.aboard"
    assert w.submit("come alongside the Fly").kind == "boat.alongside"
    him = players_person(w)
    for _ in range(120):
        w.run(30)
        if str(him.hull) == str(fly.id):
            break
    assert w.submit("take command of her").kind == "ship.taken_up"
    w.run(600)
    fid = str(fly.id)
    hers = w.hulls[fid]
    _in_her_boat_for_the_shore(w, hers, him)
    if looking == "at another":
        w.follow("Amazon")
    _founders(w, hers)
    w.run(180)
    assert fid in w.hulls and him.where == "boat"
    for _ in range(12):
        w.run(600)
        if fid not in w.hulls:
            break
    _landed_and_his_own_man(w, him)
    # Looked away from, she goes once her boat has landed him and pulled back. While SHE is the
    # hull followed, a second ship sunk with him ashore from her is kept still: that a ship
    # followed goes is built for the game's first ship only (piece (a)), and is listed.
    assert (fid not in w.hulls) == (looking == "at another")
