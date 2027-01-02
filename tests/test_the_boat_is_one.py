"""Which boat "the boat" is (package 151; carried fault 631; the lead's rulings of 1 January
2027).

Two rules had been found under one name: the errands took her largest boat by her tons, and `go
to the boat` the largest her people can spare, so that a merchant brig of sixteen sent her
long-boat with a letter and manned her jolly boat. Made one, every work of "the boat" in that
brig was the jolly boat's, and a save with her long-boat towing astern could not get her in
again (player B's must on 4e66a5657). As ruled: THE HEAVY WORK IS HER LARGEST BOAT'S (the tow,
the kedge, a boat veered astern, cargo and water, hands moved by the load); THE ERRANDS (a
letter, an officer, the prices) are the boat `go to the boat` mans; and while a boat is out,
she is the one her record means.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from freesail.ship.loader import load_ship
from freesail.world import boats as B
from tests.test_boat_files import CARRIERS
from tests.test_brains import world_at

# the two ships of today's files where her largest boat is more than her people can spare:
# (her heavy work's boat, her errands' boat)
PARTED = {"merchant-brig": ("long_boat", "jolly_boat"), "polacre": ("long_boat", "jolly_boat")}


def test_the_heavy_works_boat_is_her_largest_and_the_errands_boat_the_one_manned():
    parted = {}
    for stem in CARRIERS:
        ship = load_ship(f"data/ships/{stem}.yaml")
        manned = B.boat_named(SimpleNamespace(ship=ship), "the boat")
        largest = max(ship.spec.boats, key=lambda b: (b.tons, b.length_ft))
        assert B.errands_boat(ship) is largest, stem
        assert B.light_boat(ship) is manned, stem
        if largest is not manned:
            parted[stem] = (largest.id, manned.id)
    assert parted == PARTED


@pytest.mark.parametrize("stem", sorted(PARTED))
def test_the_kedge_goes_in_her_long_boat_and_she_is_the_boat_that_is_out(stem):
    """By orders: the kedge is laid out by the long-boat, named in her log; and while she is
    away with it the record means her: `go to the boat` is refused for the long-boat away."""
    w = world_at(50.14, -5.03, f"data/ships/{stem}.yaml")
    w.run(5)
    w.ship.dyn.speed = w.ship.dyn.u = 0.0
    begun = w.submit("lay out the kedge")
    assert begun.kind != "order.rejected", begun.text
    w.run(30)
    state = w.dealings.boat
    assert state.away and state.boat_id == "long_boat", (state.away, state.boat_id)
    assert state.boat_name == "the long-boat" and w.dealings.boat_spec().id == "long_boat"
    assert any("the long-boat" in e.text for e in w.log if e.kind.startswith("evolution"))
    refused = w.submit("go to the boat")
    assert refused.kind == "order.rejected" and "long-boat" in refused.text, refused.text


def test_a_person_sent_ashore_goes_in_the_boat_her_people_can_spare():
    """By orders, the merchant brig at anchor off Falmouth: an officer landed goes in the jolly
    boat, and the long-boat is not taken from her booms for it. (The polacre is the same by the
    rule; Falmouth is hostile to her, and she is not sent in.)"""
    from tests.test_ports import FALMOUTH_OUTER, at_anchor_in

    w = at_anchor_in(FALMOUTH_OUTER, ship="data/ships/merchant-brig.yaml")
    who = next(p for p in w.people.all if p.aboard and p is not w.people.captain)
    sent = w.submit(f"send the boat ashore with {who.name}")
    assert sent.kind != "order.rejected", sent.text
    w.run(30)
    state = w.dealings.boat
    assert state.away and state.boat_id == "jolly_boat", (state.away, state.boat_id)
    assert "jolly boat" in state.boat_name and w.dealings.boat_spec().id == "jolly_boat"


@pytest.mark.parametrize("stem", sorted(PARTED))
@pytest.mark.parametrize(
    "order", ["hoist in the boat", "hoist in the long-boat", "cut the long-boat adrift"]
)
def test_her_long_boat_towing_astern_in_a_save_is_got_in_again(stem, order, tmp_path):
    """Player B's must on 4e66a5657: a save of a merchant brig with her boat veered astern (her
    long-boat, on the trunk as here), opened by its checkpoint: `hoist in the boat` answered
    "The jolly boat is aboard, griped on the booms", and by her name "The long-boat stays
    griped on the booms; the jolly boat stands for all her boats here": she was in the water,
    and no order got her in or cut her adrift. The boat that is out is the one meant."""
    from freesail.core import replay
    from tests.test_ports import CARRICK_ROAD, at_anchor_in

    w = at_anchor_in(CARRICK_ROAD, ship=f"data/ships/{stem}.yaml")
    assert w.submit("veer the boat astern").kind == "order.accepted"
    w.run(900)  # (short-handed, the brig's seven take ten minutes and more)
    (towing,) = w.ship.extra["boat_in_tow"]
    assert B.errands_boat(w.ship).id == "long_boat" and B.errands_boat(w.ship).towed
    assert "long-boat" in w.readings.words("boat"), w.readings.words("boat")
    copy = replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "towing.ckpt"))[1]
    for game in (w, copy):
        done = game.submit(order)
        assert done.kind != "order.rejected", (order, done.text)
        game.run(900)
        assert not game.ship.extra.get("boat_in_tow"), order
        said = game.readings.words("boat")
        if "adrift" in order:
            assert "long-boat lost" in said or "lost" in said, said
        else:
            assert not B.errands_boat(game.ship).towed and "jolly" not in said, said


@pytest.mark.parametrize("stem", sorted(PARTED))
def test_her_long_boat_cut_adrift_before_a_save_is_the_boat_lost_after_it(stem, tmp_path):
    """The second half of player B's must: "where the boat was CUT ADRIFT before the save, it
    is the jolly boat that is now said to be lost, and the long-boat that was cut adrift is in
    tow again." Read back, the boat lost is her long-boat and nothing tows astern. Moved (carried
    fault 682): old, the jolly boat not named at all; new, "...; the jolly boat at the booms", who
    does the long-boat's work and is not the one lost."""
    from freesail.core import replay
    from tests.test_ports import CARRICK_ROAD, at_anchor_in

    w = at_anchor_in(CARRICK_ROAD, ship=f"data/ships/{stem}.yaml")
    assert w.submit("veer the boat astern").kind == "order.accepted"
    w.run(900)
    assert w.ship.extra["boat_in_tow"]
    assert w.submit("cut the boat adrift").kind != "order.rejected"
    w.run(60)
    copy = replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "adrift.ckpt"))[1]
    for game in (w, copy):
        game.run(120)
        said = game.readings.words("boat")
        assert "long-boat lost" in said and said.endswith("; the jolly boat at the booms"), said
        assert not game.ship.extra.get("boat_in_tow")
        assert list(B.lost_boats(game.ship)) == ["long_boat"]


