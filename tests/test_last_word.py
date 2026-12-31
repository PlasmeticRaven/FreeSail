"""The last word at the owner's exit (the owner, 30 December 2026: "we should have a feature that
automatically offers every station the opportunity to journal when the game is closed and their
station auto-stood-down, as I cannot reasonably reach every station in every game"): each station
held through the bridge is told of the exit in the owner's words, by the call it holds, and may
write in its journal; nothing else of it is touched. No real client and no model."""

from __future__ import annotations

import signal
import threading
import time
from types import SimpleNamespace
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from test_kept_seat import Seated  # noqa: E402

from freesail.agents import remote  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.ui import server as S  # noqa: E402

UNTIL = {"until": "eight bells"}
NOTE = "The brig to leeward is the Fly; I meant to close her at daylight."


@pytest.fixture
def s(tmp_path):
    return Seated(tmp_path)


class Held:
    """A call of the model's, held open by the bridge in a thread of its own."""

    def __init__(self, bridge: Any, name: str = "stand_by", args: dict[str, Any] = UNTIL):
        self.got: list[str] = []
        self._t = threading.Thread(target=lambda: self.got.append(bridge.serve(name, args)))
        self._t.start()

    def answer(self, within: float = 10.0) -> str:
        self._t.join(within)
        assert self.got, "the call was held on"
        return self.got[0]


def test_a_station_standing_by_is_told_writes_and_is_left_as_it_was(s):
    s.b.wait = 30.0
    before = s.as_it_is()
    held = Held(s.b)
    time.sleep(0.3)
    assert not held.got  # nothing opens its turn
    assert s.desk.ask_last_word() == 1
    told = held.answer()
    assert told.startswith(remote.LAST_WORD_WORDS) and remote.LAST_WORD_HOW in told
    assert s.as_it_is()[:3] == before[:3]  # the deck, the stand-by's words, the seating
    assert s.desk.last_words_awaited() == ["the officer of the watch"]
    s.b.serve("journal", {"note": NOTE})
    assert NOTE in s.h.journal.entries[-1].text
    after = s.as_it_is()
    assert after[:3] == before[:3] and after[-1] == before[-1]  # and nothing in the log
    assert remote.LAST_WORD_DONE in Held(s.b).answer()
    assert s.desk.last_words_awaited() == []
    # the save has the note, and a replay of it too
    again = replay.replay(s.g.world.save(), ship_factory)
    assert NOTE in again.agents["officer of the watch"].journal.entries[-1].text


def test_one_whose_turn_is_open_is_told_as_it_hands_the_floor_back(s):
    s.b.serve("say", {"text": "A word."})
    assert not s.h.agent.standing_by
    s.b.wait = 30.0
    assert s.desk.ask_last_word() == 1
    assert remote.LAST_WORD_WORDS in Held(s.b).answer()
    assert s.h.agent.standing_by


def test_the_wait_ends_as_the_last_comes_back_or_leaves_or_the_owner_will_not_wait(s, capsys):
    s.b.wait = 30.0
    driver, t0 = s.g.driver, time.monotonic()

    def model() -> None:
        for _ in range(2):  # told; then back with nothing to write
            s.b.serve("stand_by", UNTIL)

    t = threading.Thread(target=model)
    t.start()
    S.last_words(driver)
    t.join(10)
    assert time.monotonic() - t0 < 15 and not driver.running
    said = capsys.readouterr().out
    assert "1 station is told" in said and "every station has had its last word" in said
    # stood down as it was, and the game saved with all it wrote
    assert s.h.agent.released and s.seat.saves


def test_the_owner_who_will_not_wait_is_not_kept(s, capsys):
    hurry = threading.Event()
    hurry.set()
    t0 = time.monotonic()
    S.last_words(s.g.driver, hurry)
    assert time.monotonic() - t0 < 2
    assert "without a last word from the officer of the watch" in capsys.readouterr().out


def test_a_station_whose_door_has_gone_or_that_was_released_is_not_waited_for(s):
    s.b.close()
    assert s.desk.ask_last_word() == 0
    t0 = time.monotonic()
    S.last_words(s.g.driver)
    assert time.monotonic() - t0 < 1


def test_the_first_ctrl_c_gives_the_last_word_and_the_second_ends_at_once(monkeypatch):
    import uvicorn

    ended: list[int] = []

    def handle(server: Any, sig: int, frame: Any) -> None:
        ended.append(sig)
        server.should_exit = True

    monkeypatch.setattr(uvicorn.Server, "handle_exit", handle)
    going = threading.Event()

    def words(driver: Any, hurry: threading.Event) -> None:
        going.set()
        assert hurry.wait(10)

    monkeypatch.setattr(S, "last_words", words)
    app = SimpleNamespace(state=SimpleNamespace(driver=object()))
    server = SimpleNamespace(should_exit=False)
    with S._last_words_first(app):
        uvicorn.Server.handle_exit(server, signal.SIGINT, None)
        assert going.wait(5) and not ended and not server.should_exit
        uvicorn.Server.handle_exit(server, signal.SIGINT, None)
        assert ended == [signal.SIGINT] and server.should_exit
        time.sleep(0.5)
        assert ended == [signal.SIGINT]  # and not a second time, which would force it
    assert uvicorn.Server.handle_exit is handle
