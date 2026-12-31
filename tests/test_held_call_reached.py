"""What ends a stand-by while it is one held call (fault 506; the lead's nudges 835 and 840). The
owner's mend of 26 December 2026 keeps a command-line client's calls direct, so that a stand-by is
one call held until its event, with no turn of the model's between: whatever must reach the
station has to end the call itself.

Each thing is done only when the bridge is seen inside the held wait (it has asked the game once,
found nothing and asked again), and the call has not returned: a stand-by made after the thing
would be answered at once with the same words, and show nothing (package 148's builder, who
planted it). And each is shown the other way: with the wait made deaf the same thing is done and
the call is held on. No real client and no model: whether a client gives the game's tools its
direct calls is not here. Nor is another game
begun under it: the harbour closes the sessions it started, which is the standing down here; the
call of any other door is held to its own limit."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from test_kept_seat import Seated  # noqa: E402

from freesail.agents import remote  # noqa: E402
from freesail.core.events import Severity  # noqa: E402

UNTIL = {"until": "eight bells"}


class Held:
    """An officer standing by in one call, and the bridge seen to be waiting in it."""

    def __init__(self, tmp_path: Any):
        self.s = Seated(tmp_path)
        self.b, self.g, self.h = self.s.b, self.s.g, self.s.h
        self.b.wait = 60.0
        self.got: list[str] = []
        self.deaf = self.let_go = False
        self.waiting = threading.Event()
        self._polls, self._quiet = 0, {}
        self._turns = self.b.game.turns
        self.b.game.turns = self._asked
        self._call = threading.Thread(
            target=lambda: self.got.append(self.b.serve("stand_by", UNTIL)), daemon=True
        )
        self._call.start()
        assert self.waiting.wait(20), "the bridge never came to wait"
        assert not self.got

    def _asked(self, wait: float = 0.0) -> dict[str, Any]:
        """The bridge's asking for the next turn; the second with a wait in it is made only by
        one that found nothing at the first, and holds the call."""
        if wait > 0:
            self._polls += 1
            if self._polls == 2:
                self.waiting.set()
        try:
            answer = self._turns(wait=wait)
        except Exception:
            if not self.deaf:
                raise
            answer = None
        if wait <= 0:
            return answer
        if self.let_go:
            return {**self._quiet, "released": True, "words": "let go by the test"}
        if self.deaf:
            time.sleep(0.05)  # what came is not told, that of an asking on its way neither
            return self._quiet
        if not self.waiting.is_set():
            self._quiet = answer
        return answer

    def ended(self, within: float) -> bool:
        self._call.join(within)
        return bool(self.got)


def a_word_said(x: Held, _patch: Any) -> None:
    assert x.g.world.submit("say to the officer Is all well?").kind == "agent.told"
    x.g.driver.tick(1)


def an_urgent_event(x: Held, _patch: Any) -> None:
    x.g.world.record(Severity.URGENT, "lookout.sighting", "Breakers right ahead!")
    x.g.driver.tick(1)


def stood_down(x: Held, _patch: Any) -> None:
    x.g.world.submit("stand down the officer of the watch")
    assert x.h.agent.released


def a_way_out(x: Held, _patch: Any) -> None:
    """Sent beside the held call by a second caller. A client whose one call is held gives its
    model no turn to send it in: that model may leave as its call ends."""
    assert x.b.serve("opt_out", {"reason": "enough for today"})
    assert x.h.agent.released


def the_clock_stopped(x: Held, patch: Any) -> None:
    """By a fault in the game (`core.fault`)."""

    def broken(*_a: Any, **_k: Any) -> Any:
        raise RuntimeError("planted")

    with patch.context() as m:
        m.setattr(x.g.world.ship, "step", broken)
        x.g.driver.tick(1)
    assert x.g.world.fault is not None


# what is done, and words of the answer the held call then returns with
THINGS: dict[str, tuple[Callable[[Held, Any], None], str]] = {
    "a word said": (a_word_said, "Is all well?"),
    "an urgent event": (an_urgent_event, "Breakers right ahead!"),
    "stood down from outside": (stood_down, "stood down"),
    "a way out beside it": (a_way_out, "released"),
    "the clock stopped by a fault": (the_clock_stopped, "clock"),
}


@pytest.mark.parametrize("thing", THINGS)
def test_it_ends_the_call_that_is_held(thing, tmp_path, monkeypatch):
    done, words = THINGS[thing]
    x = Held(tmp_path)
    done(x, monkeypatch)
    assert x.ended(15), "the call was held on"
    assert words in x.got[0], x.got[0][:600]
    opens = thing in ("a word said", "an urgent event")
    assert x.got[0].startswith("Your turn is open") == opens


@pytest.mark.parametrize("thing", THINGS)
def test_and_nothing_but_the_held_wait_brings_it(thing, tmp_path, monkeypatch):
    """The same done with the wait deaf to the game: the call is held on, so that what ends it
    above is what the wait heard."""
    x = Held(tmp_path)
    x.deaf = True
    THINGS[thing][0](x, monkeypatch)
    assert not x.ended(1.5), x.got
    x.let_go = True
    assert x.ended(15)


def test_the_owners_last_word_ends_it_where_the_game_has_one(tmp_path):
    """With the last word at the owner's exit (`Desk.ask_last_word`) in the game."""
    if not hasattr(remote.Desk, "ask_last_word"):
        pytest.skip("this tree has no last word yet")
    x = Held(tmp_path)
    assert x.g.driver.desk.ask_last_word() == 1
    assert x.ended(15) and x.got[0].startswith(remote.LAST_WORD_WORDS)
