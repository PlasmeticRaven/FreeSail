"""Package 153, group A: the deck and the captain's leave (carried faults 511, 513, 520, 528 and
542, met in the owner's two long games of December 2026).

A captain on a visit to the sick berth is not wounded; the officer has the deck when the captain
goes below; the captain's leave is read for its meaning; and a word that forbids is never leave
(carried fault 296), however the leave is given."""

from __future__ import annotations

import pytest

from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.core import replay
from tests.test_knowledge import _officer_seated, call, reply, world_at

HIS = "the officer of the watch"


def _seated(*lines: str):
    w = world_at()
    h = _officer_seated(w)
    w.run(5)
    for line in lines:
        e = w.submit(line)
        assert e.kind != "order.rejected", e.text
    return w, h


def _may(w, order: str) -> bool:
    """Whether the officer, without the deck, may give it by the captain's word."""
    return tools.told_order(w, OFFICER, order)


def _leaves(h) -> list[str]:
    return [x[1] for x in h.agent.leaves or ()]


# -- 511: the sick berth ------------------------------------------------------------------


@pytest.mark.parametrize("place", ["the sick berth", "the cockpit"])
def test_truth_7_1151_a_captain_who_visits_the_sick_berth_is_not_wounded(place):
    """Truth 7-1151: the captain who goes to the sick berth or the cockpit on his feet keeps the
    command; wounded there, he gives it up."""
    w, _h = _seated(f"go to {place}")
    w.run(5)
    assert not [e for e in w.log if e.kind == "ship.command_devolved"]
    body = w.ship.extra["crew"].by_id[w.people.captain.sailor_id]
    body.hurt, body.wound, body.dressed = "wounded", "grave", True
    w.run(2)
    said = [e.text for e in w.log if e.kind == "ship.command_devolved"]
    assert said == ["The command devolves on Mr Pearce, the captain below wounded."]


# -- 513: the deck as the captain goes below --------------------------------------------------


@pytest.mark.parametrize(
    ("order", "head"),
    [
        ("go below", "The captain went below to his cabin"),
        ("go to the gunroom", "Captain Bowen went below to the gunroom"),
        ("go to the sick berth", "Captain Bowen went below to the sick berth"),
    ],
)
def test_truth_7_1152_the_deck_is_given_to_the_officer_as_the_captain_goes_below(order, head):
    """Truth 7-1152 (the owner's word, 31 December 2026): the officer whose station is held has
    the deck from the captain's going below, and is told so; no leave comes with it, and the
    captain's coming on deck takes nothing back."""
    w, h = _seated()
    assert not h.agent.deck
    e = w.submit(order)
    assert e.text == f"{head}; the deck is given to Mr Pearce."
    assert h.agent.deck and not h.agent.general and not _leaves(h)
    assert any("on going below gives you the deck" in n for n in h.agent.notices)
    assert tools.judge(w, OFFICER, "tack ship")[1]  # a manoeuvre is the captain's still
    assert w.submit("come on deck").kind != "order.rejected" and h.agent.deck
    # he has it already: nothing is given a second time
    n = len(h.agent.notices)
    assert "given" not in w.submit(order).text and len(h.agent.notices) == n
    w.submit("come on deck")
    assert w.submit("I have the deck").kind == "agent.deck" and not h.agent.deck


def test_with_nobody_seated_the_ships_own_officer_has_the_deck_as_before():
    w = world_at()
    text = "The captain went below to his cabin; the deck is the officer of the watch's."
    assert w.submit("go below").text == text


def test_an_officer_who_cannot_take_the_deck_is_not_given_it_and_the_line_says_so():
    w, h = _seated()
    w.stations.holder(OFFICER).sick = True
    text = "The captain went below to his cabin; Mr Pearce cannot take the deck, and nobody has it."
    assert w.submit("go below").text == text and not h.agent.deck


# -- 542: what stands before the comma --------------------------------------------------------


@pytest.mark.parametrize(
    ("said", "order"),
    [
        ("Aye, you may tack ship", "tack ship"),
        ("At once, you may heave to", "heave to"),
        ("Aye, Mr Pearce, you may tack ship", "tack ship"),
        ("Very well. You may tack ship", "tack ship"),
        ("Say to the officer Aye, you may hoist false colours", "hoist false colours"),
        ("Tell the officer, you may tack ship", "tack ship"),
    ],
)
def test_aye_you_may_is_leave_and_names_no_station(said, order):
    w, _h = _seated(said)
    assert _may(w, order)


