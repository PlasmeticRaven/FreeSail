"""Package 153, group A: the deck and the captain's leave (carried faults 511, 513, 520, 528 and
542, met in the owner's two long games of December 2026).

A captain on a visit to the sick berth is not wounded; the officer has the deck when the captain
goes below; the captain's leave is read for its meaning; and a word that forbids is never leave
(carried fault 296), however the leave is given."""

from __future__ import annotations

import pytest

from freesail.agents import tools
from freesail.agents.agent import OFFICER, Grant
from freesail.core import replay
from freesail.world.needs import needs_of
from tests import test_knowledge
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


@pytest.mark.parametrize("why", ["sick", "ashore", "paused"])
def test_an_officer_who_cannot_take_the_deck_is_not_given_it_and_the_line_says_so(why):
    w, h = _seated()
    officer = w.stations.holder(OFFICER)
    if why == "sick":
        officer.sick = True
    elif why == "ashore":
        officer.aboard, officer.where, officer.port = False, "shore", "falmouth"
    else:
        h.pause("the owner's word")
    text = "The captain went below to his cabin; Mr Pearce cannot take the deck, and nobody has it."
    assert w.submit("go below").text == text and not h.agent.deck


def _tired(w):
    w.needs.take_in_hand(w.people.captain)
    needs_of(w.people.captain).awake_h = 18.0
    return w.people.captain


@pytest.mark.parametrize("from_where", ["quarterdeck", "tops", "gunroom"])
def test_the_captain_who_turns_in_from_the_deck_has_gone_below_like_any_other(from_where):
    """The most ordinary of the ways below gave nobody the deck (the reader on 91e6a641)."""
    w, h = _seated(*{"tops": ["go aloft"], "gunroom": ["go to the gunroom"]}.get(from_where, []))
    if from_where == "gunroom":
        w.submit("I have the deck")
    captain = _tired(w)
    e = w.submit("sleep")
    # from the gunroom too, with the deck taken back there: nobody awake had it (fault 623)
    line = "; the deck is given to Mr Pearce. Your next order wakes you"
    assert e.text.startswith("You turn in below, in the") and line in e.text, e.text
    assert h.agent.deck and captain.needs.asleep
    w.run(5)
    w.submit("come on deck")
    assert h.agent.deck  # awake and on deck, he takes nothing back by it
    assert w.submit("I have the deck").kind == "agent.deck" and not h.agent.deck


def test_a_model_captain_asleep_below_with_the_deck_taken_back_gives_it_too():
    """Carried fault 623, by the road of `stand by, asleep below until called`."""
    w, h = _seated("go below", "I have the deck")
    assert not h.agent.deck
    assert w.needs.sleep_below(w.people.captain) == "; the deck is given to Mr Pearce"
    assert h.agent.deck


def _given(w) -> list[str]:
    return [e.text for e in w.log if "gives you the deck" in e.text or "have the deck" in e.text]


def test_the_turning_in_of_another_than_the_captain_gives_nobody_the_deck():
    w, h = _seated()
    for role in ("master", "second lieutenant"):
        him = next(p for p in w.people.people if p.role == role)
        him.where = "quarterdeck"
        assert w.needs.sleep_below(him) == "" and him.needs.asleep and him.where != "quarterdeck"
    assert not h.agent.deck and not _given(w)


def test_an_officer_who_has_the_deck_is_not_given_it_again_as_the_captain_turns_in():
    w, h = _seated("you have the deck")
    h.agent.notices.clear()
    was = (h.agent.deck, _given(w))
    _tired(w)
    e = w.submit("turn in")
    assert "the deck is given" not in e.text and e.text.startswith(
        "You turn in below, in the cabin."
    )
    assert (h.agent.deck, _given(w)) == was and not h.agent.notices


