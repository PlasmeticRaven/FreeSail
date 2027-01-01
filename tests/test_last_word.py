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

from own_page import DoorClient  # noqa: E402
from test_harbour import Port  # noqa: E402
from test_kept_seat import WEIGHTS, Seated, read_whole  # noqa: E402

from freesail.agents import consent, remote  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.remote import GameClient  # noqa: E402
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
    driver.go()
    assert driver.running
    S.last_words(driver)
    t.join(10)
    assert time.monotonic() - t0 < 15 and not driver.running  # the clock held meanwhile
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


def test_a_paused_station_is_passed_over(s):
    """As yet (carried fault 552)."""
    s.h.pause("the owner is asked")
    assert s.h.agent.paused
    assert s.desk.ask_last_word() == 0 and not s.seat.last_word


def test_seated_again_he_was_stood_down_by_the_owner_and_did_not_go_himself(s):
    hurry = threading.Event()
    hurry.set()
    S.last_words(s.g.driver, hurry)
    # (the line of every closing of the game since the join with package 152, which its model's
    # next seating reads; until then "was stood down by the owner: the game was ended.")
    words = "the game was closed."
    line = [e.text for e in s.g.world.log][-1]
    assert line == "The game was closed with the officer of the watch at the station."
    b, brief = s.program()
    read_whole(b, brief)
    assert not s.h.agent.released
    seated = next(e for e in reversed(list(s.g.world.log)) if e.kind == "agent.stationed")
    assert f"the second seating; {words}" in seated.text
    assert s.h.journal.entries[-1].text == f"Seated again, the second seating; {words}"


# -- ended at the harbour ----------------------------------------------------------------------


def _model(bridge: Any) -> threading.Thread:
    """One who stands by, writes a note when told of the exit, and stands by again."""

    def run() -> None:
        for _ in range(6):
            came = bridge.serve("stand_by", UNTIL)
            if remote.LAST_WORD_WORDS in came:
                bridge.serve("journal", {"note": NOTE})
            elif not came.startswith("Your turn is open"):
                return

    t = threading.Thread(target=run, daemon=True)
    t.start()
    return t


def _standing_by(port: Any) -> None:
    """Until the officer stands by: his closing of his turn is a line in the log, written by his
    own call and not by the test's thread, and he has nothing to write after it."""
    officer = port.driver.world.agents["officer of the watch"].agent
    until = time.monotonic() + 20
    while not officer.standing_by:
        assert time.monotonic() < until, "the officer never stood by"
        time.sleep(0.02)


@pytest.mark.parametrize("ends", ["saved", "not saved and to be lost"])
def test_the_harbour_ends_the_game_at_the_first_asking_and_names_the_last_words_save(
    tmp_path, ends
):
    """The two readers' must (31 December 2026): the player saved, then ended the game at the
    harbour; the stations were stood down, and the lines of it in the log were "what has passed
    since": the ending was refused, with the game in play and its officer gone."""
    port = Port(tmp_path)
    consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        port.records
    )
    http = DoorClient(port.app)
    begun = http.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"})
    assert begun.status_code == 200, begun.text
    port.driver.hold()
    client = GameClient("http://localhost:8000", "officer", http=http)
    b = M.Bridge(client, WEIGHTS, wait=30.0, slice_s=0.05, tell_owner=lambda text: None)
    read_whole(b, b.serve("state", {}))
    model = _model(b)
    _standing_by(port)
    port.driver.tick(60)
    _standing_by(port)  # again, had anything of that minute opened its turn
    if ends == "saved":
        port.driver.save("mine")
        assert not port.driver.unsaved()
    else:
        assert port.driver.unsaved()
        refused = http.post("/api/harbour/end", json={})
        assert refused.status_code == 409  # asked first, and nobody told or stood down
        (seat,) = port.driver.desk.seats.values()
        assert not seat.released and not seat.last_word
    ended = http.post("/api/harbour/end", json={"lose_unsaved": ends != "saved"})
    assert ended.status_code == 200, ended.text
    assert not port.harbour.started
    model.join(10)
    first, named = ended.json()["lines"]
    assert first == "The game is ended." and "among your saves" in named
    (kept,) = [p for p in (tmp_path / "saves").glob("*.json") if p.stem != "mine"]
    assert kept.stem in named and NOTE in kept.read_text(encoding="utf-8")


