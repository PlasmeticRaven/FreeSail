"""The order to anchor goes before the casts and the bracing (carried fault 313; the owner, 25
December 2026: "the anchor order should take precedence"): whoever gives it, no cast of the lead,
no heave of the log and no brace keeps it waiting, what is put off is said, and nothing is left
half done."""

from __future__ import annotations

from datetime import datetime

import pytest

from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.crew import hands
from freesail.evolutions import registry, runner

MERCHANT_BRIG = "data/ships/merchant-brig.yaml"  # a watch of seven: one brace at a time
BRIG = "data/ships/brig.yaml"  # a watch for every brace at once
OFF_FALMOUTH = {"lat_deg": 50.105, "lon_deg": -5.035}  # some thirty fathoms
ANCHORS = ("come to an anchor", "let go the anchor")
LETS_GO = ("come_to_anchor", "let_go_anchor")
CASTS = {
    "heave the lead": "Belayed heaving the lead",
    "heave the deep sea lead": "Belayed heaving the deep-sea lead",
    "heave the log": "Belayed heaving the log",
}


def under_way(ship: str):
    """In the forenoon off Falmouth with way on her, no sail set and her watch idle."""
    sc = Scenario(
        start_time=datetime(1805, 6, 12, 10, 0),
        wind_from_deg=0.0,
        wind_speed_kn=10.0,
        gustiness=0.0,
        variability=0.0,
        position=OFF_FALMOUTH,
        region="channel-west",
        ship_heading_deg=100.0,
        ship_speed_kn=3.0,
    )
    return make_world(7, ship, sc)


def give(w, *orders):
    """The orders in turn, every one of them taken."""
    for words in orders:
        e = w.submit(words)
        assert e.kind == "order.accepted", (words, e.text)


def at_work(w):
    return {i.evo.id: i for i in w.ship.extra["evolutions"].instances}


def lines(w, *words):
    return [e.text for e in w.log if all(x in e.text for x in words)]


@pytest.mark.parametrize("anchor", ANCHORS)
@pytest.mark.parametrize("cast", CASTS)
def test_truth_7_1110_an_order_to_anchor_waits_for_no_cast_and_no_brace(cast, anchor):
    """Both orders that let an anchor go, given to a merchant brig with a cast ordered before it
    that itself waits for hands behind the braces of eight yards, as it did at St Malo: the
    anchoring is in hand in the next second. The cast is gone for good, and one line says so."""
    w = under_way(MERCHANT_BRIG)
    give(w, "brace sharp up", cast, anchor)
    w.run(1)
    now = at_work(w)
    assert not next(now[x] for x in LETS_GO if x in now).waiting
    assert not any(x.startswith("heave_") for x in now)
    assert lines(w, "wanted for the anchor") == [
        f"{CASTS[cast]}: the hands are wanted for the anchor."
    ]
    assert not lines(w, "will follow", "heave")


def test_the_casts_let_be_are_named_and_a_new_work_of_the_kind_is_not_dropped_unasked():
    """The two leads, the log and the lunar are to-day every work about the ship whole that is
    worked by steps. One that is added is waited for till it is named among them."""
    ships = {
        eid
        for eid, evo in registry.EVOLUTIONS.items()
        if evo.script is None and evo.applies_to.get("class") == "ship"
    }
    assert ships == set(runner.CASTS)


def test_a_cast_in_hand_is_let_be_and_its_hands_are_the_anchors():
    """The leadsman in the chains already when the order comes: he is called in, his cast is
    never read, and no hand is left standing at work that is gone."""
    w = under_way(BRIG)
    give(w, "heave the lead")
    w.run(20)
    assert at_work(w)["heave_lead"].step_name == "chains"
    give(w, "come to an anchor")
    w.run(90)
    assert "heave_lead" not in at_work(w)
    assert not [e for e in w.log if e.kind == "sounding"]
    held = {s.at for s in w.ship.extra["crew"].sailors if s.at is not None}
    assert held <= {i.inst_id for i in at_work(w).values()}


def test_an_order_to_anchor_that_is_refused_puts_off_no_cast():
    """The best bower is down already: the order to let it go is refused, and the lead goes on."""
    w = under_way(BRIG)
    give(w, "let go the anchor")
    w.run(400)
    give(w, "heave the lead")
    refused = w.submit("let go the best bower")
    assert refused.kind == "order.rejected" and "down already" in refused.text
    w.run(3)
    assert "heave_lead" in at_work(w)
    assert not lines(w, "wanted for the anchor")


def test_the_braces_put_off_for_a_let_go_are_taken_up_again_and_finished():
    """`let go the anchor` has its hands from the brace the watch are at. The yard is braced to
    where it was ordered when the anchor is down, and no work is left held."""
    w = under_way(MERCHANT_BRIG)
    give(w, "brace sharp up")
    w.run(5)
    give(w, "let go the anchor")
    w.run(1)
    assert lines(w, "Belayed bracing the fore yard: hands to let go the anchor.")
    for _ in range(90):
        w.run(10)
        if not at_work(w):
            break
    assert not at_work(w)
    assert len(lines(w, "Belayed bracing")) == 1  # held once, and not at every second
    anchored = next(e.tick for e in w.log if e.kind == "ship.anchored")
    braced = [e for e in w.log if e.kind == "yard.braced"]
    assert len(braced) == 8 and all(e.tick > anchored for e in braced)


def test_no_more_work_is_put_off_than_the_anchor_wants():
    """A brig of war has a brace in hand at every yard and wants twelve hands for her anchor:
    the last ordered are held till she has them, and the rest go on."""
    w = under_way(BRIG)
    give(w, "brace sharp up")
    w.run(1)
    braces = [i for i in w.ship.extra["evolutions"].instances if i.evo.id == "brace"]
    assert len(braces) == 8 and not any(i.waiting for i in braces)
    give(w, "let go the anchor")
    w.run(1)
    held = lines(w, "hands to let go the anchor")
    assert 1 <= len(held) < 8
    assert not lines(w, "Belayed bracing the fore yard:")
    assert at_work(w)["let_go_anchor"].assignment.outcome == hands.ENOUGH


def test_the_braces_put_off_for_coming_to_an_anchor_are_let_go_when_she_rounds_to():
    """`come to an anchor` calls all hands from the braces, as it always has, and takes in the
    sail they were for: what is not begun again by then is dropped, and said."""
    w = under_way(MERCHANT_BRIG)
    give(w, "brace sharp up", "heave the lead", "come to an anchor")
    for _ in range(120):
        w.run(30)
        if [e for e in w.log if e.kind == "ship.brought_up"] and not at_work(w):
            break
    assert [e for e in w.log if e.kind == "ship.brought_up"]
    assert not at_work(w)
    assert lines(w, "Belayed bracing the fore yard", "she is coming to her anchor")