@pytest.mark.parametrize("deck", [True, False])
def test_the_captain_called_up_is_told_who_has_the_deck_and_how_to_take_it(deck):
    """Waking gives nothing back, as coming on deck does not; and it is said, once (the play
    reader, 1 January 2027: "You wake, on the quarterdeck", and no more)."""
    w, h = _seated()
    cap = _tired(w)
    assert w.submit("turn in").text.startswith("You turn in below")
    if not deck:
        h.hand_over("the captain's again")
    text = w.needs.wake(cap, None, "called", called=True)
    still = " Mr Pearce has the deck still; 'I have the deck' takes it."
    assert text == "You wake, on the quarterdeck." + still * deck
    assert h.agent.has_deck is deck
    if deck:
        assert "The captain has the deck" in w.submit("I have the deck").text
        assert not h.agent.has_deck


def test_with_nobody_seated_turning_in_says_what_it_said():
    w = world_at()
    _tired(w)
    assert w.submit("sleep").text.startswith("You turn in below, in the cabin. Your next order")


def test_a_model_captain_asleep_below_until_called_gives_the_deck_too():
    w, h, s, _give = test_knowledge._asks_and_is_answered("the player", False)
    _tired(w)
    assert not s.agent.has_deck
    tools.call(w, h.station.name, "stand_by", {"until": "asleep below until called"})
    lines = [e.text for e in w.log if "Turned in below" in e.text]
    assert lines and lines[-1].endswith("asleep until called; the deck is given to Mr Pearce.")
    assert s.agent.has_deck and w.people.captain.where == "cabin"


def test_the_captain_away_in_the_boat_leaves_the_deck_to_the_officer_who_has_the_command():
    """No going below: the command devolves as he leaves the ship, and the deck goes with it."""
    w, h = _seated("heave to")
    w.run(600)
    assert w.submit("go to the launch").kind == "person.aboard"
    w.run(3)
    assert w.people.captain.hull != w.players.id and h.agent.deck


def test_a_sleeping_officer_is_not_given_the_deck():
    w, h = _seated()
    w.stations.holder(OFFICER).needs.asleep = "turned in"
    text = "The captain went below to his cabin; Mr Pearce cannot take the deck, and nobody has it."
    assert w.submit("go below").text == text and not h.agent.deck


@pytest.mark.parametrize(
    ("first", "then"),
    [
        ("go below", "go to the gunroom"),
        ("go to the gunroom", "go below"),
        ("go to the gunroom", "go to the sick berth"),
    ],
)
def test_the_deck_taken_back_below_is_not_given_again_by_going_from_place_to_place(first, then):
    w, h = _seated(first)
    assert h.agent.deck
    w.submit("I have the deck")
    assert not h.agent.deck
    e = w.submit(then)
    assert e.kind != "order.rejected" and "given" not in e.text and not h.agent.deck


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


# -- 520: the captain's plain yes (the lead's ruling, narrowed on 1 January 2027) ----------------

YES = "The captain's yes is taken for leave to the officer of the watch to {}, this once."


@pytest.mark.parametrize("yes", ["Aye", "Aye, make it so", "Make it so, Mr Pearce", "Very well."])
@pytest.mark.parametrize(
    ("asked", "order"),
    [
        ("ask the captain may I steer north-east by east?", "steer north-east by east"),
        ("say to the captain with your leave, sir, I shall set the royals.", "set the royals"),
    ],
)
def test_truth_7_1154_a_plain_yes_is_leave_for_the_one_order_asked_and_once(yes, asked, order):
    """Truth 7-1154: a captain's plain yes is leave for the one order that the officer's last words
    to him ask leave for, once, and the log says which."""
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