@pytest.mark.parametrize("said", ["No, you may not {}", "Say to the officer aye, you may not {}"])
def test_aye_you_may_not_forbids(said):
    w, _h = _seated("you may tack ship", said.format("tack ship"))
    assert not _may(w, "tack ship")


def test_very_well_you_have_the_deck_gives_it_and_a_stranger_named_is_still_refused():
    _w, h = _seated("Very well, Mr Pearce, you have the deck")
    assert h.agent.deck
    w, _h = _seated()
    assert "names no station aboard" in w.submit("cook, you may tack ship").text


# -- 528: the answering pendant ---------------------------------------------------------------


def test_truth_7_1153_the_answering_pendant_is_within_the_general_authority():
    """Truth 7-1153: an officer with the deck and leave to work the ship may answer a signal; the
    private signal, which tells who we are, is kept for the captain's leave by name."""
    w, h = _seated("you have the deck", "you may work the ship")
    for order in ("answer the signal", "hoist the answering pendant"):
        assert tools.judge(w, OFFICER, order)[1] == ""
    assert "not within it" in tools.judge(w, OFFICER, "answer the private signal")[1]
    assert "the answering pendant to a signal" in h.agent.general_said()


# -- 520: his words read for their meaning ------------------------------------------------------


@pytest.mark.parametrize(
    ("told", "order", "other"),
    [
        ("the flying jib can be taken in", "take in the flying jib", "set the flying jib"),
        ("soundings with the lead if you like", "heave the lead", "heave the log"),
        (
            "Make the signal for requirement of assistance for Archer",
            "make the signal No. 314",
            "make the signal No. 16",
        ),
        (
            "make the signal No. 314",
            "make the signal for requirement of assistance",
            "make the signal to chase",
        ),
        (
            "Make it so, send the boat to the Espi\u00e8gle for Mr Lacey.",
            "send the boat to the Espiegle for Mr Lacey",
            "send the boat to the Espiegle for Mr Jones",
        ),
        ("Mr Harvey is wanted. Send for him.", "send for Mr Harvey", "send for Mr Ward"),
        ("you may fire", "fire a shot across her bows", "run out the guns"),
    ],
)
def test_the_leave_is_read_for_its_meaning_and_no_wider(told, order, other):
    w, _h = _seated(f"tell the officer {told}")
    assert _may(w, order) and not _may(w, other)


@pytest.mark.parametrize(
    ("given", "taken", "order"),
    [
        ("the royals can be set", "do not set the royals", "set the royals"),
        ("set the royals", "the royals cannot be set", "take in the royals"),
        ("the royals can be set when I give the word", "", "set the royals"),
        ("if the royals can be set, tell me", "", "set the royals"),
        ("can the royals be set?", "", "set the royals"),
        ("the soundings are eight fathoms", "", "heave the lead"),
        (
            "make the signal for requirement of assistance",
            "do not make the signal No. 314",
            "make the signal for requirement of assistance",
        ),
        ("you may fire", "hold your fire", "fire a shot across her bows"),
        ("Mr Harvey is wanted, but do not send for him", "", "send for Mr Harvey"),
    ],
)
def test_what_forbids_waits_or_asks_is_no_leave_in_the_new_forms_either(given, taken, order):
    w, _h = _seated(*(f"tell the officer {x}" for x in (given, taken) if x))
    assert not _may(w, order)


def test_him_and_her_are_the_last_named_between_the_two_and_nobody_when_none_was():
    w, h = _seated()
    e = w.submit("you may send for him")
    assert e.kind == "order.rejected" and "say whom" in e.text
    e = w.submit("tell the officer send for him")
    assert "Whom is to be sent for is not said" in e.text and not _leaves(h)
    w.submit("say to the captain Mr Harvey and Mr Ward are below", actor=HIS)
    assert "Mr Ward, and for no other person" in w.submit("you may send for him").text
    assert _may(w, "send for Mr Ward") and not _may(w, "send for Mr Harvey")
    w.submit("say to the captain Mr Harvey and Mr Ward are below", actor=HIS)
    w.submit("tell the officer send for them")
    assert _may(w, "send for Mr Harvey") and _may(w, "send for Mr Ward")
    assert not _may(w, "send for Mr Bailey")


# -- 520: the captain's plain yes (the lead's ruling, 31 December 2026) --------------------------

YES = "The captain's yes is taken for leave to the officer of the watch to {}, this once."


