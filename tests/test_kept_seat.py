"""A station kept for its model after its client's end of the MCP door has closed (package 152,
step 2 (b); the owner, 25 December 2026: "Build the kept seat"; `freesail/agents/kept.py`):
half an hour of real time, taken up again as it was by a program that shows it holds the
brief, by the word in the brief's last line; anything else is given the brief whole.

The bridges here are driven against a game in the test's own process, but for the last tests,
where the bridge is the real program, started, killed and started again as a client does it,
against a game on a local port. No real client and no model."""

from __future__ import annotations

import gzip
import io
import json
import queue
import re
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from test_mcp_server import FRIGATE, ROOT, WEIGHTS, Game, _free_port, frigate_world  # noqa: E402

from freesail.agents import OPT_OUT_TOKEN, Fake, consent, kept, remote  # noqa: E402
from freesail.agents import harness as H  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.agent import A_GLASS_S  # noqa: E402
from freesail.agents.model import Reply  # noqa: E402
from freesail.agents.remote import GameClient  # noqa: E402
from freesail.agents.seat import seat_player  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.ui.console import Console, Pace  # noqa: E402

BRIEF = "This is a message from the harness of FreeSail"
WORD = re.compile(r"The word of this seating is: ([a-z]+ [a-z]+ \d{3})\.")
OFFICER = "officer of the watch"


def read_whole(b: M.Bridge, first: str) -> str:
    """A result read to its last part, as a model reads it."""
    out = [first]
    while "and the result is not whole" in out[-1]:
        out.append(b.serve("state", {}))
    return "\n".join(out)


class Seated:
    """A game with an officer at the watch through a bridge, the deck given, standing by."""

    def __init__(self, tmp_path: Path, at: str = "officer"):
        self.at = at
        consent.Record(
            WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed"
        ).write(tmp_path / "consent")
        self.g = Game(tmp_path)
        self.b, brief = self.program()
        self.brief = read_whole(self.b, brief)
        self.word = WORD.search(self.brief)[1]
        if at == "officer":
            assert self.g.world.submit("you have the deck").kind == "agent.deck"
        self.b.serve("stand_by", {"until": "eight bells"})
        assert self.h.agent.has_deck == (at in ("officer", "captain")) and self.h.agent.standing_by

    def program(self, wait: float = 0.0) -> tuple[M.Bridge, str]:
        """Another bridge, as a client starts one, and its first result."""
        client = GameClient("http://localhost:8000", self.at, http=self.g.http)
        b = M.Bridge(client, WEIGHTS, wait=wait, slice_s=0.05, tell_owner=lambda text: None)
        return b, b.serve("state", {})

    @property
    def name(self) -> str:
        return OFFICER if self.at == "officer" else self.at

    @property
    def h(self) -> Any:
        return self.g.world.agents[self.name]

    @property
    def desk(self) -> remote.Desk:
        return self.g.driver.desk

    @property
    def seat(self) -> remote.Seat:
        return self.desk.seat_at(self.name)

    def as_it_is(self) -> tuple[Any, ...]:
        """All that a kept station must not lose, and what would show that it was touched."""
        a = self.h.agent
        return (
            a.has_deck,
            a.stand_by.words if a.stand_by else None,
            a.seatings,
            len(self.h.transcript),
            len(self.h.turns),
            len(self.h.journal.entries),
            self.g.world.log.digest(),
        )

    def time_runs_out(self) -> None:
        self.desk.time_is_up(self.seat, self.seat.kept_until)


@pytest.fixture
def s(tmp_path):
    return Seated(tmp_path)


def test_the_word_is_the_briefs_last_line_and_new_with_each_brief(s):
    assert s.brief.rstrip().split("\n")[-2].startswith("The word of this seating is: ")  # (the
    # last line of all is the part's own, "the last: the result is whole now")
    assert s.b.brief_prompt().rstrip().split("\n")[-1].count(s.word) == 1
    s.b.close()
    b, _ = s.program()
    again = read_whole(b, b.serve("take_up", {}))
    assert BRIEF in again and WORD.search(again)[1] != s.word
    # every word of the right shape, and drawn, not one word given again and again. (That 200
    # draws never repeat was a claim of chance: of some three and a half million words two of
    # 200 are the same about once in 175 runs, and were on 1 January 2027; carried fault 562.
    # That a brief's word differs from the one before it is shown above, of the two briefs.)
    # (more than 190 of the 200 differ: the door's reader's should on 561d60071, which tried it
    # green 300 times of 300 with the game's words and red 300 of 300 with a store of twenty, so
    # that a store of words shrunk is still seen, as the old test saw it)
    words = [kept.new_word() for _ in range(200)]
    assert all(re.fullmatch(r"[a-z]+ [a-z]+ \d{3}", w) for w in words) and len(set(words)) > 190


def _at_the_watchers(s: Seated, args: dict[str, Any]) -> None:
    """Another chat of the same model sits at the watcher's (or, where the scene is there, at the
    officer's), and leaves the game."""
    if s.at == "watcher":
        client = GameClient("http://localhost:8000", "officer", http=s.g.http)
        b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None)
    else:
        b = s.g.bridge(wait=0.0)
    read_whole(b, b.serve("state", {}))
    b.serve("opt_out", args)
    assert s.g.world.agents[OFFICER if s.at == "watcher" else "watcher"].agent.released
    s.g.world.tick()  # (whatever is let go after it is let go at a later second)


def _record(s: Seated, verdict: str | None) -> None:
    for old in (s.g.tmp / "consent").glob("*"):
        old.unlink()
    if verdict is not None:
        consent.Record(WEIGHTS, "t", "2026-10-24", verdict, answer="No.").write(s.g.tmp / "consent")


# What may stand between a model and a station it had: each with a sentence of the answer it met
# before a closed door's station was kept (the door's reader's four, and a record taken away)
BARS: dict[str, tuple[Any, str]] = {
    "left for good": (
        lambda s: _at_the_watchers(s, {"reason": "Not this game.", "final": True}),
        "It is not seated again in this game, at any station",
    ),
    "opted out": (
        lambda s: _at_the_watchers(s, {"reason": "Not now."}),
        "left this game by its own word",
    ),
    "a no on record": (lambda s: _record(s, consent.NO), "No station is offered"),
    "the record gone": (lambda s: _record(s, None), "Your call to "),
    "the owner asks again": (lambda s: None, "Your call to "),
}


def _comes(s: Seated, bar: str, gives: str, was: Any = None) -> tuple[M.Bridge, str]:
    """A new program of the same model, and what it is answered; `was` is called once whatever
    stands in its way is there."""
    client = GameClient("http://localhost:8000", "officer", http=s.g.http)
    again = bar == "the owner asks again"
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None, ask_again=again)
    if gives == "the right word, asked for before it":
        assert b.contact() is None and b._asking
        BARS[bar][0](s)
    else:
        BARS[bar][0](s)
    if was is not None:
        was()
    word = {"word": "amber apple 100"} if gives == "a wrong word" else {"word": s.word}
    return b, read_whole(b, b.serve("take_up", {} if gives == "nothing" else word))


def _of_the_old_folder(told: str) -> str:
    """The words with the test's one folder for its other, whichever slash the system writes:
    the refusal of a no names the record's file. Nothing else of them is touched."""
    return re.sub(r"([\\/]+)new([\\/]+)", r"\1old\2", told)


@pytest.mark.parametrize(
    "gives", ["nothing", "a wrong word", "the right word", "the right word, asked for before it"]
)
@pytest.mark.parametrize("bar", list(BARS))
def test_no_word_seats_a_model_past_its_own_consent(tmp_path, bar, gives):
    """The lead, 25 December: the right word never outranks consent. A model that left, whose
    no is on record, whose record is gone or whom the owner asks again meets what it met when
    its door's closing let the station go, word for word, and the keeping ends."""
    if bar == "the owner asks again" and gives.endswith("before it"):
        gives = "the right word"  # (it is said as the program first asks, and never later)
    (tmp_path / "old").mkdir()
    old = Seated(tmp_path / "old")
    old.seat.takes_up = False  # a door as they were: its closing lets the station go
    old.b.close()
    assert old.h.agent.released
    _b, met = _comes(old, bar, gives.replace(", asked for before it", ""))
    assert BARS[bar][1] in met

    (tmp_path / "new").mkdir()
    s = Seated(tmp_path / "new")
    s.b.close()
    assert kept.is_kept(s.h)
    b, first = _comes(s, bar, gives)
    # (but for the test's own folder, which the refusal of a no names)
    assert _of_the_old_folder(first) == met
    assert s.h.agent.released and s.h.agent.seatings == 1 and not kept.is_kept(s.h)
    assert "is kept until" not in " ".join(s.desk.lines())
    assert any("station is kept no longer, and is let go" in w for w in s.g.said)
    assert s.h.agent.released_reason == "its line was lost"

    # and the program after that one, the question not answered, meets the same: what was let
    # go since does not hide the leaving
    b.close()
    c, again = s.program()
    if bar != "the owner asks again":
        assert BRIEF not in again and s.h.agent.released
        if bar == "opted out":
            assert BARS[bar][1] in read_whole(c, again)