@pytest.mark.parametrize(
    ("asked", "yes"),
    [
        # the nine that the reader of group A played, each leave on 45a25527 and none on the trunk
        ("ask the captain shall I call you before we tack ship?", "Yes"),
        ("ask the captain is it too dark to tack ship?", "Yes"),
        ("ask the captain is it dangerous to set the royals?", "Yes"),
        ("ask the captain must I wait to tack ship?", "Yes"),
        ("ask the captain do you mean to tack ship yourself, sir?", "Yes"),
        ("say to the captain it would be a mistake to tack ship", "Aye"),
        ("say to the captain the frigate is about to tack ship", "Very well"),
        ("say to the captain I have ordered the watch to take in the royals", "Very well"),
        ("say to the captain I should be sorry to cut away the mainmast", "Very well"),
        # a plan, a statement, a fact, another's asking, a leave that was
        ("say to the captain I propose to set the royals, sir.", "Very well"),
        ("say to the captain I shall tack ship", "Very well"),
        ("say to the captain if I may tack ship, we shall weather the point", "Very well"),
        ("ask the captain can we tack ship in this sea?", "Yes"),
        ("ask the captain can she tack ship?", "Yes"),
        ("ask the captain can I tack ship?", "Yes"),
        ("say to the captain Mr Harvey asks leave to tack ship", "Very well"),
        ("say to the captain permission to tack ship was refused me", "Very well"),
        # an asking for something else, or for more than a yes can settle
        ("ask the captain shall I ask the master to tack ship?", "Aye"),
        ("ask the captain may I know why we tack ship?", "Aye"),
        ("ask the captain shall I tack ship or stand on?", "Aye"),
        # the grammar takes any words for a name here, and each is one order to it
        ("ask the captain may I make the signal to chase or to tack?", "Aye"),
        ("ask the captain may I send the boat to the brig or the ship?", "Aye"),
        ("ask the captain may I shape a course for Brest or Ushant?", "Aye"),
        ("ask the captain may I send for the carpenter or his mate?", "Aye"),
        ("ask the captain may I tack ship when the brig is clear?", "Aye"),
        ("ask the captain if the wind heads us, may I tack ship?", "Aye"),
        ("ask the captain may I tack ship without calling you?", "Aye"),
        ("ask the captain may I tack ship? May I set the royals?", "Aye"),
    ],
)
def test_a_yes_to_what_asks_no_leave_for_the_order_is_none(asked, yes):
    w, h = _seated()
    assert w.submit(asked, actor=HIS).kind == "agent.told"
    w.submit(f"tell the officer {yes}")
    assert not _leaves(h)
    for order in ("tack ship", "set the royals", "take in the royals", "cut away the mainmast"):
        assert not _may(w, order)


@pytest.mark.parametrize(
    ("asked", "leave"),
    [
        ("ask the captain whether it is too dark to tack ship", False),
        ("ask the captain is it dangerous to tack ship?", False),
        ("ask the captain shall I call you before we tack ship?", False),
        ("ask the captain must I wait to tack ship?", False),
        ("ask the captain do you mean to tack ship yourself, sir?", False),
        ("ask the captain may I tack ship?", True),
    ],
)
@pytest.mark.parametrize("who", ["the player", "a model"])
def test_a_model_captains_answer_yes_is_read_as_the_word_is(asked, leave, who, monkeypatch):
    """The same by the other door: a model at the captain's station gives its `answer`."""
    monkeypatch.setattr(test_knowledge, "ASKED", asked)
    w, h, s, _give = test_knowledge._asks_and_is_answered(who, False)
    result = str(tools.call(w, h.station.name, "answer", {"text": "Yes"}))
    assert tools.told_order(w, s.station.name, "tack ship") is leave
    assert ("this once" in result) is leave, result


@pytest.mark.parametrize(
    ("speaker", "line"),
    [
        ("the carpenter", "May I tack ship, sir?"),
        ("the officer to another", "tell the master may I tack ship?"),
    ],
)
def test_a_yes_after_anothers_words_or_words_to_another_is_no_leave(speaker, line):
    w, h = _seated()
    if speaker == "the carpenter":
        w.world_order(f'say as the carpenter: "{line}"')
        assert "May I tack ship" in w.log[-2].text + w.log[-1].text
    else:
        w.submit(line, actor=HIS)
    w.submit("tell the officer Aye")
    assert not _leaves(h) and not _may(w, "tack ship")


