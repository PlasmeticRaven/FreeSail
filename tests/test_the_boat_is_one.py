"""`go to the boat` and the errands mean one boat (package 151; the lead's ruling of 1 January
2027 on the two rules found: the errands took her largest boat by her tons, `go to the boat` the
largest her people can spare, so that a merchant brig of sixteen sent her long-boat on an errand
and manned her jolly boat under the one name).

One rule now, the ships session's (`world.boats._spared`), read by `world.boats.errands_boat`.
Where the boat so chosen cannot carry the kedge and another of hers would, the kedge is refused
and the other boat named: never laid out by a boat it would sink, nor in silence by another.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from freesail.ship.loader import load_ship
from freesail.ship.parts import ground_tackle
from freesail.world import boats as B
from tests.test_boat_files import CARRIERS
from tests.test_brains import world_at

# the two ships of today's files where her largest boat is more than her people can spare
PARTED = {"merchant-brig": ("long_boat", "jolly_boat"), "polacre": ("long_boat", "jolly_boat")}


def test_the_errands_boat_is_the_boat_go_to_the_boat_mans_in_every_ship():
    parted = {}
    for stem in CARRIERS:
        ship = load_ship(f"data/ships/{stem}.yaml")
        manned = B.boat_named(SimpleNamespace(ship=ship), "the boat")
        assert B.errands_boat(ship) is manned, stem
        largest = max(ship.spec.boats, key=lambda b: (b.tons, b.length_ft))
        if largest is not manned:
            parted[stem] = (largest.id, manned.id)
    assert parted == PARTED


@pytest.mark.parametrize("stem", sorted(PARTED))
def test_in_a_ship_where_the_rules_parted_both_orders_name_the_same_boat(stem):
    """By orders: the kedge is laid out by the jolly boat, and while she is away with it `go to
    the boat` is refused for the same boat, away."""
    w = world_at(50.14, -5.03, f"data/ships/{stem}.yaml")
    w.run(5)
    w.ship.dyn.speed = w.ship.dyn.u = 0.0
    begun = w.submit("lay out the kedge")
    assert begun.kind != "order.rejected", begun.text
    w.run(30)
    state = w.dealings.boat
    assert state.away and state.boat_id == "jolly_boat", (state.away, state.boat_id)
    assert state.boat_name == "the jolly boat"
    refused = w.submit("go to the boat")
    assert refused.kind == "order.rejected" and "jolly boat" in refused.text, refused.text
    assert "long-boat" not in refused.text, refused.text


def test_a_kedge_more_than_the_boat_carries_is_refused_and_the_boat_that_would_is_named():
    """The merchant brig's kedge is 100 kg and her jolly boat carries a tenth of a ton: it goes.
    Made half as heavy again by the test's hand, it is refused in words that name the long-boat,
    and no boat leaves her."""
    w = world_at(50.14, -5.03, "data/ships/merchant-brig.yaml")
    w.run(5)
    w.ship.dyn.speed = w.ship.dyn.u = 0.0
    kedge = next(a for a in ground_tackle(w.ship).anchors if a.kind == "kedge")
    kedge.weight_kg = 150.0
    refused = w.submit("lay out the kedge")
    assert refused.kind == "order.rejected", refused.text
    assert "the kedge, 3 cwt, is more than the jolly boat carries" in refused.text, refused.text
    assert "the long-boat would carry it" in refused.text, refused.text
    w.run(30)
    assert not w.dealings.boat.away