@pytest.mark.parametrize("how", ["its time", "the owner", "the captain", "its own word"])
def test_a_kept_station_let_go_does_not_hide_that_its_model_left_elsewhere(s, how):
    """The consent question is put again to a model that opted out at the watcher's, however
    the station kept for it at the officer's is let go after that."""
    s.b.close()
    _at_the_watchers(s, {"reason": "Not now."})
    if how == "its time":
        s.time_runs_out()
    elif how == "the owner":
        assert s.desk.owner_lets_go(s.desk._line_to_let_go(s.h))
    elif how == "the captain":
        s.g.world.submit("stand down the officer")
    else:
        s.h.door_act("stand_down_note", "All well.", "")
    assert s.h.agent.released
    b, first = s.program()
    assert "left this game by its own word" in read_whole(b, first)
    assert s.h.agent.released and b.phase == remote.CONSENT


@pytest.mark.parametrize("gives", ["nothing", "the right word, asked for before it"])
@pytest.mark.parametrize("bar", list(BARS))
def test_a_living_doors_station_is_given_to_no_stranger_past_consent(tmp_path, bar, gives):
    """Carried fault 416: a third conversation of the same model asks for a station whose door
    is alive. Whatever stands in the way of a released station is met there, in the same words;
    and whoever holds it is not put out by a stranger's asking."""
    if bar == "the owner asks again":
        gives = "nothing"
    (tmp_path / "old").mkdir()
    old = Seated(tmp_path / "old")
    old.seat.takes_up = False
    old.b.close()
    _b, met = _comes(old, bar, "nothing")

    (tmp_path / "new").mkdir()
    s = Seated(tmp_path / "new")
    holder = s.seat
    was: list[Any] = []
    b, first = _comes(s, bar, gives, lambda: was.append(s.as_it_is()))
    assert _of_the_old_folder(first) == met
    a = s.h.agent
    assert [s.as_it_is()] == was and not a.released and a.seatings == 1 and a.has_deck
    assert holder in s.desk.seats.values() and holder.phase == remote.STATION
    # the holder's next call is answered, as if nobody had asked
    assert "There is no station" not in s.b.serve("readings", {}) and s.b.phase == remote.STATION
    if b.phase == remote.CONSENT:
        # a second stranger comes to the same question, and a no to it seats neither
        c, again = s.program()
        assert again.replace("to state was", "to take_up was") == first
        c.serve("answer", {"text": "No."})
        assert c.phase == remote.STOPPED and not a.released
        assert s.b.serve("readings", {}) and s.b.phase == remote.STATION


def test_a_yes_to_the_question_put_at_a_held_station_has_it_as_a_newer_door_does(s):
    """After its own yes the newer conversation has the station, as it had it at once before:
    the older door is refused at its next call, and the station's life goes on."""
    _at_the_watchers(s, {"reason": "Not now."})
    b, first = s.program()
    assert b.phase == remote.CONSENT
    told = read_whole(b, b.serve("answer", {"text": "Yes."}))
    assert BRIEF in told and b.phase == remote.STATION
    assert not s.h.agent.released and s.h.agent.seatings == 1 and s.h.agent.has_deck
    assert "is held by" in s.b.serve("readings", {}) and s.b.phase == remote.STOPPED
    c, asked = s.program()  # and it is not asked again
    assert asked.startswith("Your call was not run. This station is held already")


@pytest.mark.parametrize("ended", ["let go", "killed"])
def test_a_cut_call_comes_back_with_nothing_said_many_times_running(s, ended):
    was, said = s.as_it_is(), len(s.g.said)
    b = s.b
    for _ in range(12):
        if ended == "let go":
            b.close()
        b, _asked = s.program()
        assert b.serve("take_up", {"word": s.word}).startswith(M.AS_IT_WAS_WORDS)
    assert s.as_it_is() == was
    assert not any("consent" in w or "kept no longer" in w for w in s.g.said[said:])


def test_a_seat_in_its_consent_conversation_is_rejoined_at_its_beginning(tmp_path):
    g = Game(tmp_path)
    b = g.bridge(wait=0.0)
    first = read_whole(b, b.serve("state", {}))
    c = g.bridge(wait=0.0)
    assert read_whole(c, c.serve("state", {})) == first and c.phase == remote.CONSENT
    assert len(g.driver.desk.seats) == 1


def _flagged(s: Seated) -> tuple[M.Bridge, str]:
    """A program started with `--ask-again`, as a client's entry that has the flag starts each."""
    client = GameClient("http://localhost:8000", s.at, http=s.g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None, ask_again=True)
    return b, b.serve("state", {})


@pytest.mark.parametrize("ended", ["let go", "killed"])
@pytest.mark.parametrize("began", ["with the flag", "without it"])
def test_the_owners_asking_again_counts_once_for_a_seating(tmp_path, began, ended):
    """The ships session's trap: every program of an entry with `--ask-again` says it anew, so
    the question would come back at every cut call. It is put once: as the seating begins, or
    when the owner adds the flag to an entry later, and that is what adding it asks for."""
    s = Seated(tmp_path, "watcher")
    if began == "with the flag":
        s.b.serve("stand_down", {"note": "All well."})
        s.b.close()
    b, first = _flagged(s)
    assert b.phase == remote.CONSENT and "Your call to state was not run" in first
    s.word = WORD.search(read_whole(b, b.serve("answer", {"text": "Yes."})))[1]
    assert not s.h.agent.released
    was = s.as_it_is()
    for _ in range(5):
        if ended == "let go":
            b.close()
        b, asked = _flagged(s)
        assert asked.startswith("Your call was not run. This station is held already")
        assert M.AS_IT_WAS_WORDS in b.serve("take_up", {"word": s.word})
    assert s.as_it_is() == was
    # once the station is let go, the next program with the flag is asked, as before
    b.serve("stand_down", {"note": "All well."})
    b.close()
    c, _ = _flagged(s)
    assert c.phase == remote.CONSENT


@pytest.mark.parametrize("bar", [b for b in BARS if b != "the owner asks again"])
def test_the_memory_of_the_flag_never_outranks_consent(tmp_path, bar):
    s = Seated(tmp_path, "watcher")
    s.b.serve("stand_down", {"note": "All well."})
    s.b.close()
    b, _ = _flagged(s)
    s.word = WORD.search(read_whole(b, b.serve("answer", {"text": "Yes."})))[1]
    b.close()
    # (with a drill passed, which the officer's station asks of the chat that leaves there: the
    # NEWEST record, by what makes one newest, its date and then the order it was written in.
    # It is given the date of the latest on file, which the play has just written, and is
    # written after it. Until 1 January 2027 it held "2026-12-31" as a date no play could pass.)
    latest = consent.check(WEIGHTS, tmp_path / "consent").date
    consent.Record(WEIGHTS, "t", latest, consent.YES, answer="Yes.", drill="passed").write(
        tmp_path / "consent"
    )
    BARS[bar][0](s)
    c, told = _flagged(s)
    assert BRIEF not in told and M.AS_IT_WAS_WORDS not in c.serve("take_up", {"word": s.word})
    assert s.h.agent.released and c.phase in (remote.CONSENT, remote.STOPPED)


ORDERS = ["left there, then closed here", "closed here, then left there", "left here", "held here"]