@pytest.mark.parametrize(
    ("then", "ends"),
    [
        ("No, wait", True),
        ("wait", True),
        ("Not yet, Mr Pearce", True),
        ("No", True),
        ("Aye, but wait", True),
        ("do not do it", True),
        ("Never mind, Mr Pearce", True),
        ("do not set the topgallants", False),
        ("No need to call me", False),
        ("do not wait for me", False),
        ("A fine night", False),
    ],
)
def test_a_no_or_a_wait_after_his_yes_ends_the_leave_it_gave(then, ends):
    """The lead's ruling of 1 January 2027: only "belay that" or the order forbidden ended it."""
    w, h = _seated("tell the officer set the royals")
    w.submit("ask the captain may I tack ship?", actor=HIS)
    w.submit("tell the officer Aye")
    assert _may(w, "tack ship")
    text = w.submit(f"tell the officer {then}").text
    assert ("The captain's word to tack ship is taken back." in text) is ends
    assert _may(w, "tack ship") is not ends
    assert _may(w, "set the royals")  # a leave by name is not ended by it
    assert _leaves(h) == ["set the royals"] + ["tack ship"] * (not ends)


ASKS_TO_TACK = "ask the captain may I tack ship?"


@pytest.mark.parametrize(
    ("before", "why"),
    [
        (("say to the captain the frigate is about to tack ship",), "asked for none"),
        (("ask the captain is it too dark to tack ship?",), "asked for none"),
        (
            ("ask the captain may I tack ship or stand on?",),
            "asked for something else, or for more than a yes can settle",
        ),
        ((ASKS_TO_TACK, 301), "were said more than five minutes ago"),
        ((ASKS_TO_TACK, 8 * 3600), "were said more than five minutes ago"),
        ((ASKS_TO_TACK, "another"), "are not the last that were said"),
    ],
)
def test_a_yes_that_is_no_leave_is_said_to_be_none_to_both(before, why):
    """The lead's ruling of 1 January 2027: the two of them believed in it, and nothing was said."""
    w, h = _seated()
    for x in before:
        if x == "another":
            w.world_order('say as the carpenter: "The pumps suck, sir."')
        elif isinstance(x, int):
            w.run(x)
        else:
            w.submit(x, actor=HIS)
    h.agent.notices.clear()
    e = w.submit("tell the officer Very well")
    assert e.text.endswith(f"No leave is given by that: Mr Pearce's last words to you {why}.")
    told = f"gives you no leave to tack ship: your last words to the captain {why}."
    assert any(told in n and "'ask the captain may I tack ship?'" in n for n in h.agent.notices)
    assert not _leaves(h)


@pytest.mark.parametrize(
    "before",
    [
        (),
        ("say to the captain a fine evening, sir",),
        ("say to the captain the frigate is about to tack ship", 400),
        (ASKS_TO_TACK, 400, "another"),
    ],
)
def test_a_yes_to_nothing_of_the_ships_says_nothing_of_leave(before):
    w, h = _seated()
    for x in before:
        if x == "another":
            w.world_order('say as the carpenter: "The pumps suck, sir."')
        elif isinstance(x, int):
            w.run(x)
        else:
            w.submit(x, actor=HIS)
    assert "leave" not in w.submit("tell the officer Very well").text and not _leaves(h)


REPORTS = [
    "I am about to tack ship, sir",
    "I have ordered the watch to tack ship",
    "I shall tack ship at the turn of the glass",
]


@pytest.mark.parametrize("report", REPORTS)
@pytest.mark.parametrize(
    "has",
    [
        ("you have the deck", "you may work the ship"),
        ("you may tack ship",),
        ("tell the officer tack ship",),
    ],
)
def test_very_well_to_an_officer_who_may_do_it_already_says_nothing_of_leave(has, report):
    """The officer's reader, 1 January 2027: with the deck and the general authority the officer
    reported, the captain said "Very well", and both were told that no leave was given by it."""
    w, h = _seated(*has)
    w.submit(f"say to the captain {report}", actor=HIS)
    h.agent.notices.clear()
    stood = _leaves(h)
    e = w.submit("tell the officer Very well")
    assert "leave" not in e.text, e.text
    assert not [n for n in h.agent.notices if "leave" in n] and _leaves(h) == stood


