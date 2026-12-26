"""What the game learns of how long a client lets a call be held (package 152, step 2;
`freesail/agents/holds.py`): which cuts are believed, and which holds were cut at all."""

from __future__ import annotations

import pytest

from freesail.agents.holds import Cuts, Hold, held_under

DOOR = ("watcher", "a model", "a client")


def learned(*cuts: tuple[float, ...]) -> float | None:
    c = Cuts()
    for cut in cuts:
        c.saw(DOOR, *cut)
    return c.limit(DOOR)


@pytest.mark.parametrize("cut", [60.3, 179.0, 180.0, 181.4, 240.0, 3600.9])
def test_a_cut_at_a_whole_half_minute_is_a_limit_at_once(cut):
    assert learned((cut,)) == round(cut / 30) * 30


@pytest.mark.parametrize("cut", [37.0, 193.0, 433.0])
def test_a_cut_at_any_other_moment_is_believed_when_a_second_agrees(cut):
    """One is a person pressing stop, and shortens nothing for the programs after."""
    assert learned((cut,)) is None
    assert learned((cut,), (cut + 40,)) is None
    assert learned((cut,), (cut + 40,), (cut + 1,)) == cut


def test_the_shortest_limit_seen_holds_and_none_too_short_to_hold_under():
    assert learned((240.0,), (60.0,), (180.0,)) == 60
    assert learned((0.2,), (12.0,), (12.0,)) is None
    assert held_under(180) == 170 and held_under(20) == 15


def test_a_cut_known_only_between_two_moments():
    assert learned((178.0, 180.5)) == 180
    assert learned((192.0, 194.0)) is None
    assert learned((192.0, 194.0), (193.5, 195.5)) == 192


def test_one_doors_client_teaches_nothing_of_anothers():
    c = Cuts()
    c.saw(DOOR, 180.0)
    assert c.limit(("captain", *DOOR[1:])) is None


def test_a_hold_is_unfinished_only_where_it_was_cut():
    def held(meant: float, last: float) -> Hold:
        h = Hold(meant)
        h.polling(100.0, 2.0)
        h.polling(100.0 + last, 2.0)
        return h

    assert Hold(600).unfinished() is None  # never polled: the turn came with the reply
    assert held(600, 178).unfinished() == (178, 180)
    assert held(50, 49.8).unfinished() is None  # its own end
    brought = held(600, 178)
    brought.answered(279.0, ends=True)
    assert brought.unfinished() is None
    c = Cuts()
    cut = held(600, 179)
    c.ended(DOOR, cut)
    c.ended(DOOR, cut)  # counted once
    assert c.limit(DOOR) == 180 and cut.over