def test_a_boat_named_in_the_order_is_the_one_sent():
    """Player A, behind the line on 4e66a5657: `send the long-boat ashore` sent the jolly boat.
    A boat named is the one named; "the boat" is the one her people can spare; and a boat she
    does not carry is refused in words."""
    from tests.test_ports import FALMOUTH_OUTER, at_anchor_in

    w = at_anchor_in(FALMOUTH_OUTER, ship="data/ships/merchant-brig.yaml")
    who = next(p for p in w.people.all if p.aboard and p is not w.people.captain)
    none = w.submit(f"send the pinnace ashore with {who.name}")
    assert none.kind == "order.rejected" and "She carries no pinnace" in none.text, none.text
    sent = w.submit(f"send the long-boat ashore with {who.name}")
    assert sent.kind != "order.rejected", sent.text
    w.run(30)
    state = w.dealings.boat
    assert state.away and state.boat_id == "long_boat" and "long-boat" in state.boat_name


def _the_brig_beside_the_juno():
    """The merchant brig at anchor off Falmouth, a frigate two cables off at her anchor
    (`tests/test_hands_lent_and_taken_off.beside`, in another ship)."""
    from freesail.world import crews as K
    from tests.test_ports import FALMOUTH_OUTER, at_anchor_in

    w = at_anchor_in(FALMOUTH_OUTER, ship="data/ships/merchant-brig.yaml")
    here = w.position

    def dm(x, pos, neg):
        return f"{int(abs(x))} {(abs(x) - int(abs(x))) * 60:.2f} {pos if x >= 0 else neg}"

    place = f"{dm(here.lat_deg + 0.002, 'N', 'S')} {dm(here.lon_deg, 'E', 'W')}"
    for words in (
        f'ship: a frigate "Juno" of Britain at {place}, bound for Falmouth, '
        "intent: bound for Falmouth",
        'ship "Juno": order come to an anchor',
    ):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(600)
    K.station_world(w, "Juno")
    return w


