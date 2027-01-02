"""Package 153, carried faults 621 and 622: the captain's authority given to an officer by name, and
"aye" at the prompt with an officer's question up (player B's reading of group A)."""

from __future__ import annotations

import pytest

from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.core import replay
from tests.test_captains_leave_153 import HIS, _leaves, _seated
from tests.test_knowledge import _officer_seated, call, reply, world_at

ASKS = "ask the captain may I tack ship, sir?"


@pytest.mark.parametrize(
    "word",
    [
        "tell Mr Pearce you may work the ship",
        "tell the officer aye, you may work the ship",
        "say to Mr Pearce you have my authority",
        "Mr Pearce, you may work the ship",
    ],
)
def test_his_general_authority_is_given_by_telling_the_officer_so(word):
    """It was logged as a word said, gave nothing, and the officer's tack was refused."""
    w, h = _seated("you have the deck")
    e = w.submit(word)
    assert "has the captain's general authority to work the ship" in e.text, e.text
    assert h.agent.general and tools.may_give(w, OFFICER, "tack ship")
    taken = w.submit("tell Mr Pearce you may not work the ship")
    assert taken.kind == "agent.deck" and not h.agent.general, taken.text


def test_what_only_begins_so_is_a_word_like_any_other():
    w, h = _seated("you have the deck")
    assert w.submit("tell Mr Pearce the hands may work the ship").kind == "agent.told"
    assert w.submit("tell Mr Pearce you may not work the ship").kind == "agent.told"
    assert not h.agent.general


@pytest.mark.parametrize("yes", ["aye", "Yes", "very well, Mr Pearce", "make it so"])
def test_a_yes_at_the_prompt_answers_the_officers_question(yes):
    """It was refused as no order of the sails, his question hanging."""
    w, h = _seated()
    w.submit(ASKS, actor=HIS)
    e = w.submit(yes)
    assert e.text.startswith(f"The captain to the officer of the watch: {yes}. ") and (
        "this once" in e.text
    )
    assert _leaves(h) == ["tack ship"]
    # the question is answered: a second is no word to anybody, and a "no" takes the yes back
    assert w.submit("aye").kind == "order.rejected" and _leaves(h) == ["tack ship"]
    assert w.submit("no, wait").kind == "agent.told" and not _leaves(h)


def test_a_no_at_the_prompt_is_obeyed():
    w, h = _seated("you have the deck", "you may work the ship")
    w.submit(ASKS, actor=HIS)
    assert "is not to tack ship" in w.submit("No, Mr Pearce").text
    assert not tools.may_give(w, OFFICER, "tack ship")


@pytest.mark.parametrize("why", ["no question", "a report", "long ago", "another named", "gone"])
def test_a_yes_at_the_prompt_to_no_question_is_refused_as_it_was(why):
    w, h = _seated()
    if why == "a report":
        w.submit("say to the captain the wind is backing", actor=HIS)
    elif why != "no question":
        w.submit(ASKS, actor=HIS)
    if why == "long ago":
        w.run(301)
    if why == "gone":
        h.stand_down("the session ended")
    e = w.submit("aye, Mr Harvey" if why == "another named" else "aye")
    assert e.kind == "order.rejected" and "is not an order this ship understands" in e.text
    assert not _leaves(h)


@pytest.mark.parametrize("checkpoint", [True, False])
def test_a_yes_at_the_prompt_is_the_same_in_a_game_saved_and_opened(checkpoint, tmp_path):
    from freesail.api.session import ship_factory

    w = world_at()
    asks = reply("", call("submit_order", text=ASKS))
    _officer_seated(w, [asks, reply("", call("stand_by", until="a glass"))])
    w.run(5)
    assert "this once" in w.submit("aye").text
    w.run(30)
    path = tmp_path / "aye.json"
    replay.save_to_file(w, path, checkpoint=checkpoint)
    copy, _report = replay.load_report(path, ship_factory)
    assert _leaves(copy.agents[OFFICER]) == ["tack ship"]
