"""Each of a ship's boats lost, away or whole by her own name (carried fault 682). Her dealings keep
one record of a boat for all of them, and it was asked whichever boat was named: the launch cut
adrift, `send the cutter ashore` said that the first cutter was lost, `go to the barge` that the
barge was, and no boat of the six was hers till a yard had built a launch."""

from __future__ import annotations

import pytest

from freesail.world import boats as B
from tests.test_ports import CARRICK_ROAD, at_anchor_in

ADRIFT = "cut adrift on the 10th"


def _in_port(**kw):
    """The frigate at anchor in Carrick Road, her launch, barge, pinnace, two cutters and jolly
    boat on her booms."""
    w = at_anchor_in(CARRICK_ROAD, **kw)
    assert [b.id for b in B.boats_she_has(w.ship)][:2] == ["launch", "barge"]
    return w


def _said(w, order: str, run_s: int = 1):
    e = w.submit(order)
    w.run(run_s)
    return e


def test_one_boat_cut_adrift_is_one_boat_and_the_other_five_are_hers():
    w = _in_port()
    e = _said(w, "cut the boat adrift")
    assert e.kind == "boat.lost" and e.text.startswith("The launch cut adrift by order.")
    assert list(B.lost_boats(w.ship)) == ["launch"] and len(B.boats_she_has(w.ship)) == 5
    words = w.readings.words("boats")
    assert words.startswith("the barge (") and words.endswith(
        f"; the launch lost: {ADRIFT}; a new one is the yard's"
    )
    assert w.readings.words("boat") == (
        f"the launch lost: {ADRIFT}; a new one is the yard's; the barge at the booms"
    )
    for order in ("send the launch ashore", "go to the launch"):
        refused = _said(w, order)
        assert refused.kind == "order.rejected" and f"The launch is lost: {ADRIFT}" in refused.text
    sent = _said(w, "send the first cutter ashore")
    assert sent.kind != "order.rejected", sent.text
    assert w.dealings.boat.away and w.dealings.boat.boat_id == "first_cutter"


@pytest.mark.parametrize(("order", "goes"), [("go to the barge", "barge"), ("go to the boat", "")])
def test_he_goes_down_into_another_of_her_boats(order, goes):
    """Named, or the next that her people can spare."""
    w = _in_port()
    _said(w, "cut the boat adrift")
    e = _said(w, order)
    assert e.kind == "person.aboard", e.text
    assert w.hulls[w.own.id].__dict__["boat_id"] == (goes or "barge")


def test_the_order_given_again_does_not_cut_the_next_of_her_boats_adrift():
    """The barge is safe on the booms; veered astern in the launch's stead she is the boat meant."""
    w = _in_port()
    _said(w, "cut the boat adrift")
    again = _said(w, "cut the boat adrift")
    assert again.kind == "order.rejected"
    assert f"The launch is lost already: {ADRIFT}; the barge is on the booms" in again.text
    veered = _said(w, "veer the boat astern", 900)
    assert veered.kind != "order.rejected", veered.text
    assert next(b for b in w.ship.spec.boats if b.id == "barge").towed
    assert B.boats_in_tow_now(w) == {"barge"}
    assert _said(w, "cut the boat adrift").kind == "boat.lost"
    assert list(B.lost_boats(w.ship)) == ["launch", "barge"] and not B.boats_in_tow_now(w)
    assert w.readings.words("boats").count("a new one is the yard's") == 2


def test_with_the_launch_away_the_boat_asked_for_is_not_said_to_be_away():
    w = _in_port()
    assert _said(w, "send the launch ashore", 120).kind != "order.rejected"
    refused = _said(w, "go to the barge")
    assert refused.kind == "order.rejected" and "The launch is away already (" in refused.text
    assert refused.text.endswith(
        ", and one boat of hers is out at a time: the barge stays on the booms."
    )


def test_the_yard_builds_the_largest_first_and_each_once():
    w = _in_port(cargo={"purse_pounds": 200.0})
    _said(w, "cut the boat adrift")
    _said(w, "veer the boat astern", 900)
    _said(w, "cut the boat adrift")
    for boat in ("the launch", "the barge"):
        e = _said(w, "demand a boat of the yard")
        assert f", for {boat} cut adrift; she will be alongside in" in e.text, e.text
    refused = _said(w, "demand a boat of the yard")
    assert "A new boat for the launch and the barge is building already." in refused.text
    w.run(int(B.NEW_BOAT_HOURS * 3600) + 1200)
    assert not B.lost_boats(w.ship) and not w.dealings.boat.lost
    assert w.readings.words("boat") == "the launch at the booms"
    for boat in ("launch", "barge"):
        assert any(f"a new {boat} came off from the yard" in e.text for e in w.log)


def test_of_a_game_saved_before_each_was_kept_the_one_she_lost_is_found():
    """Its record says a boat is lost and, lost at home, does not say which: her heavy work's."""
    w = _in_port()
    _said(w, "cut the boat adrift")
    w.ship.extra.pop("boats_lost")
    w.dealings.boat.boat_id = ""
    w.run(2)
    assert list(B.lost_boats(w.ship)) == ["launch"] and w.dealings.boat.boat_id == "launch"
    assert _said(w, "go to the pinnace").kind == "person.aboard"


def test_a_ship_of_one_boat_has_none_when_she_is_lost():
    w = at_anchor_in(CARRICK_ROAD, ship="data/ships/lugger.yaml", nation="britain")
    _said(w, "cut the boat adrift")
    assert not B.boats_she_has(w.ship)
    assert w.readings.words("boat") == f"the boat lost: {ADRIFT}; a new one is the yard's"
    for order in ("send the boat ashore", "go to the boat", "veer the boat astern"):
        refused = _said(w, order)
        assert refused.kind == "order.rejected" and f"is lost: {ADRIFT}" in refused.text


def test_the_boat_in_tow_is_the_one_hoisted_in_though_the_yard_has_sent_a_larger():
    """The barge veered astern in the launch's stead, and then a new launch on the booms: `hoist in
    the boat` said that the launch was aboard, and the barge could never be had in."""
    w = _in_port()
    _said(w, "cut the boat adrift")
    _said(w, "veer the boat astern", 900)
    barge = next(b for b in w.ship.spec.boats if b.id == "barge")
    assert barge.towed
    w.ship.extra["boats_lost"].pop("launch")  # the yard's, as `Dealings` has her come off
    w.dealings.boat = w.dealings._boat_home()
    assert B.errands_boat(w.ship) is barge
    assert _said(w, "hoist in the boat", 900).kind != "order.rejected"
    assert not barge.towed and B.errands_boat(w.ship).id == "launch"
    assert any(e.text == "The barge hoisted in and griped on the booms." for e in w.log)


@pytest.mark.parametrize("lost", [1, 6])
def test_a_prize_is_taken_in_any_boat_she_has_left(lost):
    """The play reader's must on 6e44f142a: her launch cut adrift and five boats on the booms,
    `take possession` and `take the prisoners aboard` were refused, the boat being lost."""
    from tests.test_prizes import _struck_brig

    w, _, _ = _struck_brig()
    for _ in range(lost):
        B.lose_boat(w, w.own, "cut adrift")
    took = _said(w, "take possession of her")
    if lost == 6:
        assert took.kind == "order.rejected" and "The boat is lost; nothing crosses" in took.text
        return
    assert took.kind == "prize.taken", took.text
    aboard = _said(w, "take the prisoners aboard")
    assert aboard.kind == "prize.prisoners_aboard", aboard.text