@pytest.mark.parametrize(
    "order", ["cut the long-boat adrift", "cut the boat adrift", "aboard: the boat swamped"]
)
def test_the_errands_boat_home_the_boat_astern_is_the_one_meant_again(order):
    """Player B's must on 3451ec99d, a new game in the merchant brig: `veer the boat astern`
    (the long-boat), `send the boat to the Juno with the mate` (the jolly boat), and she is
    home; the long-boat still tows. Then `cut the long-boat adrift` was refused ("stays griped
    on the booms"), `cut the boat adrift` lost the JOLLY boat on the booms, the long-boat towed
    on, and `hoist in the boat` said "The long-boat is lost". Her record kept the jolly boat's
    id after she was home. Each of the three loses the long-boat, and nothing tows. Moved (carried
    fault 682): old, the jolly boat not named in the words at all; new, she is at the booms."""
    from tests.test_hands_lent_and_taken_off import boat_home

    w = _the_brig_beside_the_juno()
    assert w.submit("veer the boat astern").kind == "order.accepted"
    w.run(900)
    assert w.ship.extra["boat_in_tow"] and B.errands_boat(w.ship).towed
    mate = next(p for p in w.people.all if p.aboard and p is not w.people.captain)
    sent = w.submit(f"send the boat to the Juno with {mate.name}")
    assert sent.kind != "order.rejected", sent.text
    w.run(5)
    assert w.dealings.boat.boat_id == "jolly_boat"
    boat_home(w)
    assert w.ship.extra["boat_in_tow"] and B.state_boat(w.own).id == "long_boat"
    assert "long-boat" in w.readings.words("boat"), w.readings.words("boat")
    if order.startswith("aboard:"):
        assert w.world_order(order).data.get("result") == "done"
    else:
        done = w.submit(order)
        assert done.kind != "order.rejected", done.text
    w.run(120)
    said = w.readings.words("boat")
    assert "long-boat lost" in said and said.endswith("; the jolly boat at the booms"), said
    assert not w.ship.extra.get("boat_in_tow") and list(B.lost_boats(w.ship)) == ["long_boat"]


def test_hoist_in_the_boat_after_an_errand_gets_the_long_boat_in():
    """The same scene's other order: after the jolly boat's errand, `hoist in the boat` is the
    long-boat astern, and she is aboard."""
    from tests.test_hands_lent_and_taken_off import boat_home

    w = _the_brig_beside_the_juno()
    assert w.submit("veer the boat astern").kind == "order.accepted"
    w.run(900)
    mate = next(p for p in w.people.all if p.aboard and p is not w.people.captain)
    assert w.submit(f"send the boat to the Juno with {mate.name}").kind != "order.rejected"
    w.run(5)
    boat_home(w)
    assert w.submit("hoist in the boat").kind != "order.rejected"
    w.run(900)
    assert not w.ship.extra.get("boat_in_tow") and not B.errands_boat(w.ship).towed
    assert "lost" not in w.readings.words("boat")


@pytest.mark.parametrize("stem", sorted(PARTED))
def test_the_tow_is_her_largest_boats(stem):
    """Player B, by the letter of the list: in a calm `tow her with the boat` manned the jolly
    boat, with four oars (the trunk's too). The tow is heavy work: her long-boat is manned."""
    from tests.test_reckoning import at_rest

    w = at_rest(49.6, -5.2, ship=f"data/ships/{stem}.yaml")
    towed = w.submit("tow her with the boat")
    assert towed.kind == "boat.towing", towed.text
    assert towed.text.startswith("The long-boat") and "manned for the tow" in towed.text
    assert w.dealings.boat.boat_id == "long_boat"