@pytest.mark.parametrize("yes", ["Aye", "Aye, make it so", "Make it so, Mr Pearce", "Very well."])
@pytest.mark.parametrize(
    ("asked", "order"),
    [
        ("ask the captain may I steer north-east by east?", "steer north-east by east"),
        ("say to the captain I propose to set the royals, sir.", "set the royals"),
    ],
)
def test_truth_7_1154_a_plain_yes_is_leave_for_the_one_order_asked_and_once(yes, asked, order):
    """Truth 7-1154: a captain's plain yes is leave for the one order that the officer's last words
    named, once, and the log says which."""
    w, h = _seated()
    assert w.submit(asked, actor=HIS).kind == "agent.told"
    e = w.submit(f"tell the officer {yes}")
    assert e.text.endswith(YES.format(order)), e.text
    assert _may(w, order) and _leaves(h) == [order]
    assert w.submit(order, actor=HIS).kind != "order.rejected"
    assert not _may(w, order) and not _leaves(h)


@pytest.mark.parametrize(
    ("asked", "between", "yes", "order"),
    [
        ("ask the captain may I tack ship or heave to?", (), "Aye", "tack ship"),
        (
            "ask the captain may I tack ship?",
            (("captain", "say A fine night"),),
            "Aye",
            "tack ship",
        ),
        (
            "ask the captain may I tack ship?",
            (("the carpenter", ""),),
            "Aye",
            "tack ship",
        ),
        ("ask the captain may I tack ship?", (), "Aye, but wait", "tack ship"),
        ("ask the captain may I tack ship?", (), "Aye, presently", "tack ship"),
        ("ask the captain may I tack ship?", (), "No", "tack ship"),
        ("ask the captain may I tack ship?", (), "Not yet, carry on", "tack ship"),
        ("say to the captain I would not tack ship yet", (), "Very well", "tack ship"),
        ("say to the captain a fine evening, sir", (), "Aye", "tack ship"),
        (
            "ask the captain may I belay all standing orders?",
            (),
            "Aye",
            "belay all standing orders",
        ),
    ],
)
def test_a_yes_that_could_be_of_more_or_of_less_is_no_leave(asked, between, yes, order):
    w, h = _seated()
    w.submit(asked, actor=HIS)
    for actor, line in between:
        if line:
            assert w.submit(line, actor=actor).kind == "agent.spoke"
        else:
            w.world_order(f'say as {actor}: "The pumps suck, sir."')
            assert w.log[-1].kind != "order.rejected", w.log[-1].text
    w.submit(f"tell the officer {yes}")
    assert not _leaves(h) and not _may(w, order)
    assert tools.judge(w, OFFICER, order)[1]  # refused still, with its reason


def test_the_captain_takes_his_yes_back_in_the_next_breath():
    w, _h = _seated()
    w.submit("ask the captain may I tack ship?", actor=HIS)
    w.submit("tell the officer aye")
    assert _may(w, "tack ship")
    assert "taken back" in w.submit("tell the officer belay that").text
    assert not _may(w, "tack ship")


@pytest.mark.parametrize("checkpoint", [True, False])
def test_a_yes_and_a_deck_given_below_are_the_same_in_a_game_saved_and_opened(checkpoint, tmp_path):
    from freesail.api.session import ship_factory

    w = world_at()
    asks = [
        reply("", call("submit_order", text="ask the captain may I steer west?")),
        reply("", call("stand_by", until="a glass")),
    ]
    _officer_seated(w, asks)
    w.run(5)
    assert YES.format("steer west") in w.submit("tell the officer aye").text
    w.submit("go below")
    w.run(5)
    assert _may(w, "steer west")
    path = tmp_path / "yes.json"
    replay.save_to_file(w, path, checkpoint=checkpoint)
    copy, report = replay.load_report(path, ship_factory)
    assert report.how == ("checkpoint" if checkpoint else "replay")
    assert copy.agents[OFFICER].agent.deck and _may(copy, "steer west")
    tail = [
        (e.tick, e.kind, e.text) for e in w.log if e.kind.startswith(("agent.told", "captain."))
    ]
    again = [(e.tick, e.kind, e.text) for e in copy.log]
    assert tail and all(x in again for x in tail)


# -- 521: which boat a leave is for --------------------------------------------------------------

GOES = "The boat is the launch: she stands for all her boats here."


@pytest.mark.parametrize("deck", [(), ("you have the deck", "you may work the ship")])
def test_a_leave_to_move_a_boat_and_the_refusal_for_want_of_it_say_which_boat_goes(deck):
    """Carried fault 521: "You may hoist out the cutter" was taken, and the cutter then refused."""
    w, _h = _seated(*deck)
    assert tools.judge(w, OFFICER, "hoist out the cutter")[1].endswith(GOES)
    assert GOES in w.submit("you may hoist out the cutter").text
    assert GOES not in w.submit("you may tack ship").text