def _officer_at(tmp_path: Any) -> tuple[Any, Any, Any]:
    """A game begun at the harbour with its clock held, and an officer through the bridge."""
    port = Port(tmp_path)
    consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        port.records
    )
    http = DoorClient(port.app)
    begun = http.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"})
    assert begun.status_code == 200, begun.text
    port.driver.hold()
    client = GameClient("http://localhost:8000", "officer", http=http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    read_whole(b, b.serve("state", {}))
    b.serve("stand_by", UNTIL)
    port.driver.tick(60)
    return port, http, b


def test_a_station_that_ends_its_turn_after_the_save_is_no_play_not_saved(tmp_path, monkeypatch):
    """The clock held, the game saved, and the officer then says a word and stands by again: a
    line or two in the log of the same second, for which the ending was refused. His word is in
    the save his standing down leaves."""
    monkeypatch.setattr(S, "LAST_WORDS_WAIT_S", 1.0)
    port, http, b = _officer_at(tmp_path)
    port.driver.save("mine")
    n = len(port.driver.world.log)
    b.serve("say", {"text": NOTE})
    b.serve("stand_by", UNTIL)
    came = {e.kind for e in list(port.driver.world.log)[n:]}
    assert came and came <= S.NOT_PLAYED
    ended = http.post("/api/harbour/end", json={})
    assert ended.status_code == 200, ended.text
    (kept,) = [p for p in (tmp_path / "saves").glob("*.json") if p.stem != "mine"]
    assert NOTE in kept.read_text(encoding="utf-8")


def test_another_game_begun_over_his_word_is_asked_about(tmp_path):
    """There no station is asked and nothing is saved: a word he said after the save would be in
    no file (the officer's reader, VERDICT-53)."""
    port, http, b = _officer_at(tmp_path)
    port.driver.save("mine")
    b.serve("say", {"text": NOTE})
    b.serve("stand_by", UNTIL)
    world = port.driver.world
    asked = http.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"})
    assert asked.status_code == 409 and "what has passed since" in asked.json()["detail"]
    assert port.driver.world is world


@pytest.mark.parametrize(
    "since", ["an order of the player's", "an order of his", "the deck handed over", "a second"]
)
def test_what_is_ordered_or_played_after_the_save_is_play_not_saved(tmp_path, since):
    port, http, b = _officer_at(tmp_path)
    assert port.driver.submit("you have the deck").kind == "agent.deck"
    port.driver.save("mine")
    if since == "an order of the player's":
        port.driver.submit("set the jib")
    elif since == "an order of his":
        b.serve("submit_order", {"text": "set the jib"})
        b.serve("stand_by", UNTIL)
    elif since == "the deck handed over":
        b.serve("hand_over", {"note": "She is yours."})
        b.serve("stand_by", UNTIL)
        assert not port.driver.world.agents["officer of the watch"].agent.has_deck
    else:
        port.driver.tick(1)
    refused = http.post("/api/harbour/end", json={})
    assert refused.status_code == 409 and "what has passed since" in refused.json()["detail"]
    (seat,) = port.driver.desk.seats.values()
    assert not seat.released and not seat.last_word


def test_the_game_begun_while_the_stations_were_waited_for_is_not_ended_for_it(
    tmp_path, monkeypatch
):
    """The officer's reader (VERDICT-52): End pressed once, a station silent, and another game
    begun and played meanwhile: when the wait was out the first press ended that one, its play not
    saved and nothing asked."""
    monkeypatch.setattr(S, "LAST_WORDS_WAIT_S", 4.0)
    port, http, _b = _officer_at(tmp_path)
    port.driver.save("mine")
    (seat,) = port.driver.desk.seats.values()
    ended: list[Any] = []
    press = threading.Thread(
        target=lambda: ended.append(http.post("/api/harbour/end", json={})), daemon=True
    )
    press.start()
    until = time.monotonic() + 10
    while not seat.last_word and time.monotonic() < until:
        time.sleep(0.02)
    assert seat.last_word and not ended
    another = DoorClient(port.app)
    begun = another.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"})
    assert begun.status_code == 200, begun.text
    port.driver.hold()
    port.driver.tick(300)
    world = port.driver.world
    press.join(30)
    assert ended[0].status_code == 409
    assert "the game now in play is another" in ended[0].json()["detail"]
    assert port.harbour.started and port.driver.world is world and world.clock.tick == 300
    assert "has not been saved" in port.driver.unsaved()


# -- ended by Ctrl-C ---------------------------------------------------------------------------


def test_a_terminal_that_is_gone_does_not_keep_the_stations_from_being_saved(s, monkeypatch):
    """Closed while they were waited for: the farewell's error came before the standing down."""

    class Gone:
        encoding = "utf-8"

        def write(self, _text: str) -> int:
            raise OSError(5, "Input/output error")

        def flush(self) -> None:
            raise OSError(5, "Input/output error")

    monkeypatch.setattr("sys.stdout", Gone())
    hurry = threading.Event()
    hurry.set()
    assert S.last_words(s.g.driver, hurry)
    assert s.h.agent.released and s.seat.saves


def _two_ctrl_cs(s: Any, monkeypatch: Any, takes: float) -> list[Any]:
    """The server ended by a second Ctrl-C, the game's save taking so many seconds: what a
    further Ctrl-C would meet as each save is done."""
    import uvicorn

    monkeypatch.setattr(
        uvicorn.Server, "handle_exit", lambda server, _sig, _f: setattr(server, "should_exit", True)
    )
    saved: list[Any] = []

    def slow(_world: Any, _reason: str) -> str:
        time.sleep(takes)
        saved.append(signal.getsignal(signal.SIGINT))
        return ""

    s.h.save_fn = slow
    server = SimpleNamespace(should_exit=False)
    with S._last_words_first(SimpleNamespace(state=SimpleNamespace(driver=s.g.driver))):
        for _ in range(2):
            uvicorn.Server.handle_exit(server, signal.SIGINT, None)
            time.sleep(0.4)
        assert server.should_exit
    return saved


def test_no_further_signal_breaks_the_save_off(s, monkeypatch):
    before = signal.getsignal(signal.SIGINT)
    assert _two_ctrl_cs(s, monkeypatch, 1.5) == [signal.SIG_IGN]
    assert signal.getsignal(signal.SIGINT) is before


def test_a_save_that_never_ends_does_not_keep_the_exit_for_ever(s, monkeypatch, capsys):
    monkeypatch.setattr(S, "LAST_SAVE_WAIT_S", 0.5)
    t0 = time.monotonic()
    assert _two_ctrl_cs(s, monkeypatch, 6.0) == []
    assert time.monotonic() - t0 < 5
    assert "is not done, and is left" in capsys.readouterr().out


def test_a_second_ctrl_c_does_not_lose_a_save_that_is_slow(s, monkeypatch, capsys):
    """The door's reader: the stations' standing down is beside the server, which a second
    Ctrl-C ended; a save of some seconds, as a long cruise's is, was not waited for."""
    import uvicorn

    def handle(server: Any, sig: int, frame: Any) -> None:
        server.should_exit = True

    monkeypatch.setattr(uvicorn.Server, "handle_exit", handle)
    saved: list[str] = []

    def slow(_world: Any, reason: str) -> str:
        time.sleep(2.0)
        saved.append(reason)
        return ""

    s.h.save_fn = slow
    app = SimpleNamespace(state=SimpleNamespace(driver=s.g.driver))
    server = SimpleNamespace(should_exit=False)
    with S._last_words_first(app):
        uvicorn.Server.handle_exit(server, signal.SIGINT, None)
        time.sleep(0.4)
        assert not server.should_exit
        uvicorn.Server.handle_exit(server, signal.SIGINT, None)
        assert server.should_exit and not saved  # the server's to end, and the save not begun
    assert len(saved) == 1 and s.h.agent.released
    assert "saving the game" in capsys.readouterr().out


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


def _ctrl_c(monkeypatch, app) -> None:
    """The owner's first Ctrl-C on a server that runs, to its end."""
    import uvicorn

    def handle(server: Any, sig: int, frame: Any) -> None:
        server.should_exit = True

    monkeypatch.setattr(uvicorn.Server, "handle_exit", handle)
    server = SimpleNamespace(should_exit=False)
    with S._last_words_first(app):
        uvicorn.Server.handle_exit(server, signal.SIGINT, None)
        for _ in range(200):
            if server.should_exit:
                break
            time.sleep(0.05)
    assert server.should_exit


def test_with_no_station_seated_ctrl_c_saves_what_is_not_saved_and_says_where(
    tmp_path, monkeypatch, capsys
):
    """Carried fault 605, player B's evening: nineteen minutes of play went at a Ctrl-C with nobody
    seated, and nothing was said. Nothing is written for a game not begun, nor for one saved."""
    port = Port(tmp_path)
    saves = tmp_path / "saves"
    _ctrl_c(monkeypatch, port.app)
    assert not list(saves.glob("*.json")) and "saved to" not in capsys.readouterr().out
    http = DoorClient(port.app)
    begun = http.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"})
    assert begun.status_code == 200, begun.text
    port.driver.hold()
    port.driver.tick(90)
    assert port.driver.unsaved()
    _ctrl_c(monkeypatch, port.app)
    (kept,) = saves.glob("*.json")
    assert f"saved to {kept} (the owner's exit from the game)" in capsys.readouterr().out
    assert port.driver.unsaved() is None
    world, report = replay.load_report(kept, ship_factory)
    assert report.how == "checkpoint" and world.clock.tick == port.driver.world.clock.tick
    _ctrl_c(monkeypatch, port.app)  # and a game saved is not saved again
    assert list(saves.glob("*.json")) == [kept] and "saved to" not in capsys.readouterr().out


def test_a_save_that_cannot_be_written_at_the_exit_is_said_and_the_exit_goes_on(
    tmp_path, monkeypatch, capsys
):
    port = Port(tmp_path)
    http = DoorClient(port.app)
    assert http.post(
        "/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"}
    ).is_success
    port.driver.hold()
    port.driver.tick(30)

    def full(*_a: Any, **_k: Any) -> Any:
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(replay, "put_in_place", full)
    _ctrl_c(monkeypatch, port.app)
    assert "could not be saved to" in capsys.readouterr().out
    assert port.driver.unsaved()
