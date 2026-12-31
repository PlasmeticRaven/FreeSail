"""Truth 7-1131, carried fault 437: a signal made to a consort who is asleep. She has a crew, and
her far brain reads for her till she wakes; she was taken for a ship awake, her captain's name was
asked of the brain, who has none, and the clock stopped for good."""

from __future__ import annotations

import json
from typing import Any

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from freesail.world import crews as K
from tests.test_between_hulls import _brig_alongside
from tests.test_crews import hove_to_world

MORE_CLOSELY = "Engage the enemy more closely: the range halved by signal."
RELEASED = "she proceeds on her own."


def _signalled(asleep: bool) -> tuple[World, Any, Any]:
    """The X under our orders and on her way, a crew in her, asleep or awake; and a signal."""
    w = hove_to_world()
    if asleep:
        K.set_crewed(w, {"cap": 0})  # nobody is woken: a scenario's word, or a driver's
    for words in (
        'ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth',
        'ship "X": intent bound for Falmouth',
        'ship "X": under the orders of the ship',
    ):
        assert w.world_order(words).data["result"] == "done"
    w.run(61)
    vessel, x = K.ship_opened(w, "X")  # as a door does, to seat a station in her
    w.run(540)
    assert vessel.crew is x and x.shape == ("far" if asleep else "full")
    assert w.submit("make the signal: engage the enemy more closely").kind != "order.rejected"
    w.run(300)
    return w, vessel, x


def _in_her_story(vessel: Any, words: str) -> list[str]:
    return [t for _tick, t in vessel.story if words in t]


def _in_her_log(hull: Any, words: str) -> list[str]:
    return [e.text for e in hull.log.all() if e.kind == "captain.signal" and words in e.text]


def test_truth_7_1131_a_sleeping_consort_is_signalled_and_the_clock_goes_on():
    w, vessel, x = _signalled(asleep=True)
    assert w.fault is None and x.shape == "far"
    assert _in_her_story(vessel, MORE_CLOSELY) and not _in_her_log(x, MORE_CLOSELY)
    assert vessel.brain._business.get("closer") is True  # and it is obeyed
    # the game goes on, and is the same given again
    w.run(60)
    data = json.loads(json.dumps(w.save()))
    again = replay.replay(data, ship_factory)
    assert again.log.digest() == w.log.digest()
    assert again.vessels.find("X").story == vessel.story


def test_truth_7_1131_one_awake_says_it_in_her_log_as_she_did():
    _w, vessel, x = _signalled(asleep=False)
    (said, *_rest) = _in_her_log(x, MORE_CLOSELY)
    assert said.startswith(f"{x.captain.name}: ")
    assert not _in_her_story(vessel, MORE_CLOSELY)


@pytest.mark.parametrize("crewed", [True, False], ids=["asleep", "never crewed"])
def test_truth_7_1131_a_sleepers_words_go_where_a_crewless_ships_do(crewed):
    """Whatever she says of a signal: here let go from our orders by one."""
    from freesail.world import signalling

    w, vessel, x = _brig_alongside('ship "X": intent bound for Falmouth')
    K.demote(w, vessel)
    assert x.shape == "far"
    if not crewed:
        vessel.crew = None
    signalling._say(vessel.brain, w.clock.tick, f"Released: {RELEASED}")
    assert _in_her_story(vessel, RELEASED) == [f"Released: {RELEASED}"]