@pytest.mark.parametrize("report", REPORTS)
@pytest.mark.parametrize(
    "has",
    [
        (),
        ("you have the deck",),
        ("you have the deck", "you may work the ship", "I have the deck"),
        ("you may set the royals",),
    ],
)
def test_very_well_to_an_officer_who_may_not_do_it_is_said_to_be_no_leave(has, report):
    """With neither; with the deck alone; with the general authority, which waits for the deck; and
    with leave for another thing: it is told to both, as before."""
    w, h = _seated(*has)
    w.submit(f"say to the captain {report}", actor=HIS)
    h.agent.notices.clear()
    e = w.submit("tell the officer Very well")
    assert e.text.endswith(
        "No leave is given by that: Mr Pearce's last words to you asked for none."
    )
    assert any("gives you no leave to tack ship" in n for n in h.agent.notices)


@pytest.mark.parametrize("has", [(), ("you have the deck", "you may work the ship")])
@pytest.mark.parametrize(
    "report",
    ["the wind is backing, sir", "a sail on the larboard bow, sir", "all is well on deck, sir"],
)
def test_very_well_to_a_report_that_names_no_order_says_nothing_of_leave(has, report):
    w, h = _seated(*has)
    w.submit(f"say to the captain {report}", actor=HIS)
    h.agent.notices.clear()
    assert "leave" not in w.submit("tell the officer Very well").text
    assert not [n for n in h.agent.notices if "leave" in n]


def test_an_asking_waits_five_minutes_for_its_yes():
    w, h = _seated()
    w.submit(ASKS_TO_TACK, actor=HIS)
    w.run(299)
    assert "this once" in w.submit("tell the officer Aye").text and _leaves(h) == ["tack ship"]


def test_the_asking_of_one_who_had_the_station_before_is_not_the_next_ones():
    w, h = _seated()
    w.submit(ASKS_TO_TACK, actor=HIS)
    h.stand_down("the session ended")
    h.door_act("reseat", "another", "mcp")
    text = w.submit("tell the officer Aye").text
    assert "were another's, who had the station before" in text and not _leaves(h)


def test_a_station_kept_for_a_model_whose_door_has_gone_is_not_given_the_deck(tmp_path):
    """And the replay, which has no door to ask, gives it to nobody either."""
    from freesail.agents import kept
    from freesail.api.session import ship_factory

    w, h = _seated()
    kept.keep(h, True)
    text = "The captain went below to his cabin; Mr Pearce cannot take the deck, and nobody has it."
    assert w.submit("go below").text == text and not h.agent.deck
    w.run(5)
    path = tmp_path / "gone.json"
    replay.save_to_file(w, path, checkpoint=False)
    copy, report = replay.load_report(path, ship_factory)
    assert report.how == "replay" and not copy.agents[OFFICER].agent.deck
    assert text in [e.text for e in copy.log]
    # its client is back: the deck is not given behind the captain's back, and is given by a word
    kept.keep(h, False)
    w.run(5)
    assert not h.agent.nobody_there and not h.agent.deck
    w.submit("come on deck")
    assert w.submit("go below").text.endswith("the deck is given to Mr Pearce.")


def test_a_yes_said_to_a_station_let_go_is_leave_for_nobody():
    """The officer asks, and is stood down before the answer. No word of the captain's comes to a
    station given up, so the rule is asked here itself."""
    from freesail.world import reports

    w, h = _seated()
    w.submit(ASKS_TO_TACK, actor=HIS)
    assert reports._he_was_asked(w.ship, h.agent, "Aye", None) == "tack ship"
    h.stand_down("the session ended")
    assert reports._he_was_asked(w.ship, h.agent, "Aye", None) == ""
    assert "this once" not in w.submit("tell the officer Aye").text and not _leaves(h)


