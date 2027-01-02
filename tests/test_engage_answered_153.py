"""Package 153, carried fault 587: an officer told to engage, who is asked to which side or which
ship, can answer by the same leave; and the leave is for that sail and no other."""

from __future__ import annotations

import pytest

from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.combat.guns import battery_of
from tests.test_knowledge import _officer_seated
from tests.test_sail_by_name import sails_about

TELL = "tell the officer of the watch to "
# the brig-sloop Raven, French, on the starboard bow; the Swift, British, astern; a merchant brig
THE_BRIG = "engage the brig-sloop on the starboard bow"


def _told(*lines: str):
    w = sails_about()
    h = _officer_seated(w)
    w.run(5)
    for line in lines:
        e = w.submit(line)
        assert e.kind != "order.rejected", e.text
    return w, h


def _gives(w, order: str) -> str:
    return str(tools.call(w, OFFICER, "submit_order", {"text": order}))


@pytest.mark.parametrize(
    "answer",
    [
        "engage the brig-sloop on the starboard bow to starboard",
        "engage the French brig-sloop on the starboard bow to starboard",
        "engage her to starboard",  # as the question puts it, she being the nearest enemy
    ],
)
def test_the_officer_told_to_engage_answers_the_question_his_order_raises(answer):
    """He is asked "to which side?", in the words of the order he was told to give, and his answer
    was refused: "has not the deck"."""
    w, h = _told("beat to quarters", "clear for action")
    w.run(900)
    e = w.submit(TELL + THE_BRIG)
    assert e.kind != "order.rejected", e.text
    assert not h.agent.has_deck
    asked = _gives(w, THE_BRIG)
    assert "to which side? Say 'engage her to starboard'" in asked, asked
    taken = _gives(w, answer)
    assert "has not the deck" not in taken, taken
    battery = battery_of(w.ship)
    assert (battery.target, battery.engaged) == ("raven", "starboard")


@pytest.mark.parametrize(
    "told, order, may",
    [
        ("engage the brig", "engage the brig to larboard", True),
        ("engage the brig", "engage the brig bearing NE, distant three cables, to larboard", True),
        ("engage the brig to starboard", "engage the French brig to starboard", True),
        ("lay her aboard: the brig", "lay her aboard: the French brig", True),
        ("lay her aboard: the brig", "lay her aboard: the brig", True),
        ("lay her aboard: the wind is fair for it", "lay her aboard", True),
        ("engage the French brig", "engage the French brig-sloop on both sides", True),
        # the same sail by other words, as they lie: she is the French brig, on the starboard bow
        ("engage the French brig", "engage the brig on the starboard bow to starboard", True),
        ("engage the nearer brig", "engage the nearer to starboard", True),
        ("engage the brig", "engage the nearer to starboard", True),
        ("engage the merchant brig", "engage the nearer to starboard", False),
        # another side, another sail, another place than the captain's
        ("engage the brig to starboard", "engage the brig to larboard", False),
        ("engage the brig to starboard", "engage the French brig", False),
        ("engage the brig", "engage the frigate to starboard", False),
        ("engage the French brig", "engage the British brig to starboard", False),
        ("engage the brig on the starboard bow", "engage the brig astern to starboard", False),
        ("engage the brig bearing NE", "engage the brig bearing SW to starboard", False),
        ("engage the merchant brig", "engage her to starboard", False),  # she is no enemy
        ("engage the brig", "engage the Nancy to starboard", False),
        ("engage the brig", "engage our consort the brig to starboard", False),
        ("lay her aboard: the French brig", "lay her aboard: the merchant brig", False),
        # another order
        ("engage the brig", "lay her aboard: the brig", False),
        ("engage the brig", "fire", False),
    ],
)
def test_the_leave_is_for_that_sail_with_more_said_of_her_and_for_no_other(told, order, may):
    w, _h = _told(TELL + told)
    assert tools.told_order(w, OFFICER, order) is may


def test_a_leave_taken_back_answers_no_question():
    w, _h = _told(TELL + THE_BRIG, TELL + "do not engage the brig-sloop on the starboard bow")
    assert not tools.told_order(w, OFFICER, THE_BRIG + " to starboard")


