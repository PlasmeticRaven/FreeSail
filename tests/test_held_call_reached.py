"""What reaches a station while its stand-by is one held call (fault 506; the lead's nudge 835).
The owner's mend of 26 December 2026 keeps a command-line client's calls direct, so that a
stand-by is one call held until its event, with no turn of the model's between: whatever must
reach the station has to end the call itself. A word said to it, an urgent event, and its
standing down from outside each do. No real client and no model."""

from __future__ import annotations

import threading
import time
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from test_kept_seat import Seated  # noqa: E402

from freesail.core.events import Severity  # noqa: E402

LONG = {"until": "eight bells"}


@pytest.fixture
def held(tmp_path):
    """An officer standing by in one call, held for as long as the bridge will."""
    s = Seated(tmp_path)
    s.b.wait = 60.0
    s.got = []
    s.call = threading.Thread(target=lambda: s.got.append(s.b.serve("stand_by", LONG)))
    s.call.start()
    time.sleep(0.4)
    assert not s.got, "nothing has happened, and the call is held"
    yield s
    s.b.close()
    s.call.join(10)


def _reached(s: Any) -> str:
    s.call.join(10)
    assert s.got, "the call was held on, and the station not reached"
    return s.got[0]


def test_a_word_said_to_the_station_ends_the_held_call(held):
    assert held.g.world.submit("say to the officer Is all well?").kind == "agent.told"
    held.g.driver.tick(1)
    answer = _reached(held)
    assert answer.startswith("Your turn is open") and "Is all well?" in answer


def test_an_urgent_event_ends_the_held_call_whatever_it_was_for(held):
    held.g.world.record(Severity.URGENT, "lookout.sighting", "Breakers right ahead!")
    held.g.driver.tick(1)
    answer = _reached(held)
    assert answer.startswith("Your turn is open") and "Breakers right ahead!" in answer


def test_a_standing_down_from_outside_ends_the_held_call_and_the_seat(held):
    held.g.world.submit("stand down the officer of the watch")
    answer = _reached(held)
    assert held.h.agent.released
    assert "Your turn is open" not in answer and "stood down" in answer.lower()


def test_the_model_may_leave_at_its_next_word_and_beside_the_held_call(held):
    """The brief's promise, that it may leave at any decision: a way out sent beside the held call
    waits for nothing, and ends it."""
    left = held.b.serve("opt_out", {"reason": "enough for today"})
    assert held.h.agent.released and left
    assert "Your turn is open" not in _reached(held)