@pytest.mark.parametrize("flag", [True, False], ids=["--ask-again", "no flag"])
@pytest.mark.parametrize("order", ORDERS)
def test_a_yes_after_a_leaving_seats_the_model_and_is_kept(tmp_path, order, flag):
    """The door's reader's must: with `--ask-again` in the entry the answer was not kept beside
    the leaving, so the yes met a failure of the game, and the question came at every start. The
    model is asked once, its yes seats it, and the next program is asked for the word."""
    s = Seated(tmp_path, "watcher")
    if order == "left here":
        s.b.serve("opt_out", {"reason": "Not now."})
    elif order == "closed here, then left there":
        s.b.serve("stand_down", {"note": "All well."})
        s.g.world.tick()
        _at_the_watchers(s, {"reason": "Not now."})
    else:
        _at_the_watchers(s, {"reason": "Not now."})
        if order == "left there, then closed here":
            s.b.serve("stand_down", {"note": "All well."})
            s.b.close()
    s.g.world.tick()
    b, _ = _flagged(s) if flag else s.program()
    assert b.phase == remote.CONSENT
    told = read_whole(b, b.serve("answer", {"text": "Yes."}))
    assert BRIEF in told and b.phase == remote.STATION and not s.h.agent.released
    assert not H.seating(s.g.world, "watcher", WEIGHTS).ask_again
    b.close()
    c, asked = _flagged(s) if flag else s.program()
    assert asked.startswith("Your call was not run. This station is held already")
    # and let go, and asked for once more with no flag, there is nothing left to ask
    c.serve("stand_down", {"note": "All well."})
    c.close()
    _d, first = s.program()
    assert BRIEF in read_whole(_d, first) and not s.h.agent.released


def test_a_clock_does_nothing_for_a_seat_that_is_no_longer_the_desks(tmp_path):
    """The journals' reader's: a stranger's yes takes a held station on the same seating; the
    seat before it, held by hand, has a half hour that runs out while the second is kept."""
    s = Seated(tmp_path, "watcher")
    first = s.seat
    b, _ = _flagged(s)  # the question, beside the holder
    s.b.close()
    until = first.kept_until
    assert until is not None
    b.serve("answer", {"text": "Yes."})
    assert s.seat is not first and s.h.agent.seatings == 1
    b.close()
    assert kept.is_kept(s.h)
    s.desk.time_is_up(first, until)
    assert not s.h.agent.released and kept.is_kept(s.h)


def test_a_clock_puts_out_no_later_seating_that_is_kept_itself(s):
    """The journals' reader's: the first seat held by hand, as its clock would find it if the
    desk had not let go of it, while the station's next seating is itself kept."""
    s.b.close()
    first, until = s.seat, s.seat.kept_until
    s.g.world.submit("stand down the officer")
    b, told = s.program()
    assert BRIEF in read_whole(b, told) and s.h.agent.seatings == 2
    b.close()
    assert s.seat is not first and kept.is_kept(s.h)
    s.desk.time_is_up(first, until)
    assert not s.h.agent.released and kept.is_kept(s.h)
    s.time_runs_out()
    assert s.h.agent.released


def test_nothing_is_run_beside_a_way_out_before_the_word(s):
    """The door's reader's: a program at the API that is asked for the word, and sends an order
    and a way out in one reply. The way out is taken, and the order is not given."""
    s.b.close()
    b, _ = s.program()
    before = len(s.g.world.inputs), len(s.g.world.journal)
    calls = [
        {"name": "submit_order", "args": {"text": "steer north"}},
        {"name": "hand_over", "args": {"note": "All well."}},
    ]
    body = {"text": "I take her north.", "calls": calls, "key": b.game.key}
    assert s.h.agent.has_deck
    s.g.http.post("/api/agents/officer/reply", json=body)
    assert not s.h.agent.has_deck
    assert (len(s.g.world.inputs), len(s.g.world.journal)) == before
    assert not any("north" in e.text for e in s.g.world.log)
    assert "north" not in json.dumps(s.h.transcript)


def test_the_officer_of_the_watch_is_let_go_by_his_whole_name(s):
    s.b.close()
    said = s.desk.owner_lets_go(s.desk._line_to_let_go(s.h))
    ship = s.g.world.ship.name
    assert said == f"The officer of the watch's station of the {ship} is let go, at your word."


def test_the_owners_line_reaches_a_station_of_another_ship_whose_door_was_killed(tmp_path):
    """A program that is killed tells the game nothing, and no half hour begins."""
    g, b, h, word = _far(tmp_path)
    b = _far_bridge(g)
    b.serve("take_up", {"word": word})
    b.serve("take_up", {"word": word})  # as it was; and then it is killed: no closing
    assert not kept.is_kept(h) and not h.agent.released
    line = "stand down the watcher of the X"
    assert g.driver.desk.owner_lets_go(line).endswith("is let go, at your word.")
    assert h.agent.released


@pytest.mark.parametrize("gives", ["the right word", "nothing"])
def test_the_older_program_is_refused_once_the_newer_is_at_the_station(s, gives):
    b, _ = s.program()
    b.serve("take_up", {"word": s.word} if gives == "the right word" else {})
    was = s.as_it_is()
    told = s.b.serve("submit_order", {"text": "steer north"})
    assert "carries another seating's key" in told and s.b.phase == remote.STOPPED
    assert s.as_it_is() == was
    s.b.close()  # and its closing does nothing to the station
    assert not s.h.agent.released and s.seat.kept_until is None


def test_a_save_with_a_kept_station_whose_model_has_said_no_since(s, tmp_path):
    """The game loaded holds the station for its model, and does not give it past a no."""
    s.b.close()
    _another_game(s, tmp_path)
    _record(s, consent.NO)
    b, told = s.program()
    assert told.startswith("No station is offered") and BRIEF not in told
    assert b.phase == remote.STOPPED


def _another_game(s: Seated, tmp_path: Path) -> Any:
    """The game opened again from its save, in the same window, in the first one's place."""
    (path,) = (tmp_path / "saves").glob("*.json")
    old, new = s.g.world, replay.replay(replay.load_file(path), ship_factory)
    s.g.driver.world = s.g.world = new
    assert s.desk.world() is new and not new.agents[OFFICER].agent.released
    return old


@pytest.mark.parametrize("window", ["the page", "the prompt"])
def test_the_owners_line_is_for_the_game_in_hand(s, tmp_path, window):
    """The journals' reader's scene: a station kept, then a save opened in the same window. The
    line lets go the station of the game in hand, and not that of the game put away."""
    s.b.close()
    line = s.desk._line_to_let_go(s.h)
    old = _another_game(s, tmp_path)
    assert not any("is kept until" in w for w in s.desk.lines())
    if window == "the page":
        told = s.g.http.post("/api/order", json={"text": line}).json()["text"]
    else:
        out = io.StringIO()
        con = Console(s.g.world, out=out)
        con.desk = s.desk
        con.handle_line(line)
        told = out.getvalue()
    assert "at your word" not in told
    assert s.g.world.agents[OFFICER].agent.released
    assert not old.agents[OFFICER].agent.released


def test_the_word_and_the_doors_closing_are_of_the_game_in_hand(s, tmp_path):
    """The other places that take a seat of the desk's: a word given after the game was changed
    takes up nothing of the game put away, and a door of that game that closes is not said to
    keep a station here."""
    s.b.close()
    b, _ = s.program()
    old = _another_game(s, tmp_path)
    before = len(old.agents[OFFICER].transcript)
    told = b.serve("take_up", {"word": s.word})
    assert "Your next call asks for the station again" in told and b.phase is None
    told = read_whole(b, b.serve("take_up", {"word": s.word}))
    assert BRIEF in told and M.AS_IT_WAS_WORDS not in told
    assert s.seat.harness is s.g.world.agents[OFFICER]
    assert len(old.agents[OFFICER].transcript) == before


def test_a_door_of_a_game_put_away_keeps_no_station(s, tmp_path):
    s.g.world.agents[OFFICER].save_fn(s.g.world, "a save")
    _another_game(s, tmp_path)
    said = len(s.g.said)
    s.b.close()
    assert not any("is kept until" in w for w in s.g.said[said:])


def _all_files(tmp_path: Path) -> str:
    files = [p for p in tmp_path.rglob("*") if p.is_file()]
    return "\n".join(_opened(p).decode("utf-8", errors="replace") for p in files)