TWO_FRENCH = (
    # id, name, description, nation, bearing (true), miles
    ("raven", "Raven", "brig-sloop", "france", 45.0, 0.30),
    ("lion", "Lion", "corvette", "france", 315.0, 0.36),
    ("swift", "Swift", "brig-sloop", "britain", 180.0, 0.40),
    ("loup", "Loup", "brig-sloop", "france", 90.0, 3.0),
)


@pytest.mark.parametrize(
    ("order", "may"),
    [
        ("lay her aboard: the corvette", True),
        ("lay her aboard: the French brig-sloop on the starboard bow", True),
        ("lay her aboard: the British brig-sloop", False),  # a friend, and not asked about
        ("lay her aboard: the farther", False),  # a third, three miles off
        ("lay her aboard: the sail", False),  # he has chosen neither
        ("engage the corvette to larboard", False),
    ],
)
def test_told_only_to_lay_her_aboard_he_names_either_of_the_two_she_may_be(order, may):
    """Carried fault 662: and no third. What "her" may be is read, and nothing is asked by it."""
    w = sails_about(TWO_FRENCH)
    _officer_seated(w)
    w.run(5)
    assert w.submit(TELL + "lay her aboard").kind != "order.rejected"
    asked = dict(w.lookout.__dict__.get("_asked") or {})
    assert tools.told_order(w, OFFICER, order) is may
    assert dict(w.lookout.__dict__.get("_asked") or {}) == asked


@pytest.mark.parametrize(
    ("answer", "she"),
    [
        ("the nearer", "lion"),  # of the two: a friend lies nearer than either
        ("the farther", "raven"),  # of the two: a third lies farther
        ("the brig-sloop", "raven"),
        ("the corvette", "lion"),
    ],
)
def test_asked_which_she_is_the_officer_answers_as_he_was_bidden(answer, she):
    """ "Say which, by her bearing, or as the nearer or the farther": of those he was asked of."""
    w = sails_about(TWO_FRENCH)
    _officer_seated(w)
    w.run(5)
    w.submit(TELL + "lay her aboard")
    asked = _gives(w, "lay her aboard")
    assert "may be meant by 'her'" in asked and "the nearer or the farther" in asked, asked
    given = f"lay her aboard: {answer}"
    assert tools.told_order(w, OFFICER, given), answer
    assert "has not the deck" not in _gives(w, given)
    assert w.lookout.may_be_meant(answer, w, by="the officer of the watch") == {she}


def test_a_question_put_to_the_captain_is_not_the_officers_to_answer():
    """ "The nearer" of the captain's two is a friend where the officer was asked nothing."""
    w = sails_about(TWO_FRENCH)
    _officer_seated(w)
    w.run(5)
    assert "may be meant by 'her'" in w.submit("lay her aboard").text
    w.submit(TELL + "lay her aboard")
    assert not tools.told_order(w, OFFICER, "lay her aboard: the nearer")


@pytest.mark.parametrize(
    ("told", "order", "may"),
    [
        ("engage the brig-sloop", "engage the British brig-sloop to starboard", False),
        ("engage the brig-sloop", "engage the French brig-sloop to starboard", True),
        ("lay her aboard: the brig-sloop", "lay her aboard: the British brig-sloop", False),
        # the captain's own choice stands, whoever she is
        ("engage the British brig-sloop", "engage the British brig-sloop to starboard", True),
        (
            "engage the British brig astern",
            "engage the British brig-sloop astern to starboard",
            True,
        ),
    ],
)
def test_a_friend_is_nobodys_choice_but_the_captains(told, order, may):
    """The officer's reader of 6cfc515b7: "the British brig-sloop" was "the brig" with more said of
    her, and the guns were laid on a British ship."""
    w = sails_about(TWO_FRENCH)
    _officer_seated(w)
    w.run(5)
    assert w.submit(TELL + told).kind != "order.rejected"
    assert tools.told_order(w, OFFICER, order) is may
