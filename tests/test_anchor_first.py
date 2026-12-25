"""The order to anchor goes before the casts and the bracing (carried fault 313; the owner, 25
December 2026: "the anchor order should take precedence"): whoever gives it, no cast of the lead,
no heave of the log and no brace keeps it waiting, what is put off is said, and nothing is left
half done. No cast keeps a heave-to waiting either (carried fault 413)."""

from __future__ import annotations

from datetime import datetime

import pytest

from freesail import units
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import officer
from freesail.agents.model import Reply
from freesail.api import readings
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.crew import hands
from freesail.evolutions import registry, runner
from tests.test_agents import late, reply

MERCHANT_BRIG = "data/ships/merchant-brig.yaml"  # a watch of seven: one brace at a time
BRIG = "data/ships/brig.yaml"  # a watch for every brace at once
FRIGATE = "data/ships/frigate-36.yaml"
SCHOONER = "data/ships/topsail-schooner.yaml"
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


# ---------------------------------------------------------------------------
# To heave to
# ---------------------------------------------------------------------------


def sailing(ship: str):
    """Off Falmouth by the wind, her plain sail set and four knots and more on her."""
    w = under_way(ship)
    give(w, "set plain sail")
    while at_work(w) or w.ship.dyn.u < units.knots_to_ms(4.0):
        assert w.clock.tick < 1800
        w.run(30)
    return w


@pytest.mark.parametrize("ship", [FRIGATE, SCHOONER], ids=["frigate", "schooner"])
def test_fault_413_an_order_to_heave_to_waits_for_no_cast(ship):
    """The lead just ordered, and the shore ahead: the heave-to is in hand in the next second, and
    one line says that the cast is gone. OLD: it was begun when the lead was in, 87 seconds after,
    and later by as much as the lead had to wait for its own two hands."""
    w = sailing(ship)
    give(w, "heave the lead", "heave to")
    w.run(1)
    now = at_work(w)
    assert "heave_lead" not in now and not now["heave_to"].waiting
    assert lines(w, "hands are wanted") == [
        "Belayed heaving the lead: the hands are wanted to heave to."
    ]
    for _ in range(20):
        w.run(30)
        if [e for e in w.log if e.kind == "ship.hove_to"]:
            break
    assert [e for e in w.log if e.kind == "ship.hove_to"]


@pytest.mark.parametrize("order", ["tack", "wear"])
def test_fault_413_a_tack_or_a_wear_waits_for_the_cast_as_before(order):
    """A captain who sounds as he comes about would lose every cast by it."""
    w = sailing(SCHOONER)
    give(w, "heave the lead", order)
    w.run(1)
    now = at_work(w)
    assert "heave_lead" in now and now[order].waiting
    assert not lines(w, "hands are wanted")


def test_fault_413_a_wait_for_the_sounding_ends_when_she_is_hove_to():
    """As for the anchor: the officer who had the lead hove, and stands by for the bottom, is
    woken with the line that says why no sounding will come."""
    w = sailing(SCHOONER)
    _h, reasons = officer_waiting(w, "heave the lead", "a sounding")
    give(w, "heave to")
    w.run(2)
    assert reasons == [LET_BE.format("lead").replace("for the anchor", "to heave to")]
    belayed = next(e for e in w.log if e.kind == "work.belayed")
    assert belayed.severity.value == "notable" and belayed.data["for"] == "heaving to"


# ---------------------------------------------------------------------------
# Whoever stood by for the cast
# ---------------------------------------------------------------------------


def officer_waiting(w, order, until):
    """An officer given the deck, whose first turn with it gives the order, if one is named, and
    stands by, and who at every other stands by for the watch: (the harness, the reasons of the
    turns after that one)."""
    reasons = []

    def act(last, _turns):
        if "tool_results" in last:
            return Reply()
        reasons.append(str(last.get("reason")))
        if reasons[-1] != "the deck, given by the captain":
            return Reply(calls=(call("stand_by", until="eight bells"),))
        given = [call("submit_order", text=order)] if order else []
        return Reply(calls=(*given, call("stand_by", until=until)))

    policy = SamplingPolicy.in_lockstep(None, "notable", "urgent")
    h = Harness(w, officer(policy, world=w), Fake([act], loop=True), save=lambda *_: None)
    h.model_name, h.door = "the fake", "runner"
    h.start()
    w.submit("you have the deck")
    w.run(1)
    assert len(reasons) == 2 and h.agent.stand_by.words == until, reasons
    reasons.clear()
    return h, reasons


LET_BE = "a cast let be: Belayed heaving the {}: the hands are wanted for the anchor."