def test_the_word_given_in_the_consent_conversation_is_in_no_file(s, tmp_path):
    """The journals' reader's scene: the station left by opt_out, the question put to a new
    program, and `take_up` called there with the word of the brief its model still holds. It is
    answered as any tool that conversation has not, and nothing of the call is written."""
    s.b.serve("opt_out", {"reason": "Enough."})
    s.b.close()
    b, _ = s.program()
    assert b.phase == remote.CONSENT
    b.serve("take_up", {"word": s.word})  # (the first call: the question comes first)
    turns = len(s.seat.stream())
    told = b.serve("take_up", {"word": s.word})
    assert len(s.seat.stream()) == turns
    assert told == b.serve("furl", {"sail": "x"}).replace("'furl'", "'take_up'")
    assert told.startswith("There is no tool named 'take_up' in this conversation; the tools here")
    b.serve("answer", {"text": "Yes."})
    s.g.world.save()
    whole = _all_files(tmp_path)
    assert "furl" in whole and "take_up" not in whole and s.word not in whole


def test_the_word_given_while_the_owner_has_the_next_word_at_consent(tmp_path):
    """While the owner's reply is awaited it is answered as any call is then; and what the owner
    has said by the next call comes with that call's answer, whichever tool it is."""
    g = Game(tmp_path)
    b = g.bridge(wait=0.0)
    read_whole(b, b.serve("state", {}))
    b.game.reply(Reply(text="What ship is she?"))
    seat = g.driver.desk.seat_at("watcher")
    assert seat.conv.waiting == consent.OWNER_TURN
    told = b.serve("take_up", {"word": "amber apple 100"})
    assert told == b.serve("furl", {}) and told.startswith("The owner has the next word")
    b.game.owner("She is a frigate.")
    told = b.serve("take_up", {"word": "amber apple 100"})
    assert "She is a frigate." in told and "no tool named 'take_up' in this conversation" in told
    b.serve("answer", {"text": "Yes."})
    assert "amber" not in _all_files(tmp_path)


@pytest.mark.parametrize("ended", ["the program let go", "the program killed"])
def test_with_the_word_the_station_is_as_it_was_and_no_brief_is_sent(s, ended):
    """The deck, the stand-by and the game untouched, by a program that leaves in good order
    (carried fault 388: all was lost) and by one killed without a word."""
    was = s.as_it_is()
    if ended == "the program let go":
        s.b.close()
    b, asked = s.program()
    assert asked.startswith("Your call was not run. This station is held already")
    assert BRIEF not in asked and s.word not in asked
    back = b.serve("take_up", {"word": s.word})
    assert back.startswith(M.AS_IT_WAS_WORDS) and BRIEF not in back
    assert "You are standing by until eight bells" in back
    assert s.as_it_is() == was
    assert s.seat.kept_until is None and not kept.is_kept(s.h)
    # the same word serves the next program, since the brief is the same
    b.close()
    c, _ = s.program()
    assert c.serve("take_up", {"word": s.word.upper().replace(" ", "-")}).startswith(
        M.AS_IT_WAS_WORDS
    )


def test_a_captains_question_put_while_the_door_was_gone_is_not_lost(s):
    """Carried fault 388: it was in nobody's next result. It is said with the asking, and is
    the open turn once the station is taken up."""
    s.b.close()
    s.g.world.submit("ask the officer how the sails are drawing")
    b, asked = s.program()
    assert f"{M.ASKED_URGENT}The captain asks: how the sails are drawing" in asked
    back = b.serve("take_up", {"word": s.word})
    assert back.startswith("Your turn is open") and "how the sails are drawing" in back
    assert b.serve("answer", {"text": "They draw well."}) == "Heard."


@pytest.mark.parametrize("gave", ["nothing", "a wrong word", "another tool", "another seating's"])
def test_anything_else_is_given_the_brief_whole_first(s, gave):
    """Carried fault 389, and the lead's condition: who does not show it holds the brief is
    given it. A wrong try costs the brief whole, and the word is new after it."""
    old = s.word
    if gave == "another seating's":
        s.b.close()
        c, _ = s.program()
        read_whole(c, c.serve("take_up", {}))  # a new brief, and with it a new word
        s.b = c
    now = s.seat.brief_word
    s.b.close()
    b, asked = s.program()
    given = {
        "nothing": lambda: b.serve("take_up", {}),
        "a wrong word": lambda: b.serve("take_up", {"word": "amber apple 100"}),
        "another tool": lambda: b.serve("submit_order", {"text": "set the royals"}),
        "another seating's": lambda: b.serve("take_up", {"word": old}),
    }[gave]()
    whole = read_whole(b, given)
    assert BRIEF in whole and now not in whole
    new = WORD.search(whole)[1]
    assert new not in (now, old)
    # neither the old word nor the new is any use to it now: nothing is asked
    for word in (now, new):
        assert b.serve("take_up", {"word": word}) == M.NOTHING_ASKED_WORDS
    # the station is its own all the same, with the deck it had, and no order was run unread
    assert s.h.agent.has_deck and s.h.agent.seatings == 1
    assert not [e for e in s.g.world.log if "royals" in e.text and e.kind.startswith("order")]


def test_a_new_chat_is_never_told_that_it_holds_a_brief(s):
    s.b.close()
    b, asked = s.program()
    assert "If you were not, or no longer have it, call take_up with nothing" in asked
    assert "the brief you hold" not in asked
    assert BRIEF in read_whole(b, b.serve("readings", {}))


@pytest.mark.parametrize("way", ["opt_out", "stand_down", "the token"])
def test_the_ways_out_are_not_held_back_and_a_station_left_is_not_kept(s, way):
    s.b.close()
    b, _ = s.program()
    name, args = {
        "opt_out": ("opt_out", {}),
        "stand_down": ("stand_down", {"note": "All well."}),
        "the token": ("take_up", {"word": OPT_OUT_TOKEN}),
    }[way]
    b.serve(name, args)
    assert s.h.agent.released
    b.close()
    assert s.seat.kept_until is None and not kept.is_kept(s.h)
    # and as the very first call of the new program, before it has been asked anything
    assert "is kept until" not in s.desk.lines()[0]


@pytest.mark.parametrize("where", ["asked for the word", "the consent conversation"])
def test_the_token_given_for_the_word_is_heard_at_the_api_too(tmp_path, where):
    """Whatever program is at the API: the bridge sends the token as a leaving, and another
    might send it in the field of the word."""
    if where == "asked for the word":
        s = Seated(tmp_path)
        s.b.close()
        g, name, (b, _) = s.g, "officer", s.program()
    else:
        g, name = Game(tmp_path), "watcher"
        b = g.bridge(wait=0.0)
        read_whole(b, b.serve("state", {}))
    body = {"take_up": f"{OPT_OUT_TOKEN} enough", "key": b.game.key}
    g.http.post(f"/api/agents/{name}/reply", json=body)
    assert g.driver.desk.seat_at(OFFICER if name == "officer" else name).released


def test_a_way_out_as_the_first_call_is_taken_at_once(s):
    s.b.close()
    client = GameClient("http://localhost:8000", "officer", http=s.g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None)
    b.serve("opt_out", {})
    assert s.h.agent.released


def test_a_station_left_by_its_own_word_is_let_go_when_its_door_closes(s):
    s.b.serve("stand_down", {"note": "All well."})
    s.b.close()
    assert s.h.agent.released and s.seat.kept_until is None


def test_after_its_time_the_station_is_let_go_and_the_owner_told(s):
    s.b.close()
    until = s.seat.kept_until
    assert 1790 < until - time.monotonic() <= kept.KEPT_S == 30 * 60
    ship = s.g.world.ship.name
    assert (
        f"'stand down the officer of the watch of the {ship}' lets it go now" in (s.desk.lines()[0])
    )
    assert any("The station is kept until" in w for w in s.g.said)
    s.desk.time_is_up(s.seat, until - 1)  # an earlier closing's clock: not this one's
    assert not s.h.agent.released
    s.time_runs_out()
    assert s.h.agent.released and "is kept until" not in s.desk.lines()[0]
    assert s.h.agent.released_reason == (
        "its line was lost, and nobody came back to it within thirty minutes"
    )
    assert any("nobody came back to the officer of the watch's station" in w for w in s.g.said)
    # whoever comes after it is seated as at any seating, with the brief whole
    b, first = s.program()
    assert BRIEF in read_whole(b, first) and s.h.agent.seatings == 2


def test_the_clock_itself_lets_it_go(tmp_path, monkeypatch):
    monkeypatch.setattr(kept, "KEPT_S", 0.2)
    s = Seated(tmp_path)
    s.b.close()
    end = time.monotonic() + 30
    while not s.h.agent.released:
        assert time.monotonic() < end, "it was never let go"
        time.sleep(0.02)