def test_a_yes_said_to_a_station_kept_for_its_model_is_leave_for_that_model():
    """Its door has gone and its station is held for it (package 152): it asked, and it reads the
    answer when it is back."""
    from freesail.agents import kept

    w, h = _seated()
    w.submit(ASKS_TO_TACK, actor=HIS)
    kept.keep(h, True)
    w.run(5)
    assert h.agent.nobody_there
    assert "this once" in w.submit("tell the officer Aye").text and _leaves(h) == ["tack ship"]
    kept.keep(h, False)
    w.run(5)
    assert _may(w, "tack ship")


def test_an_older_saves_leave_to_send_for_him_is_leave_for_nobody():
    """Kept by an older build that took "him" for anybody, and opened by the checkpoint."""
    for grant in (None, Grant("send for", "him")):
        w, h = _seated()
        h.agent.leaves = [(0, "send for him", (), "", grant)]
        h.agent.bidden, h.agent.heard_upto = ["you may send for him"], 1
        for order in ("send for Mr Harvey", "send for Mr Ward"):
            assert not _may(w, order) and "may not send for" in tools.judge(w, OFFICER, order)[1]


@pytest.mark.parametrize(
    ("asking", "order"),
    [
        ("may I tack ship?", "tack ship"),
        ("I should like to tack ship", "tack ship"),
        ("may we tack ship, sir?", "tack ship"),
        ("might I tack ship?", "tack ship"),
        ("should I tack ship?", "tack ship"),
        ("whether I should tack ship", "tack ship"),
        ("Sir, shall I tack ship now?", "tack ship"),
        ("permission to tack ship, sir?", "tack ship"),
        ("for leave to tack ship", "tack ship"),
        ("I beg your leave to tack ship", "tack ship"),
        ("have I your leave to tack ship?", "tack ship"),
        ("if I may tack ship", "tack ship"),
        ("whether I may tack ship", "tack ship"),
        ("whether to tack ship", "tack ship"),
        ("with your leave I shall tack ship", "tack ship"),
        ("I shall tack ship, with your leave", "tack ship"),
        ("the wind is freeing, sir, may I set the royals?", "set the royals"),
        ("the wind is freeing. May I set the royals, as she is stiff enough?", "set the royals"),
        ("shall I take in the royals at once?", "take in the royals"),
        ("may I make the signal No. 16?", "make the signal No. 16"),
        ("may I send the boat to the brig?", "send the boat to the brig"),
    ],
)
def test_a_yes_to_an_asking_for_leave_is_leave_however_it_is_asked(asking, order):
    w, h = _seated()
    w.submit(f"ask the captain {asking}", actor=HIS)
    assert "this once" in w.submit("tell the officer Yes").text
    assert len(_leaves(h)) == 1 and _may(w, order)


def test_the_captain_takes_his_yes_back_in_the_next_breath():
    w, _h = _seated()
    w.submit("ask the captain may I tack ship?", actor=HIS)
    w.submit("tell the officer aye")
    assert _may(w, "tack ship")
    assert "taken back" in w.submit("tell the officer belay that").text
    assert not _may(w, "tack ship")


@pytest.mark.parametrize("below", ["go below", "sleep"])
@pytest.mark.parametrize("checkpoint", [True, False])
def test_a_yes_and_a_deck_given_below_are_the_same_in_a_game_saved_and_opened(
    checkpoint, below, tmp_path
):
    from freesail.api.session import ship_factory

    w = world_at()
    asks = [
        reply("", call("submit_order", text="ask the captain may I steer west?")),
        reply("", call("stand_by", until="a glass")),
    ]
    _officer_seated(w, asks)
    w.run(5)
    assert YES.format("steer west") in w.submit("tell the officer aye").text
    if below == "sleep":
        _tired(w)  # kept in the save with the order, for the replay of it
    assert w.submit(below).kind != "order.rejected"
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
