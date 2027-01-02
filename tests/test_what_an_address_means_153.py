"""Package 153, group C: what a typed address means (carried faults 536, 540 and 543, and the
signal book's part of 494, met in the owner's two long games of December 2026)."""

from __future__ import annotations

import re

import pytest

from freesail.orders import signals
from tests.test_knowledge import world_at
from tests.test_who_hears_153 import _ships


@pytest.fixture(scope="module")
def seas():
    """The frigate, the brig X two cables off her, and the sloop Archer beside them."""
    w, _x = _ships()
    e = w.world_order(
        'ship: a brig-sloop "Archer" of Britain at 49 30.3 N 5 30 W, bound for Falmouth', "t"
    )
    assert e.data["result"] == "done", e.text
    w.run(61)
    return w


def _hail(w, text: str):
    """(the ship's words, what is said to her) where the line hails a ship; None where not."""
    m = signals._HAIL.match(text) or signals._SAY_TO.match(text)
    return signals.hail_parts(w.ship, m) if m is not None else None


# -- 536: a word to a person is no hail ---------------------------------------------------------


@pytest.mark.parametrize(
    "line",
    [
        "say to Mr Chambers Then pass the word to him, damn it all, we have not time for this.",
        "say to Mr Kemp the lugger is three miles off: look out",
        "Say to Mr Harvey Shy is not the word I would use to describe him, no!",
        "say to the carpenter there is a hole in the boat, mend it",
        "say to the first lieutenant keep off the ship, she is afoul of us",
        "say to the master: the brig has tacked",
    ],
)
def test_truth_7_1164_a_word_that_begins_with_a_person_aboard_is_said_to_that_person(seas, line):
    """Truth 7-1164: whatever sail's word stands before its first comma."""
    assert _hail(seas, line) is None
    assert "Nothing in sight answers" not in seas.submit(line).text


@pytest.mark.parametrize(
    ("line", "ship", "said"),
    [
        ("say to the brig, heave to", "the brig", "heave to"),
        ("hail the brig: what ship is that?", "the brig", "what ship is that?"),
        ("hail the merchant brig: ho there", "the merchant brig", "ho there"),
        ("hail the brig we have seen a boat, take care", "the brig", "we have seen a boat, take"),
        ("Hail her Pilot cutter, we have no need", "her", "Pilot cutter, we have no need"),
        ("say to her: heave to", "her", "heave to"),
        ("hail the ship of the line: what news", "the ship of the line", "what news"),
        ("hail archer: what news?", "archer", "what news?"),
        ("hail Archer: what news?", "Archer", "what news?"),
        ("Hail archer what news", "archer", "what news"),
        ("say to archer, keep your station", "archer", "keep your station"),
    ],
)
def test_truth_7_1165_a_ship_is_hailed_by_what_names_her_in_any_letters(seas, line, ship, said):
    """Truth 7-1165: and what is said to her begins where her name ends."""
    found = _hail(seas, line)
    assert found is not None and found[0] == ship and found[1].startswith(said), found


@pytest.mark.parametrize(
    "line", ["hail sail ho", "hail land ho: two points on the bow", "hail nobody: what news"]
)
def test_the_lookouts_hail_stays_the_lookouts(seas, line):
    assert _hail(seas, line) is None


# -- 540: which letter ----------------------------------------------------------------------------

LETTERS = (
    "a sealed letter from the Prince of the Peace to the captain",
    "a sealed letter from Mr Weston to the captain",
    "a sealed letter to the French admiral at Rochefort",
    "a letter from Mr Arteche to the captain",
    "a letter from the agent to the captain",
    "a letter from Mr Fox to the captain",
    "a grey wool blanket",
)


@pytest.fixture
def cabin():
    w = world_at()
    for name in LETTERS:
        e = w.world_order(f"aboard: {name}, on the cabin table", "t")
        assert e.data["result"] == "done", e.text
    w.submit("go below")
    return w


@pytest.mark.parametrize("which", ["6th letter", "sixth letter", "letter No. 6"])
def test_truth_7_1166_a_letter_is_named_by_its_number_as_far_as_the_list_goes(cabin, which):
    """Truth 7-1166: the refusal numbers every letter, and each number is read."""
    said = cabin.submit("read the letter")
    assert said.kind == "order.rejected" and "the sixth, a letter from Mr Fox" in said.text
    e = cabin.submit(f"take the {which}")
    assert e.kind == "free.line" and "the letter from Mr Fox to the captain is in" in e.text
    assert cabin.submit("take the 9th letter").kind == "order.rejected"


@pytest.mark.parametrize(
    ("words", "thing"),
    [
        ("letter from the prince of the peace", "from the Prince of the Peace"),
        ("letter from Mr Weston", "from Mr Weston"),
        ("sealed letter to the french admiral", "to the French admiral at Rochefort"),
        ("gray wool blanket", "grey wool blanket"),
    ],
)
def test_a_thing_is_found_by_the_words_the_refusal_lists_it_by(cabin, words, thing):
    e = cabin.submit(f"take the {words}")
    assert e.kind == "free.line" and f"{thing}" in e.text and "keeping" in e.text


# -- 494: the signal book's nearest ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("said", "near"),
    [
        ("land ho", "No. 11, 'land in sight'"),
        ("landfall", "No. 11, 'land in sight'"),
        ("the strange sail is friendly", "No. 4, 'the strange sail is a friend'"),
        ("the last signal not understood", "No. 116, 'the signal is not understood'"),
        ("regain your station", "No. 48, 'keep your station'"),
    ],
)
def test_truth_7_1167_a_signal_the_book_has_not_got_is_answered_with_its_nearest(said, near):
    """Truth 7-1167: the refusal names the book's nearest meanings with their numbers."""
    w = world_at()
    e = w.submit(f"make the signal {said}")
    assert e.kind == "order.rejected" and f"The nearest in it: {near}" in e.text, e.text


@pytest.mark.parametrize(
    ("said", "meaning"),
    [
        ("land ho", "land in sight"),
        ("the strange sail is friendly", "the strange sail is a friend"),
    ],
)
def test_the_number_offered_makes_the_signal_it_is_offered_for(said, meaning):
    """A commodore's "No. 11" is the convoy's order to anchor: the advice gave that number for
    "land in sight". With a convoy it is offered by its meaning alone."""
    w = world_at()
    alone = w.submit(f"make the signal {said}").text
    assert f", '{meaning}'" in alone and "or the number" in alone
    put = 'ship: a merchant brig "X" of Britain at 49 50 N 5 30 W, bound for Falmouth'
    assert w.world_order(put, "t").data["result"] == "done"
    told = 'squadron: "the trade" of Britain under us with the X, bound for Falmouth'
    e = w.world_order(told, "t")
    assert e.data["result"] == "done", e.text
    with_her = w.submit(f"make the signal {said}").text
    assert f"The nearest in it: '{meaning}'" in with_her, with_her
    for offered in re.findall(r"No\. (\d+), '([^']+)'", with_her):
        entry, _ = signals._in_the_book(w, f"No. {offered[0]}", "numerary")
        assert entry.meaning.lower() == offered[1].lower()


def test_a_signal_near_to_nothing_is_answered_with_the_books_examples():
    e = world_at().submit("make the signal xyzzy")
    assert e.kind == "order.rejected" and "say one of the book's meanings" in e.text
