"""Package 153, group B: a captain's "no" is obeyed, and answers the question it was said to (player
B's reading of group A, and the lead's rulings of 1 January 2027)."""

from __future__ import annotations

import pytest

from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.core import replay
from tests import test_knowledge
from tests.test_captains_leave_153 import HIS, _leaves, _seated, _tired
from tests.test_knowledge import _officer_seated, call, reply, world_at

WHOLE = ("you have the deck", "you may work the ship")
NO_TACK = "The officer of the watch is not to tack ship until the captain says otherwise."


def _asks(w, words: str) -> None:
    w.submit(f"ask the captain {words}", actor=HIS)


def _gives(w, order: str, **more) -> str:
    return str(tools.call(w, OFFICER, "submit_order", {"text": order, **more}))


@pytest.mark.parametrize(
    "no", ["no", "No, sir, not yet.", "Wait", "Do not do it", "No; she gripes"]
)
@pytest.mark.parametrize("has", [WHOLE, ("you may tack ship",), ("tell the officer tack ship",)])
def test_a_no_to_an_asking_forbids_the_thing_whatever_leave_stands(has, no):
    """With the general authority, or leave by name, "May I tack ship, sir?", "no", and the tack
    went, and nobody was told."""
    w, h = _seated(*has)
    assert tools.may_give(w, OFFICER, "tack ship")
    _asks(w, "may I tack ship, sir?")
    h.agent.notices.clear()
    assert w.submit(f"tell the officer {no}").text.endswith(NO_TACK)
    assert any("you are not to tack ship until told otherwise" in n for n in h.agent.notices)
    assert not tools.may_give(w, OFFICER, "tack ship")
    assert "may not tack ship: the captain has said no to it." in _gives(w, "tack ship")
    assert not w.ship.extra.get("evolution")


def test_a_no_forbids_that_thing_alone():
    w, _h = _seated(*WHOLE)
    _asks(w, "may I take in the royals, sir?")
    w.submit("tell the officer no")
    assert not tools.may_give(w, OFFICER, "take in the royals")
    assert not tools.may_give(w, OFFICER, "take in the topgallants and royals")
    for order in ("take in the topgallants", "set the royals", "tack ship"):
        assert tools.may_give(w, OFFICER, order), order


def test_a_no_to_a_choice_is_to_all_that_was_named():
    w, _h = _seated(*WHOLE)
    _asks(w, "may I tack ship or wear ship, sir?")
    w.submit("tell the officer no")
    assert not tools.may_give(w, OFFICER, "tack ship")
    assert not tools.may_give(w, OFFICER, "wear ship")


@pytest.mark.parametrize(
    "otherwise",
    [
        "you may tack ship",
        "tell the officer tack ship",
        "tell the officer you may tack ship now",
        "you may work the ship",
        "a yes",
    ],
)
def test_the_no_stands_until_the_captain_says_otherwise(otherwise):
    w, _h = _seated(*WHOLE)
    _asks(w, "may I tack ship?")
    w.submit("tell the officer no")
    w.run(3600)
    w.submit("you have the deck")
    assert not tools.may_give(w, OFFICER, "tack ship")
    if otherwise == "a yes":
        _asks(w, "may I tack ship now?")
        text = w.submit("tell the officer yes").text
        assert text.endswith("The officer of the watch may tack ship again, by the captain's word.")
    else:
        assert w.submit(otherwise).kind != "order.rejected"
    assert tools.may_give(w, OFFICER, "tack ship")


@pytest.mark.parametrize("word", ["tell the officer do not tack ship", "you may not tack ship"])
def test_a_plain_forbidding_is_a_no(word):
    """Under the general authority "do not tack ship" changed nothing, and "you may not tack ship"
    was refused as an order: "was not allowed to tack ship"."""
    w, _h = _seated(*WHOLE)
    assert w.submit(word).text.endswith(NO_TACK)
    assert not tools.may_give(w, OFFICER, "tack ship") and tools.may_give(w, OFFICER, "wear ship")


@pytest.mark.parametrize(
    "word",
    [
        "do not tack ship before eight bells",
        "do not wait for me, tack ship",
        "no need to ask",
        "no sign of the brig yet",
        "never mind the royals",
    ],
)
def test_what_is_no_plain_no_forbids_nothing(word):
    w, h = _seated(*WHOLE)
    w.submit(f"tell the officer {word}")
    assert not h.agent.forbidden and tools.may_give(w, OFFICER, "tack ship")