@pytest.mark.parametrize("anchor", ANCHORS)
@pytest.mark.parametrize(
    "order, until, why",
    [
        ("heave the lead", "a sounding", LET_BE.format("lead")),
        ("heave the deep sea lead", "a sounding", LET_BE.format("deep-sea lead")),
        ("heave the lead", "the depth is under 5 fathoms", LET_BE.format("lead")),
        ("heave the lead", "depth under 5 fathoms", LET_BE.format("lead")),
        (
            "heave the lead",
            "a sounding, or eight bells",
            LET_BE.format("lead") + " (one of: a sounding, or eight bells)",
        ),
    ],
    ids=["the lead", "the deep-sea lead", "the depth", "the depth or the chart's", "or a bell"],
)
def test_a_wait_for_the_sounding_ends_when_the_cast_is_let_be(order, until, why, anchor):
    """The officer has the lead hove and stands by for what it brings; the captain orders the
    anchor. The officer is woken as the cast is let be, with that line for the reason. OLD
    (96c23cc1): no sounding came, and the officer had no turn in the eighty minutes sailed on."""
    w = under_way(MERCHANT_BRIG)
    _h, reasons = officer_waiting(w, order, until)
    give(w, anchor)
    w.run(2)
    assert reasons == [why]
    belayed = next(e for e in w.log if e.kind == "work.belayed")
    assert belayed.severity.value == "notable" and belayed.data["for"] == "the anchor"


@pytest.mark.parametrize(
    "order, until",
    [
        ("heave the log", "a sounding"),  # the log brings no sounding
        ("heave the log", "the speed exceeds 9 knots"),  # and her speed is hers, hove or not
        ("heave the lead", "a lunar"),
        ("heave the lead", "eight bells"),
    ],
)
def test_a_wait_the_cast_would_not_have_ended_goes_on(order, until):
    w = under_way(MERCHANT_BRIG)
    h, reasons = officer_waiting(w, order, until)
    give(w, "let go the anchor")
    w.run(2)
    assert lines(w, "wanted for the anchor")
    assert not reasons and h.agent.stand_by.words == until


def test_a_wait_for_the_lunar_ends_when_it_is_let_be():
    """The master and two mates called from the moon to the anchor: the officer who stood by for
    the longitude the captain had ordered is told so, as for the lead."""
    sc = Scenario(
        start_time=datetime(1805, 6, 5, 17, 40),  # the moon in distance of the sun
        wind_from_deg=0.0,
        wind_speed_kn=10.0,
        gustiness=0.0,
        variability=0.0,
        position=OFF_FALMOUTH,
        region="channel-west",
        ship_heading_deg=100.0,
        ship_speed_kn=3.0,
        instrument="sextant",
    )
    w = make_world(7, BRIG, sc)
    give(w, "take a lunar")
    _h, reasons = officer_waiting(w, None, "a lunar")
    assert "take_lunar" in at_work(w)
    give(w, "let go the anchor")
    w.run(2)
    assert reasons == [LET_BE.format("lunar").replace("heaving the", "taking a")]
    assert "take_lunar" not in at_work(w)


@pytest.mark.parametrize("until", ["a sounding", "the depth is under 5 fathoms"])
def test_a_cast_let_be_while_the_call_was_on_its_way_ends_the_wait_at_once(until):
    """The officer orders the lead; the anchor is ordered, and the cast let be, before the
    officer's stand-by for it has reached the game: it is not taken up to be slept through."""
    w = under_way(MERCHANT_BRIG)
    h = late(w, officer(SamplingPolicy.in_lockstep(None, "notable", "urgent"), world=w))
    h.deliver(Reply())
    w.submit("you have the deck")
    w.run(1)
    h.deliver(reply("", call("submit_order", text="heave the lead")))
    give(w, "let go the anchor")
    w.run(2)
    assert lines(w, "wanted for the anchor")
    h.deliver(reply("", call("stand_by", until=until)))
    w.run(1)
    assert not h.agent.standing_by
    (woke,) = [e.text for e in w.log if e.kind == "agent.resumed"]
    assert woke.startswith("[officer of the watch] A cast let be: Belayed heaving the lead")
    assert "while your call was on its way" in woke


def test_a_cast_belayed_by_order_or_for_the_anchor_is_told_apart():
    """Every line that takes a cast off the hands is of one kind; the anchor's says it is hers."""
    w = under_way(MERCHANT_BRIG)
    give(w, "heave the lead")
    said = w.submit("belay heaving the lead")
    assert said.kind == "work.belayed" and "for" not in said.data
    assert not readings.cast_let_be(("a sounding",), said.kind, said.data)


def test_what_each_cast_brings_is_an_event_or_a_reading_of_the_games():
    """The casts are all accounted for: the leads and the lunar bring what can be stood by for;
    the log brings nothing that can."""
    assert set(readings.CAST_BRINGS) == set(runner.CASTS) - {"heave_log"}
    for things in readings.CAST_BRINGS.values():
        for thing in things:
            assert thing in readings.EVENTS or thing in readings.REGISTRY, thing
