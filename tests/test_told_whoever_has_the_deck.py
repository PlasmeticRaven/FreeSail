"""What is told does not hang on who has the deck (standard case 10; carried fault 495);
`captain: stand aside`, the other word to `carry on`; and the player's own person is where the
player left him (cases 11 and 20; carried fault 496).

In `first-action` the cutter's captain challenges the stranger, who answers with a guess. With the
rules captain in command it was said that the answer was wrong; with the player in command, the
reply was logged and nothing was said of it."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from checkpoint_names import scenario_world  # noqa: E402

WRONG = "answers the private signal wrong: a stranger under false colours, an enemy."


def _begun(seconds: int) -> Any:
    return scenario_world(ROOT / "data" / "scenarios" / "first-action.yaml", seconds)


def _said(w: Any, kind: str) -> list[Any]:
    return [e for e in w.log if e.kind == kind]


@pytest.mark.parametrize("hers", [True, False], ids=["the player's", "the rules captain's"])
def test_a_wrong_answer_to_the_private_signal_is_told_whoever_has_the_deck(hers):
    w = _begun(660)
    assert _said(w, "signal.made") and not _said(w, "signal.private_reply")
    if hers:
        w.submit("captain: stand aside")
        assert w.captain.aside
    w.run(600)
    reply, judged = _said(w, "signal.private_reply"), _said(w, "signal.private_judged")
    assert len(reply) == 1 and len(judged) == 1 and judged[0].text.endswith(WRONG)
    assert 0 <= judged[0].tick - reply[0].tick <= 60
    if hers:  # the verdict alone: nothing done by it over the player's head
        assert not [e for e in w.log if e.tick > 660 and str(e.actor).startswith("captain's rule")]


def test_captain_stand_aside_puts_him_aside_and_is_refused_where_he_is():
    w = _begun(30)
    said = w.submit("captain: stand aside")
    assert said.kind == "captain.stand_aside" and said.text == "The deck is yours."
    aside = _said(w, "captain.aside")
    assert len(aside) == 1 and "'captain: carry on' gives her back to him" in aside[0].text
    again = w.submit("captain: stand aside")
    assert again.kind == "order.rejected" and "stands aside already" in again.text
    w.submit("captain: carry on")
    assert w.captain.commands
    assert w.submit("Captain: stand aside.").kind == "captain.stand_aside" and w.captain.aside


def test_a_ship_with_no_intent_has_nobody_to_stand_aside():
    w = scenario_world(ROOT / "data" / "scenarios" / "tender.yaml", 5)
    said = w.submit("captain: stand aside")
    assert said.kind == "order.rejected" and "the ship is yours" in said.text


@pytest.mark.parametrize("hers", [True, False], ids=["the player's", "the rules captain's"])
def test_noon_comes_and_the_captain_is_where_the_player_left_him(hers):
    """The cutter's captain is her master, and worked the day's reckoning in the gunroom from noon
    for half an hour while the rules captain had her: `the enemy` was refused him, and nothing
    said that he had gone below. By his own word he goes, and the refusal says how he comes up."""
    from freesail.world.knowledge import players_person

    w = _begun(30)
    if hers:
        w.submit("captain: stand aside")
    me = players_person(w)
    w.run(7200 + 600 - 30)
    assert w.people.effective_place(me) == "quarterdeck"
    works = [e for e in w.log if e.kind == "master.works_here"]
    assert works and "where he stands" in works[-1].text
    assert "you are in" not in w.submit("the enemy").text
    w.submit("go below")
    refused = w.submit("the enemy").text
    assert "you are in the cabin: come on deck to have it" in refused, refused


def test_a_game_of_a_save_from_before_goes_on_by_the_rules_it_had():
    """Its replay is the game it was: the word was refused, the answer not judged while the player
    had her, and her captain below at noon while the rules captain had her."""
    from freesail.world.knowledge import players_person

    w = _begun(30)
    w.begun_with = None  # as a save from before has it: the count is not in it
    assert w.submit("captain: stand aside").kind == "order.rejected" and w.captain.commands
    w.submit("go below")
    assert w.submit("the enemy").text.endswith("you are in the cabin.")  # and not how he comes up
    w.submit("come on deck")
    w.submit("steer north")
    if not w.captain.aside:  # by the old rule an order of the first five minutes was no hand
        w.run(300)
        w.submit("steer north")
    assert w.captain.aside
    w.run(1200 - w.clock.tick)
    assert _said(w, "signal.private_reply") and not _said(w, "signal.private_judged")
    w.submit("captain: carry on")
    w.run(7200 + 600 - w.clock.tick)
    assert w.people.effective_place(players_person(w)) == "gunroom"
    assert not _said(w, "master.works_here")


def test_our_colours_struck_from_the_players_deck_she_lies_to_and_is_taken():
    """Standard case 13 as the owner plays it: the guns cleared away at the start, and the colours
    struck. "She lies to for the enemy" was said and she sailed on, the Renard chasing her for an
    hour and a half and never up with her: she was hove to only where the rules captain had her."""
    w = _begun(0)
    for order in ("beat to quarters", "cast loose the guns", "fire as they bear"):
        w.submit(order)
    w.run(700)
    assert w.captain.aside and w.own is w.__dict__["_own"]
    assert "she lies to for" in w.submit("strike the colours").text
    w.run(300)
    assert w.readings.value("manoeuvre_in_hand") in ("hove to", "heaving to")
    w.run(2100)
    assert w.own is not w.__dict__["_own"], "she is not taken"


def test_a_save_from_before_strikes_as_it_was_played():
    w = _begun(60)
    w.begun_with = None
    w.captain.aside = True  # the player's hand, by the older rule given after five minutes
    w.submit("strike the colours")
    assert w.captain.state == "struck"
    assert not [e for e in w.log if "the colours struck" in e.text and "heaving to" in e.text]