def test_the_officers_own_word_of_danger_is_open_still():
    w, _h = _seated(*WHOLE)
    _asks(w, "may I heave to, sir?")
    w.submit("tell the officer no")
    assert "the captain has said no to it" in _gives(w, "heave to")
    assert "said no" not in _gives(w, "heave to", danger="breakers ahead")


# -- a no answers the question it was said to -------------------------------------------------


def test_a_no_to_one_question_takes_back_no_yes_to_another():
    w, h = _seated()
    _asks(w, "may I tack ship, sir?")
    assert "this once" in w.submit("tell the officer yes").text
    _asks(w, "may I take in the royals, sir?")
    assert "taken back" not in w.submit("tell the officer no").text
    assert _leaves(h) == ["tack ship"] and tools.told_order(w, OFFICER, "tack ship")
    assert not tools.told_order(w, OFFICER, "take in the royals")


def test_a_no_to_a_question_of_fact_takes_back_nothing():
    w, h = _seated()
    _asks(w, "may I tack ship, sir?")
    w.submit("tell the officer yes")
    _asks(w, "is the wind backing, sir?")
    assert "taken back" not in w.submit("tell the officer no").text
    assert _leaves(h) == ["tack ship"] and not h.agent.forbidden


def test_second_thoughts_take_back_the_last_yes_and_not_the_one_before():
    w, h = _seated()
    for order in ("tack ship", "take in the royals"):
        _asks(w, f"may I {order}, sir?")
        w.submit("tell the officer yes")
    text = w.submit("tell the officer no, wait").text
    assert "The captain's word to take in the royals is taken back." in text
    assert _leaves(h) == ["tack ship"]


# -- a yes to an officer who may do it already ------------------------------------------------


@pytest.mark.parametrize("has", [WHOLE, ("you may tack ship",)])
@pytest.mark.parametrize("asking", ["shall I tack, sir?", "may I tack ship, sir?"])
def test_a_yes_to_an_officer_who_may_do_it_already_says_nothing_of_leave(has, asking):
    w, h = _seated(*has)
    stood = _leaves(h)
    _asks(w, asking)
    assert w.submit("tell the officer very well").text.endswith("very well")
    assert _leaves(h) == stood and tools.may_give(w, OFFICER, "tack ship")


# -- kept, and by the other door --------------------------------------------------------------


@pytest.mark.parametrize("checkpoint", [True, False])
def test_a_no_stands_in_a_game_saved_and_opened(checkpoint, tmp_path):
    from freesail.api.session import ship_factory

    w = world_at()
    asks = reply("", call("submit_order", text="ask the captain may I tack ship?"))
    _officer_seated(w, [asks, reply("", call("stand_by", until="a glass"))])
    w.run(5)
    for line in (*WHOLE, "tell the officer no"):
        assert w.submit(line).kind != "order.rejected"
    w.run(30)
    path = tmp_path / "no.json"
    replay.save_to_file(w, path, checkpoint=checkpoint)
    copy, _report = replay.load_report(path, ship_factory)
    assert copy.agents[OFFICER].agent.forbidden == ["tack ship"]
    assert not tools.may_give(copy, OFFICER, "tack ship")


@pytest.mark.parametrize("who", ["the player", "a model"])
def test_a_model_captains_answer_no_forbids_it_too(who, monkeypatch):
    monkeypatch.setattr(test_knowledge, "ASKED", "ask the captain may I tack ship?")
    w, h, s, _give = test_knowledge._asks_and_is_answered(who, True)
    s.agent.general = True
    assert tools.may_give(w, s.station.name, "tack ship")
    result = str(tools.call(w, h.station.name, "answer", {"text": "No."}))
    assert "is not to tack ship until the captain says otherwise." in result
    assert not tools.may_give(w, s.station.name, "tack ship")


def test_the_no_was_said_to_that_officer_and_not_to_the_next():
    w, h = _seated(*WHOLE)
    _asks(w, "may I tack ship, sir?")
    w.submit("tell the officer no")
    h.stand_down("the session ended")
    assert not h.agent.forbidden


def test_another_man_called_up_is_not_told_how_to_take_the_deck():
    """The sentence is the captain's (the officer's reader's wish of a test)."""
    w, h = _seated("you have the deck")
    master = next(p for p in w.people.people if p.role == "master")
    master.where = "quarterdeck"
    _tired(w)
    w.needs.sleep_below(master)
    assert h.agent.has_deck
    assert w.needs.wake(master, None, "called", called=True) == "You wake, on the quarterdeck."