def test_a_program_that_is_asked_and_goes_does_not_begin_the_time_again(s):
    s.b.close()
    until = s.seat.kept_until
    b, _ = s.program()
    b.close()
    assert s.seat.kept_until == until


def test_the_captains_word_lets_a_kept_station_go_at_once(s):
    s.b.close()
    s.g.world.submit("stand down the officer")
    assert s.h.agent.released and "is kept until" not in s.desk.lines()[0]
    # seated again by a road that is not the desk's: the old mark is not the new seating's
    s.h.reseat(Fake([""], loop=True), identity=WEIGHTS, door="repl")
    assert not kept.is_kept(s.h)
    s.time_runs_out()  # its clock runs out on a station already let go: nothing is done to it
    assert not s.h.agent.released


def _far(tmp_path: Path) -> tuple[Game, M.Bridge, Any, str]:
    """A watcher on another ship near ours, through a door of its own, its door closed."""
    from tests.test_between_hulls import _brig_alongside

    w, _brig, hull = _brig_alongside()
    g = Game(tmp_path, world=w)
    consent.Record(WEIGHTS, "t", "2026-09-26", consent.YES, answer="Yes.").write(
        tmp_path / "consent"
    )
    b = _far_bridge(g)
    word = WORD.search(read_whole(b, b.serve("state", {})))[1]
    b.close()
    return g, b, hull.agents["watcher"], word


def _far_bridge(g: Game) -> M.Bridge:
    client = GameClient("http://localhost:8000", "watcher", http=g.http, ship="X")
    return M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None)


@pytest.mark.parametrize("window", ["the page", "the prompt"])
def test_the_owner_lets_a_kept_station_go_at_once_on_another_ship(tmp_path, window):
    """The lead, 25 December: the owner's hand over every station is not given up. No order of
    the player's reaches it; the line typed in the owner's own window does, in that second, and
    who comes after with the right word is given the brief whole like anybody else."""
    g, _b, h, word = _far(tmp_path)
    desk, line = g.driver.desk, "stand down the watcher of the X"
    assert kept.is_kept(h) and any(f"'{line}' lets it go now" in row for row in desk.lines())
    inputs = len(g.world.inputs)
    # the short form is an order, to the ship the player is in, as before
    g.world.submit("stand down the watcher")
    assert kept.is_kept(h) and not h.agent.released
    before = len(g.world.inputs)
    if window == "the page":
        told = g.http.post("/api/order", json={"text": "Stand down watcher of the x."}).json()
        assert told["kind"] == "query.station_let_go"
        assert told["text"] == "The watcher's station of the X is let go, at your word."
    else:
        out = io.StringIO()
        con = Console(g.world, out=out)
        con.desk = desk
        assert con.handle_line(line)
        assert "The watcher's station of the X is let go, at your word." in out.getvalue()
    assert before == inputs + 1 == len(g.world.inputs)  # it is no input of the game's
    assert h.agent.released and "stood down by the owner" in h.agent.released_reason
    assert not kept.is_kept(h) and any("is let go, at your word" in w for w in g.said)
    c = _far_bridge(g)
    first = read_whole(c, c.serve("take_up", {"word": word}))
    assert BRIEF in first and M.AS_IT_WAS_WORDS not in first and h.agent.seatings == 2
    # typed again it reaches the station held now, whose door the desk cannot tell from one
    # that was killed; and with nobody at the station it is no line of the driver's
    assert "at your word" in desk.owner_lets_go(line) and h.agent.released
    assert h.agent.released_reason == "stood down by the owner: the owner let it go"
    assert desk.owner_lets_go(line) is None


def test_no_model_lets_a_kept_station_go_by_the_owners_line(tmp_path):
    g, _b, h, _word = _far(tmp_path)
    own = g.bridge(wait=0.0)
    read_whole(own, own.serve("state", {}))
    own.serve("submit_order", {"text": "stand down the watcher of the X"})
    assert kept.is_kept(h) and not h.agent.released


@pytest.mark.parametrize("door", ["browser", "console"])
def test_the_players_own_seat_is_never_kept_nor_asked_for_a_word(tmp_path, door):
    """The seat the owner sits in, at the page or the prompt, is the player's and none of the
    desk's: no word is made for it, no time runs, no door's closing touches it, and its orders
    are given as before."""
    g = Game(tmp_path)
    consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        tmp_path / "consent"
    )
    seat = seat_player(g.world, "officer", door=door)
    desk = g.driver.desk
    b = g.bridge(wait=0.0)  # a model at another station, whose door closes
    read_whole(b, b.serve("state", {}))
    b.close()
    assert [x.station for x in desk.seats.values()] == ["watcher"]  # the player's is none of them
    assert kept.is_kept(g.world.agents["watcher"]) and not kept.is_kept(seat)
    assert [row.count("is kept until") for row in desk.lines()] == [1]
    desk.time_is_up(desk.seat_at("watcher"), desk.seat_at("watcher").kept_until)
    assert not seat.agent.released and g.world.player_seat is seat
    ship = g.world.ship.name
    assert desk.owner_lets_go(f"stand down the officer of the watch of the {ship}") is None
    assert g.driver.submit("you have the deck").kind == "agent.deck" and seat.agent.has_deck
    assert g.driver.submit("set the royals").kind == "order.accepted"
    assert g.driver.submit("stand down the officer").kind == "agent.stand_down"
    assert seat.agent.released


def test_another_model_is_refused_a_kept_station_and_told_how_it_is_let_go(s):
    s.b.close()
    client = GameClient("http://localhost:8000", "officer", http=s.g.http)
    b = M.Bridge(client, "another-made-up-model", wait=0.0, tell_owner=lambda text: None)
    assert "Stand it down first" in b.serve("state", {})


def test_a_kept_stations_open_turn_does_not_hold_the_clock(s):
    """Nobody is thinking: the game runs on at the owner's own pace, and in lockstep too."""
    s.b.serve("say", {"text": "Standing on."})  # its turn is open
    assert H.open_samples(s.g.world) and s.desk.holding()
    assert Pace(s.g.world).rate(60.0) == 1.0
    s.b.close()
    assert not H.open_samples(s.g.world) and s.desk.holding() is None
    assert Pace(s.g.world).rate(60.0) == 60.0
    b, _ = s.program()
    b.serve("take_up", {"word": s.word})
    assert H.open_samples(s.g.world)


def test_a_pause_nobody_answers_does_not_cut_its_time_short(s):
    s.h.pause("it was silent")
    s.b.close()
    assert not s.h.check_unattended(now=0.0) and not s.h.check_unattended(now=700.0)
    assert not s.h.agent.released
    b, _ = s.program()
    b.serve("take_up", {"word": s.word})  # back: the rule is as before, from now
    assert not s.h.check_unattended(now=1000.0)
    assert s.h.check_unattended(now=1000.0 + H.WELFARE_UNATTENDED_REAL_S)


GZIP = b"\x1f\x8b"


def _opened(path: Path) -> bytes:
    """A file's bytes, a checkpoint's as they are when it is opened."""
    whole = path.read_bytes()
    return gzip.decompress(whole) if whole[:2] == GZIP else whole


def test_the_word_is_in_no_file_and_no_record(s, tmp_path):
    """Neither the word of the brief nor one that was tried: not in a save, the log, a journal,
    the transcript, the model's turns, the owner's window or the station's rows."""
    tried = "velvet window 999"
    words = [s.word]
    # a save made while the first brief stands (its record holds the door's note: no word in it)
    assert s.word not in json.dumps(s.g.world.save())
    s.b.close()
    b, _ = s.program()
    # nor is the word sent to the program that is asked for it
    assert s.word not in json.dumps(b.game.last) and not b._word
    whole = read_whole(b, b.serve("take_up", {"word": tried}))
    words += [tried, WORD.search(whole)[1]]
    b.close()
    c, _ = s.program()
    c.serve("take_up", {"word": words[-1]})
    c.serve("take_up", {"word": words[-1]})
    c.close()
    s.time_runs_out()
    kinds = [json.dumps(s.g.world.save()), json.dumps(s.desk.stations()), "\n".join(s.g.said)]
    kinds += [json.dumps([t.to_dict() for t in s.h.turns]), json.dumps(s.h.transcript)]
    kinds += ["\n".join(e.text for e in s.g.world.log)]
    files = [f for f in tmp_path.rglob("*") if f.is_file()]
    assert any(f.suffix == ".json" for f in files)
    for word in words:
        for text in kinds:
            assert word not in text
        for f in files:
            assert word.encode() not in _opened(f), f.name
    assert any(f.read_bytes()[:2] == GZIP for f in files)  # (a checkpoint was among them)


def test_a_save_made_while_it_was_kept_loads_with_the_station_held_for_its_model(s, tmp_path):
    """The time is the desk's and not the game's: the game loaded holds the station for the
    model that had it, with no half hour running, and that model is given the brief whole."""
    s.b.close()
    (path,) = (tmp_path / "saves").glob("*.json")
    data = replay.load_file(path)
    copy = replay.replay(data, ship_factory)
    assert copy.log.digest() == s.g.world.log.digest()
    a = copy.agents[OFFICER].agent
    assert not a.released and a.has_deck and a.stand_by.words == "eight bells"
    assert not kept.is_kept(copy.agents[OFFICER])
    g = Game(tmp_path, copy)
    client = GameClient("http://localhost:8000", "officer", http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None)
    assert BRIEF in read_whole(b, b.serve("state", {}))
    assert copy.agents[OFFICER].agent.has_deck


def test_the_game_replays_as_it_was_played_with_the_station_kept_and_let_go(s):
    s.g.driver.tick(60)
    s.b.close()
    s.g.driver.tick(A_GLASS_S)
    b, _ = s.program()
    b.serve("take_up", {"word": s.word})
    s.g.driver.tick(60)
    b.close()
    s.time_runs_out()
    s.g.driver.tick(60)
    data = json.loads(json.dumps(s.g.world.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert copy.log.digest() == s.g.world.log.digest(), road


def test_a_door_that_cannot_be_asked_is_as_it_was(tmp_path):
    """One that does not say it can be asked for the word (any program but this bridge), and a
    session the harbour started: let go as its door closes, and no word made."""
    s = Seated(tmp_path)
    s.seat.takes_up = False
    s.b.close()
    assert s.h.agent.released and s.seat.kept_until is None
    for launched, director in ((True, False), (True, True), (False, True)):
        names = M.offered_names(launched=launched, harbour=False, director=director)
        assert M.TAKE_UP not in names
    assert M.TAKE_UP in M.offered_names(launched=False, harbour=False)


def test_a_directors_seat_is_not_kept_and_a_session_of_the_harbours_by_its_own_rule(s):
    """A harbour's session is asked for no word (`test_session_kept.py` has its keeping)."""
    s.seat.harbour_mcp = "theirs"
    assert not s.desk._keeps(s.seat) and s.desk._keeps_session(s.seat)
    s.seat.director_seat = "a seat"
    assert not s.desk._keeps(s.seat) and not s.desk._keeps_session(s.seat)
    s.seat.harbour_mcp = ""
    assert not s.desk._keeps(s.seat) and not s.desk._keeps_session(s.seat)


def test_a_consent_conversation_is_not_kept_and_its_words_hold_no_word(tmp_path):
    g = Game(tmp_path)
    b = g.bridge(wait=0.0)
    first = b.serve("state", {})
    assert "The word of this seating" not in first
    yes = read_whole(b, b.serve("answer", {"text": "Yes."}))
    told, _, brief = yes.partition(BRIEF)
    assert "The word of this seating" not in told and WORD.search(brief)
    again = Game(tmp_path / "other")
    c = again.bridge(identity="another-made-up-model", wait=0.0)
    c.serve("state", {})
    c.close()
    assert again.driver.desk.seat_at("watcher").phase == remote.STOPPED


# ---------------------------------------------------------------------------
# The bridge as the real program, ended as a client ends it
# ---------------------------------------------------------------------------


class Program:
    def __init__(self, port: int):
        argv = [sys.executable, "-m", "freesail.agents.mcp_server", "--model-name", WEIGHTS]
        argv += ["--game", f"http://127.0.0.1:{port}", "--wait", "600"]
        pipe = subprocess.PIPE
        self.p = subprocess.Popen(
            argv, cwd=ROOT, stdin=pipe, stdout=pipe, stderr=subprocess.DEVNULL, text=True
        )
        self.came: queue.Queue[dict[str, Any]] = queue.Queue()
        self.n = 0
        threading.Thread(target=self._read, daemon=True).start()
        info = {"name": "stand-in", "version": "0"}
        hello = {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": info}
        self.answer(self.ask("initialize", hello))
        self.send({"method": "notifications/initialized"})

    def _read(self) -> None:
        for line in self.p.stdout:
            self.came.put(json.loads(line))

    def send(self, m: dict[str, Any]) -> None:
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", **m}) + "\n")
        self.p.stdin.flush()

    def ask(self, method: str, params: dict[str, Any]) -> int:
        self.n += 1
        self.send({"id": self.n, "method": method, "params": params})
        return self.n

    def answer(self, rid: int) -> Any:
        while True:
            m = self.came.get(timeout=60)
            if m.get("id") == rid:
                return m["result"]

    def call(self, name: str, **args: Any) -> str:
        asked = self.ask("tools/call", {"name": name, "arguments": args})
        return self.answer(asked)["content"][0]["text"]

    def whole(self, words: str) -> str:
        out = [words]
        while "and the result is not whole" in out[-1]:
            out.append(self.call("state"))
        return "\n".join(out)


@pytest.mark.parametrize("ends", ["its input closed", "killed"])
def test_a_client_that_cuts_a_call_and_starts_the_door_again(tmp_path, ends):
    """The evening of carried fault 376 with the real program: a held stand-by cut, the program
    ended with it in either way, and another started: with the word the station is as it was,
    and without it the brief comes whole."""
    uvicorn = pytest.importorskip("uvicorn")
    from freesail.ui.server import Driver, create_app

    assert Path(FRIGATE).exists()
    consent.Record(WEIGHTS, "t", "2026-09-26", consent.YES, answer="Yes.").write(
        tmp_path / "consent"
    )
    world = frigate_world()
    driver = Driver(world)
    app = create_app(
        driver, game="t", consent_records=tmp_path / "consent", saves_dir=tmp_path / "saves"
    )
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    runner = threading.Thread(target=server.run, daemon=True)
    runner.start()
    programs: list[Program] = []

    def start() -> Program:
        programs.append(Program(port))
        return programs[-1]

    try:
        end = time.monotonic() + 30
        while not server.started:
            assert time.monotonic() < end
            time.sleep(0.05)
        driver.stop()
        a = start()
        word = WORD.search(a.whole(a.call("state")))[1]
        held = a.ask("tools/call", {"name": "stand_by", "arguments": {"until": "a glass"}})
        while not world.agents["watcher"].agent.standing_by:
            assert time.monotonic() < end + 60
            time.sleep(0.05)
        a.send({"method": "notifications/cancelled", "params": {"requestId": held}})
        if ends == "killed":
            a.p.kill()
        else:
            a.p.stdin.close()
        a.p.wait(60)
        b = start()
        assert "This station is held already" in b.call("state")
        back = b.call("take_up", word=word)
        assert back.startswith(M.AS_IT_WAS_WORDS) and BRIEF not in back
        agent = world.agents["watcher"].agent
        assert agent.standing_by and agent.seatings == 1
        b.p.kill()
        c = start()
        c.call("state")
        assert BRIEF in c.whole(c.call("take_up", word="amber apple 100"))
        assert world.agents["watcher"].agent.seatings == 1
        # killed with nothing said, and its model has left for good since: no word seats it
        c.p.kill()
        c.p.wait(60)
        H.record_final_at_consent(world, "officer", WEIGHTS, "the opt_out tool", "Enough.")
        d = start()
        told = d.call("take_up", word=word)
        assert told.startswith("No station is offered") and "for good" in told
    finally:
        for p in programs:
            p.p.kill()
            p.p.wait()
        server.should_exit = True
        runner.join(timeout=10)


@pytest.mark.parametrize("ends", ["its time", "the owner", "a no on record"])
def test_a_visiting_captains_station_kept_and_let_go_replays_by_both_roads(tmp_path, ends):
    """A captain of another ship is aboard us when his door closes; his station is kept, and let
    go in the end. It is said in his own ship's log too, and the game replays as it was played,
    with no parting."""
    from tests.test_between_hulls import _brig_alongside, _run_until

    w, brig, hull = _brig_alongside()
    w.run(60)  # the brig's lookout raises the frigate: her name is not had on his deck
    g = Game(tmp_path, world=w)
    record = consent.Record(WEIGHTS, "t", "2026-09-26", consent.YES, answer="Yes.", drill="passed")
    record.write(tmp_path / "consent")

    def program() -> M.Bridge:
        client = GameClient("http://localhost:8000", "captain", http=g.http, ship="X")
        return M.Bridge(client, WEIGHTS, wait=0.0, tell_owner=lambda text: None)

    b = program()
    assert BRIEF in read_whole(b, b.serve("state", {}))
    h, him = hull.agents["captain"], hull.people.captain
    said = b.serve("submit_order", {"text": "send the boat to the frigate with the captain"})
    assert "not carried out" not in said
    _run_until(w, lambda: him.hull == w.own.id and h.visiting, 1.5)
    b.close()
    seat = g.driver.desk.seats[h.ident]
    assert kept.is_kept(h) and h.visiting and not h.agent.released
    w.run(120)
    if ends == "its time":
        g.driver.desk.time_is_up(seat, seat.kept_until)
    elif ends == "the owner":
        assert "at your word" in g.driver.desk.owner_lets_go("stand down the captain of the X")
    else:
        for old in (tmp_path / "consent").glob("*"):
            old.unlink()
        consent.Record(WEIGHTS, "t", "2026-10-24", consent.NO, answer="No.").write(
            tmp_path / "consent"
        )
        assert program().serve("state", {}).startswith("No station is offered")
    assert h.agent.released and not hull.captain.seated
    assert len([e for e in hull.log if e.kind == "agent.stopped"]) == 1
    w.run(120)
    path = tmp_path / "let-go.json"
    replay.save_to_file(w, path)
    loaded, _report = replay.load_report(path, ship_factory)
    data = json.loads(path.read_text(encoding="utf-8"))
    games = [loaded]
    games += [
        replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS)
    ]
    for copy in games:
        assert copy.log.digest() == w.log.digest()
        assert copy.hulls[brig.id].log.digest() == hull.log.digest()
        assert not replay.parting_words(data, copy, None)


def _told_line(g: Game) -> str:
    """The line the game last told the owner to type, out of its own words."""
    told = [w for w in g.said if "is kept until" in w][-1]
    return re.search(r"'(stand down [^']+)' lets it go now", told)[1]


def _door(g: Game, station: str, ship: str = "", name: str = WEIGHTS) -> M.Bridge:
    client = GameClient("http://localhost:8000", station, http=g.http, ship=ship)
    b = M.Bridge(client, name, wait=0.0, tell_owner=lambda text: None)
    record = consent.Record(name, "t", "2026-09-26", consent.YES, answer="Yes.", drill="passed")
    record.write(g.tmp / "consent")
    assert BRIEF in read_whole(b, b.serve("state", {}))
    return b


def test_the_line_lets_go_our_captain_on_a_visit_and_not_the_captain_of_the_ship_he_is_in(tmp_path):
    """The ships session's scene. A station is its ship's post: our captain, kept, is aboard the
    X, whose own captain is another model at a living door."""
    from tests.test_between_hulls import _brig_alongside, _run_until

    w, _brig, hull = _brig_alongside()
    g, our_ship = Game(tmp_path, world=w), w.ship.name
    ours = _door(g, "captain")
    theirs = _door(g, "captain", "X", "another-made-up-model")
    h, him, hers = w.own.agents["captain"], w.own.people.captain, hull.agents["captain"]
    ours.serve("submit_order", {"text": "send the boat to the merchant brig with the captain"})
    _run_until(w, lambda: him.hull == hull.id and h.visiting, 1.5)
    ours.close()
    line = _told_line(g)
    assert line == f"stand down the captain of the {our_ship}"
    said = g.driver.desk.owner_lets_go(line)
    assert said == f"The captain's station of the {our_ship} is let go, at your word."
    assert h.agent.released and not hers.agent.released
    assert "There is no" not in theirs.serve("readings", {}) and theirs.phase == remote.STATION


@pytest.mark.parametrize("door", ["alive", "killed", "closed"])
def test_the_owner_a_visitor_aboard_a_ship_lets_her_captain_go_as_from_home(tmp_path, door):
    """The ships session's should: the player's captain is a guest aboard the X, where his orders
    are refused. The line is the owner's hand and no order, there as at home, for her captain
    and for the officer left aboard our own ship."""
    from tests.test_between_hulls import _brig_alongside, _run_until

    w, _brig, hull = _brig_alongside()
    g, our_ship = Game(tmp_path, world=w), w.ship.name
    theirs = _door(g, "captain", "X", "another-made-up-model")
    ours = _door(g, "officer")
    h, hers = w.own.agents[OFFICER], hull.agents["captain"]
    him = w.own.people.captain
    assert w.submit("send the boat to the merchant brig with the captain").kind != "order.rejected"
    _run_until(w, lambda: him.hull == hull.id and w.ship.name == "X", 1.5)
    if door == "closed":
        theirs.close()
    refused = w.submit("stand down the captain")
    assert refused.kind == "order.rejected" and not hers.agent.released
    desk = g.driver.desk
    said = desk.owner_lets_go("stand down the captain of the X")
    assert said == "The captain's station of the X is let go, at your word."
    assert hers.agent.released and not h.agent.released
    said = desk.owner_lets_go(f"stand down the {OFFICER} of the {our_ship}")
    assert said == f"The {OFFICER}'s station of the {our_ship} is let go, at your word."
    assert h.agent.released and ours is not None


def test_the_line_lets_go_a_prizes_captain_by_the_post_he_has_in_her(tmp_path):
    """The ships session's second: our officer has the prize as her captain when his door
    closes, and another model has our watch."""
    from tests.test_prizes import _frigate

    w = _frigate(7)
    w.submit("set plain sail")
    w.submit("heave to")
    lat, lon = w.position.lat_deg + 0.2 / 60, abs(w.position.lon_deg)
    at = f"{int(lat)} {lat % 1 * 60:.2f} N {int(lon)} {lon % 1 * 60:.2f} W"
    w.world_order(f'ship: a merchant brig "X" of France at {at}, bound for Brest')
    w.world_order('ship "X": intent bound for Brest')
    w.run(61)
    w.world_order('ship "X": order heave to for a watch')
    w.run(120)
    w.world_order('ship "X": order strike the colours')
    w.run(5)
    w.world_order(f"person: Mr Ward comes aboard as {OFFICER}")
    g = Game(tmp_path, world=w)
    b = _door(g, "officer")
    h = w.own.agents[OFFICER]
    w.run(10)
    assert w.submit("take possession of her").kind == "prize.taken"
    hull = w.vessels.find("X").crew
    assert hull.agents["captain"] is h
    _door(g, "officer", name="another-made-up-model")
    beside = w.own.agents[OFFICER]
    b.close()
    line = _told_line(g)
    assert line == "stand down the captain of the X"
    said = g.driver.desk.owner_lets_go(line)
    assert said == "The captain's station of the X is let go, at your word."
    assert h.agent.released and beside is not h and not beside.agent.released


def test_where_two_ships_of_one_name_answer_none_is_let_go(tmp_path):
    """The owner is told which there are, and the line of each lets that one go."""
    g, _b, h, _word = _far(tmp_path)
    w = g.world
    # (the game's own ship bears the other's name, and has a model at the same station)
    w.own.ship.name = "X"
    _door(g, "watcher", name="another-made-up-model")
    ours = w.own.agents["watcher"]
    desk, inputs = g.driver.desk, len(w.inputs)
    said = desk.owner_lets_go("stand down the watcher of the X")
    assert said.startswith("2 stations answer to that, and none is let go: ")
    assert not h.agent.released and not ours.agent.released and len(w.inputs) == inputs
    theirs, own = f"stand down the watcher of the {h.world.id}", "stand down the watcher"
    assert f"kept for {WEIGHTS} ('{theirs}')" in said
    assert f"held by another-made-up-model ('{own}')" in said
    assert desk.owner_lets_go(own) is None  # the order it always was
    assert desk.owner_lets_go(theirs) == "The watcher's station of the X is let go, at your word."
    assert h.agent.released and not ours.agent.released
    assert w.submit(own).kind != "order.rejected" and ours.agent.released


def test_the_line_for_our_own_ship_by_her_id_is_a_plain_one(tmp_path):
    """The door's reader's: with our station the kept one, the line was "of the the ship"."""
    g, b, h, word = _far(tmp_path)
    _far_bridge(g).serve("take_up", {"word": word})
    g.world.own.ship.name = "X"
    ours = _door(g, "watcher", name="another-made-up-model")
    ours.close()
    said = g.driver.desk.owner_lets_go("stand down the watcher of the X")
    assert "the the" not in said and "'stand down the watcher of the ship'" in said
    said = g.driver.desk.owner_lets_go("stand down the watcher of the ship")
    assert said == "The watcher's station of the X is let go, at your word."
    assert g.world.own.agents["watcher"].agent.released and not h.agent.released


# -- a turn is open and nobody comes: the owner's window says so ---------------------------

WANTED = "The officer of the watch is wanted on deck, and has not come."
COME = "FreeSail: the officer of the watch has come."


def _wake(s: Seated) -> None:
    """The captain's question opens the officer's turn."""
    s.g.world.submit("ask the officer how the ship lies")
    assert s.h.floor == "model"


def _a_minute_goes(s: Seated) -> None:
    """The seat's clock runs out with the whole minute gone, as its thread would have it."""
    with s.desk.lock:
        if s.seat.wanted_at is not None:
            s.seat.wanted_at -= kept.WANTED_S
    s.desk.has_not_come(s.seat)


def _told(s: Seated) -> int:
    return s.g.said.count(f"FreeSail: {WANTED}")


@pytest.mark.parametrize("door", ["quiet", "closed"])
def test_a_turn_nobody_comes_to_is_said_once_and_taken_back(s, door):
    """The model's last wait came back with nothing, and its client did not bring it to the next
    (or closed the door): the minute is counted from the turn's opening."""
    if door == "closed":
        s.b.close()
    began = time.monotonic()
    assert s.seat.wanted_at is None  # standing by is no turn: he is not wanted
    _wake(s)
    assert s.seat.wanted_at >= began and kept.WANTED_S == 60
    was = s.seat.wanted_at
    s.desk.has_not_come(s.seat)  # looked at too soon
    s.g.driver.tick(30)  # and the harness's own looks do not begin the minute again
    assert not _told(s) and WANTED not in s.desk.lines()[0] and s.seat.wanted_at == was
    _a_minute_goes(s)
    assert _told(s) == 1 and WANTED in s.desk.lines()[0]
    assert any(WANTED in row["line"] for row in s.g.driver.snapshot()["agents"])
    s.g.world.submit("ask the officer whether the ship is in soundings")
    _a_minute_goes(s)
    s.desk.has_not_come(s.seat)
    assert _told(s) == 1  # once for a wait
    b = s.b
    if door == "closed":
        b, _ = s.program()
    else:
        b.serve("state", {})
    assert s.g.said.count(COME) == 1 and WANTED not in s.desk.lines()[0]
    if door == "closed":
        b.serve("take_up", {"word": s.word})
    _a_minute_goes(s)
    assert _told(s) == 1  # the turn is in his hands: how long he thinks is his own affair
    # another wait that ends unanswered is said again
    b.serve("say", {"text": "She lies easy."})
    if s.h.floor == "model":
        b.serve("stand_by", {"until": "eight bells"})
    s.g.driver.tick(30)
    if s.h.floor != "model":
        _wake(s)
    _a_minute_goes(s)
    assert _told(s) == 2


def test_a_turn_a_held_wait_brings_is_counted_too(s):
    s.b.wait = 20.0
    got: list[str] = []
    held = threading.Thread(
        target=lambda: got.append(s.b.serve("stand_by", {"until": "eight bells"}))
    )
    held.start()
    end = time.monotonic() + 15
    while not (s.seat.hold is not None and s.seat.hold.began is not None):
        assert time.monotonic() < end
        time.sleep(0.02)
    with s.desk.lock:
        _wake(s)
    held.join(20)
    assert got and "how the ship lies" in read_whole(s.b, got[0])
    _a_minute_goes(s)
    assert _told(s) == 1


def test_a_turn_given_to_his_next_call_is_in_his_hands(s):
    """It opened with nobody waiting; his next call is not run, and brings it to him."""
    _wake(s)
    assert "how the ship lies" in read_whole(s.b, s.b.serve("stand_by", {"until": "a glass"}))
    assert s.h.floor == "model" and s.seat.wanted_at is None
    s.g.driver.tick(5)
    _a_minute_goes(s)
    assert not _told(s) and COME not in s.g.said


def test_the_clock_itself_says_it(tmp_path, monkeypatch):
    monkeypatch.setattr(kept, "WANTED_S", 0.2)
    s = Seated(tmp_path)
    _wake(s)
    end = time.monotonic() + 30
    while not _told(s):
        assert time.monotonic() < end, "nothing was said"
        time.sleep(0.02)


@pytest.mark.parametrize("way", ["let go", "time", "older door", "harbour's"])
def test_nobody_is_called_wanted_who_is_not(s, way):
    """A station let go, by the captain or by its time; a door that says nothing of the word (a
    runner, whose model may think for minutes); a session the harbour started and minds."""
    if way == "older door":
        s.seat.takes_up = False
    elif way == "harbour's":
        s.seat.harbour_mcp = "a launch"
    _wake(s)
    if way == "let go":
        s.g.world.submit("stand down the officer")
    elif way == "time":
        s.b.close()
        s.time_runs_out()
    _a_minute_goes(s)
    assert not _told(s) and "wanted on deck" not in " ".join(s.desk.lines())


def test_a_notice_given_goes_with_the_station(s):
    _wake(s)
    _a_minute_goes(s)
    assert WANTED in s.desk.lines()[0]
    s.g.world.submit("stand down the officer")
    assert "wanted on deck" not in s.desk.lines()[0] and COME not in s.g.said


def test_any_reply_at_the_api_is_a_coming(s):
    """A door of the owner's own making may reply without looking for a turn first."""
    _wake(s)
    _a_minute_goes(s)
    s.g.http.post(
        "/api/agents/officer/reply",
        json={"calls": [{"name": "readings", "args": {}}], "key": s.seat.key},
    )
    assert s.g.said.count(COME) == 1 and s.h.floor == "model" and s.seat.wanted_at is None
    s.g.driver.tick(5)
    _a_minute_goes(s)
    assert _told(s) == 1 and WANTED not in s.desk.lines()[0]


def test_the_notice_is_in_no_log_no_file_and_no_stations_hands(s, tmp_path):
    """And the game is the same game, by its log and by both roads of a replay."""
    _wake(s)
    was = s.as_it_is()
    _a_minute_goes(s)
    assert _told(s) == 1 and s.as_it_is() == was
    told = read_whole(s.b, s.b.serve("state", {}))
    told += read_whole(s.b, s.b.serve("read_log", {}))
    told += json.dumps(s.b.game.last)
    s.b.serve("stand_down", {"note": "The watch is quiet."})
    s.g.driver.tick(60)
    data = json.loads(json.dumps(s.g.world.save()))
    held = [told, json.dumps(data), json.dumps(s.h.transcript), "\n".join(s.h.journal.lines())]
    held += [json.dumps([t.to_dict() for t in s.h.turns])]
    held += ["\n".join(e.text for e in s.g.world.log)]
    for text in held:
        assert "wanted on deck" not in text and "has not come" not in text
    files = [f for f in tmp_path.rglob("*") if f.is_file()]
    assert files and not any(b"wanted on deck" in _opened(f) for f in files)
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert copy.log.digest() == s.g.world.log.digest(), road


def test_a_station_on_another_ship_is_named_with_her(tmp_path):
    g, _b, h, _word = _far(tmp_path)
    seat = next(x for x in g.driver.desk.seats.values() if x.harness is h)
    words = "The watcher of the X is wanted on deck, and has not come."
    assert g.driver.desk._wanted_words(seat) == words


def test_our_captain_is_the_captain(tmp_path):
    s = Seated(tmp_path, "captain")
    s.g.driver.tick(4 * 3600)
    assert s.h.floor == "model"
    _a_minute_goes(s)
    words = "The captain is wanted on deck, and has not come."
    assert s.g.said.count(f"FreeSail: {words}") == 1 and words in " ".join(s.desk.lines())
