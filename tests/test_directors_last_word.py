"""Carried fault 519: the director's stand-down says why, and the station has its last word.

The owner's ruling, through the lead (31 December 2026). A director's `unseat` with no reason
is refused; the owner's own `world: unseat:` is asked none. A station the director stands down
is told so by the road of the owner's last word (`tests/test_last_word.py`), in the owner's own
two sentences with the director's reason in them as it was given, the clock held, two minutes
at most; a seat whose budget is spent takes the same last word, with the game's own reason.

How it is made, and what is held here:

1. the order is HELD BACK where the station can be told (held through the bridge): nothing of
   the World is touched, the clock is held, the director is told it is held; the station is
   told in the owner's words by the call it holds, may write in its journal, and is told it is
   stood down; then the desk gives the order (an input of its own kind), the seat is given up,
   the station stood down by the director with the reason, and the clock goes on if it ran;
2. the two minutes: a station that never comes back is stood down all the same;
3. the save replays by both roads to the same log, the same director's log and the note in the
   station's journal, and opens by its checkpoint; a build from before refuses it in words;
4. a model's own leaving while it is asked is as at any time;
5. a station that cannot be told (not held through the bridge) is stood down at the order;
6. a seat whose budget is spent: told with the budget's reason before the minute's look;
7. the owner's sentences, in this test's own copy.

No program of any maker is started and no model asked: the station is a bridge of the tests'.
"""

from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from test_claude_door import (  # noqa: E402
    no_real_program,  # noqa: F401  (autouse here too: no test can find a real program)
    started,  # noqa: F401
)
from test_director import EVERY, call, reply, seat_director  # noqa: E402
from test_director_door import Ended, directed_harbour  # noqa: E402, F401
from test_kept_seat import read_whole  # noqa: E402
from test_mcp_server import Game  # noqa: E402

from freesail.agents import (  # noqa: E402
    Fake,  # noqa: E402
    consent,
    remote,
)
from freesail.agents import director as D  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.agent import OPTED_OUT  # noqa: E402
from freesail.agents.model import Reply  # noqa: E402
from freesail.agents.remote import STATION, GameClient  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.world import seats  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402

# (a name of the tests' own with no " as " in it, which the seat's form reads the station after)
WEIGHTS = "made-up-model-of-the-watch-9"
UNTIL = {"until": "eight bells"}
OFFICER = "officer of the watch"
KEY = f"own/{OFFICER}"
REASON = "the brig is home and her watch is done"
ORDER = f"unseat: officer, {REASON}"
NOTE = "The brig to leeward is the Fly; I meant to close her at daylight."

# The owner's sentences, as the lead gave them, with the reason where the owner put it.
TOLD = (
    "The director is standing your station down: {reason}. If you think the journal needs "
    "updating for your current state or intentions, do so now, otherwise, the station will be "
    "stood down as-is."
)
DONE = (
    "Your station is stood down as it is, by the director: {reason}. It may be taken again in "
    "this game; nothing more is asked of you."
)


class Under:
    """An officer at the watch through a bridge, under a director's seat, standing by."""

    def __init__(self, tmp_path: Path, budget: str = "20 samples"):
        self.tmp = tmp_path
        consent.Record(
            WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed"
        ).write(tmp_path / "consent")
        self.g = Game(tmp_path)
        w = self.g.world
        w.consent_records_dir = str(tmp_path / "consent")
        w.scenario.director = {"models": [WEIGHTS], "seats": 2, "seats_in_voyage": 4}
        D.set_brief(w, "quiet-passage", source="the test")
        e = w.world_order(f"seat: {WEIGHTS} as officer for {budget}", "the director")
        assert e.data["result"] == "done", e.text
        self.b = self.bridge()
        read_whole(self.b, self.b.serve("state", {}))
        self.b.serve("stand_by", UNTIL)
        assert self.h.agent.standing_by and KEY in director_seats(w)
        assert director_seats(w)[KEY].get("admitted") is not None
        self.b.wait = 30.0

    def bridge(self) -> Any:
        client = GameClient("http://localhost:8000", "officer", http=self.g.http)
        return M.Bridge(client, WEIGHTS, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)

    @property
    def desk(self) -> Any:
        return self.g.driver.desk

    @property
    def h(self) -> Any:
        return self.g.world.agents[OFFICER]

    def direct(self, order: str = ORDER) -> str:
        """The director's order as its tool gives it, under the game's lock."""
        with self.g.driver.lock:
            return D.direct(self.g.world, order, by="the director")

    def held(self, name: str = "stand_by", args: dict[str, Any] | None = None) -> str:
        """A call of the model's held by the bridge, and what it returns with."""
        got: list[str] = []
        args = UNTIL if args is None else args
        t = threading.Thread(target=lambda: got.append(self.b.serve(name, args)), daemon=True)
        t.start()
        t.join(20)
        assert got, "the call was held on"
        return got[0]

    def seat_log(self) -> list[str]:
        return [e.text for e in D.log_of(self.g.world).entries]


def _note_then_stood_down(h: Any) -> bool:
    """The station's journal holds its last note, and the stand-down after it."""
    texts = [e.text for e in h.journal.entries]
    return NOTE in texts[-2] and texts[-1].startswith("Stood down by the director: ")


def _after(inputs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The orders given after a last word, or let go (the mark that one WAITS is `_waiting`)."""
    return [e for e in inputs if "after_last_word" in e and not e.get("waits")]


def _waiting(inputs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [e for e in inputs if "after_last_word" in e and e.get("waits")]


def test_the_owners_sentences_are_as_the_owner_gave_them():
    assert remote.DIRECTORS_LAST_WORD_WORDS == TOLD and remote.DIRECTORS_LAST_WORD_DONE == DONE
    assert remote.DIRECTORS_LAST_WORD_WAIT_S == 120.0
    # the reason as it was given, and one full stop after a reason that ends in one
    assert remote._with_reason(TOLD, "she is home.").startswith(
        "The director is standing your station down: she is home. If you think"
    )
    assert "she is home.." not in remote._with_reason(DONE, "she is home.")


def test_an_unseat_of_the_directors_with_no_reason_is_refused_and_the_owners_own_is_not(tmp_path):
    u = Under(tmp_path)
    said = u.direct("unseat: officer")
    assert (
        "an unseat wants its reason" in said and "'unseat: <the station or the ship>, <the" in said
    )
    assert KEY in director_seats(u.g.world) and not u.h.agent.released
    assert u.desk._stand_downs == [] and u.h.agent.standing_by
    # the owner's own order is asked no reason, and stands the station down at once as it did
    with u.g.driver.lock:
        e = u.g.world.world_order("unseat: officer", "the owner")
    assert e.data["result"] == "done", e.text
    assert u.h.agent.released and KEY not in director_seats(u.g.world)


def test_the_station_is_told_writes_and_is_stood_down_when_it_has_had_its_last_word(tmp_path):
    u = Under(tmp_path)
    w, driver = u.g.world, u.g.driver
    driver.go()
    assert driver.running
    log_before = len(w.log.all())
    said = u.direct()
    assert said == D.LAST_WORD_FIRST_WORDS
    # held back: nothing of the World is touched, and the clock is held
    assert not driver.running and KEY in director_seats(w) and not u.h.agent.released
    assert _after(w.inputs) == [] and len(w.log.all()) == log_before
    tick = w.clock.tick
    u.desk.tend_stand_downs()  # the station has not come back: nothing is given yet
    assert KEY in director_seats(w) and not driver.running
    told = u.held()
    assert told.startswith(TOLD.replace("{reason}", REASON)) and remote.LAST_WORD_HOW in told
    assert u.h.agent.standing_by and not u.h.agent.released
    u.b.serve("journal", {"note": NOTE})
    assert NOTE in u.h.journal.entries[-1].text
    u.desk.tend_stand_downs()
    assert KEY in director_seats(w)  # it has written, and has not yet come back
    assert DONE.replace("{reason}", REASON) in u.held()
    u.desk.tend_stand_downs()
    # the order is given now, at the tick it was said at: the seat given up, the station stood
    # down by the director with the reason, the clock going on as it ran
    assert KEY not in director_seats(w) and u.h.agent.released
    assert u.h.agent.released_reason == f"stood down by the director: {REASON}"
    assert _after(w.inputs) == [{"tick": tick, "after_last_word": ORDER, "by": "the director"}]
    assert w.clock.tick == tick and driver.running
    assert any(t.startswith(f"Given: {ORDER}") for t in u.seat_log())
    assert u.desk._stand_downs == []
    driver.hold()


def test_a_station_that_never_comes_back_is_stood_down_when_the_two_minutes_are_gone(
    tmp_path, monkeypatch
):
    u = Under(tmp_path)
    monkeypatch.setattr(remote, "DIRECTORS_LAST_WORD_WAIT_S", 0.0)
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    assert not u.h.agent.released
    u.desk.tend_stand_downs()
    assert u.h.agent.released and KEY not in director_seats(u.g.world)
    assert not u.g.driver.running  # it stood before, and stands


def test_the_save_replays_by_both_roads_and_a_build_from_before_refuses_it(tmp_path, monkeypatch):
    u = Under(tmp_path)
    w = u.g.world
    u.g.driver.tick(120)
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    u.held()
    u.b.serve("journal", {"note": NOTE})
    u.held()
    u.desk.tend_stand_downs()
    assert u.h.agent.released
    u.g.driver.tick(120)
    data = json.loads(json.dumps(w.save()))
    told = u.seat_log()
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert [e.text for e in D.log_of(copy).entries] == told, road
        again = copy.agents[OFFICER]
        assert again.agent.released and _note_then_stood_down(again), road
        assert not director_seats(copy), road
        assert copy.save()["inputs"] == w.save()["inputs"], road
    as_saved = w.log.digest()  # (the driver's own line of the save comes after it)
    saved = u.g.driver.save("after-a-last-word")
    back, report = replay.load_report(Path(saved.data["path"]), ship_factory)
    assert report.how == "checkpoint", report.words
    assert back.log.digest() == as_saved and back.agents[OFFICER].agent.released
    replay.refuse_unknown(data)  # this build knows the input
    monkeypatch.setattr(replay, "INPUT_KINDS", replay.INPUT_KINDS - {"after_last_word"})
    with pytest.raises(replay.ReplayRefused) as refused:
        replay.refuse_unknown(data)
    assert "It cannot be opened here" in " ".join(refused.value.report.words)


def test_a_models_own_leaving_while_it_is_asked_is_as_at_any_time(tmp_path):
    u = Under(tmp_path)
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    assert TOLD.replace("{reason}", REASON) in u.held()
    u.b.serve("stand_down", {"note": "I go of my own word."})
    assert u.h.agent.released and "by the director" not in u.h.agent.released_reason
    u.desk.tend_stand_downs()  # nothing waits for it: the order is given, the seat given up
    assert KEY not in director_seats(u.g.world)
    assert u.h.agent.released_reason != f"stood down by the director: {REASON}"


def test_a_station_no_bridge_holds_is_stood_down_at_the_order_as_before(tmp_path):
    u = Under(tmp_path)
    seat = next(s for s in u.desk.seats.values() if s.director_seat == KEY)
    seat.door = "runner"  # as a station the local runner holds: it has no held call to be told by
    said = u.direct()
    assert said.startswith("Done: ") and u.h.agent.released
    assert KEY not in director_seats(u.g.world) and _after(u.g.world.inputs) == []


def test_a_seat_whose_budget_is_spent_is_told_so_and_has_its_last_word_before_the_look(tmp_path):
    u = Under(tmp_path, budget="2 samples")
    w, driver = u.g.world, u.g.driver
    u.b.wait = 0.0
    u.b.serve("say", {"text": "A word."})
    u.b.serve("stand_by", UNTIL)  # its second sample taken and ended: the budget is spent
    assert seats.spent(w, KEY) and not u.h.agent.released
    u.b.wait = 30.0
    driver.go()
    u.desk.tend_stand_downs()
    why = "the director's budget of 2 samples is spent"
    assert not driver.running and KEY in director_seats(w)
    assert TOLD.replace("{reason}", why) in u.held()
    u.b.serve("journal", {"note": NOTE})
    assert DONE.replace("{reason}", why) in u.held()
    assert not u.h.agent.released
    tick = w.clock.tick
    u.desk.tend_stand_downs()
    # told "nothing more is asked of you", and stood down THEN, in that second, by the desk,
    # not at the next minute's look (the officer's reader's should of VERDICT-61, ruled in:
    # with the clock held it was given turns after it had been told so)
    assert u.h.agent.released and KEY not in director_seats(w) and w.clock.tick == tick
    assert u.h.agent.released_reason == f"stood down by the director: {why}"
    assert driver.running  # the clock goes on as it ran
    driver.hold()
    u.desk.tend_stand_downs()
    assert u.desk._stand_downs == []  # and it is not asked twice
    assert _after(w.inputs) == []  # no order was held back
    assert [e for e in w.inputs if "seat_spent" in e] == [{"tick": tick, "seat_spent": KEY}]
    assert any(t.startswith("The seat stood down:") and why in t for t in u.seat_log())
    driver.tick(120)
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert [e.text for e in D.log_of(copy).entries] == u.seat_log(), road
        assert _note_then_stood_down(copy.agents[OFFICER]), road
    assert _note_then_stood_down(u.h)


def test_an_unseat_given_as_an_input_replays_by_its_acts_to_the_log_of_the_play(tmp_path):
    """Found by this package's replay by acts, and older than it: a station stood down by an
    `unseat` given as an input (the owner's own here) had its stand-down's line after the
    order's line in a replay by the acts, where the play had it before: another log."""
    u = Under(tmp_path)
    w = u.g.world
    u.g.driver.tick(120)
    with u.g.driver.lock:
        e = w.world_order("unseat: officer, the owner's own word", "the owner")
    assert e.data["result"] == "done" and u.h.agent.released
    u.g.driver.tick(120)
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert copy.agents[OFFICER].agent.released, road


def test_the_last_word_is_had_before_the_seats_session_is_ended_and_a_leaving_for_good_is_heard(
    directed_harbour,  # noqa: F811
    monkeypatch,
):
    """The door's reader's edge on bcb5446c8. With no grace given where another seat waits, a
    model unseated whose seat was given again at once had its program ended in a tenth of a
    second, and a leaving for good could no longer be said. In the harbour, with a stand-in
    session: the director's order is held back, so the seat is still held; no seat can be given
    again at that station, and however often the harbour tends it stops nothing; the model is
    told, and leaves for good, which is heard and recorded as its own; only then is the order
    given and the session stopped."""
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    assert d.order().data.get("result") == "done"
    d.tend()
    first = ended.started_and_admitted()
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    b.call("answer", {"text": "Yes."})
    assert b.phase == STATION
    d.tend()
    b.call("stand_by", UNTIL)
    desk = d.s.g.driver.desk
    why = "the watch is relieved"
    with d.s.g.driver.lock:
        said = D.direct(d.world, f"unseat: watcher, {why}", by="the director")
    assert said == D.LAST_WORD_FIRST_WORDS
    given_again = d.order()  # the director gives the seat again at once
    assert given_again.data.get("result") == "refused" and "already" in given_again.text
    for _ in range(5):
        d.tend()
        desk.tend_stand_downs()
    assert first.running and not ended.done.is_set() and director_seats(d.world)
    b.wait = 20.0
    assert TOLD.replace("{reason}", why) in b.call("stand_by", UNTIL)
    b.call("opt_out", {"reason": "Not this game again.", "final": True})
    watcher = d.world.agents["watcher"]
    left = watcher.agent.leavings[-1]
    assert (left.how, left.final) == (OPTED_OUT, True) and watcher.agent.no_return
    assert "by the director" not in watcher.agent.released_reason
    desk.tend_stand_downs()  # nobody is waited for: the order is given, the seat given up
    assert not director_seats(d.world)
    d.tend()
    ended.stopped()  # and only now is its session stopped
    assert not first.running


def test_a_seated_directors_own_order_is_held_back_and_replays_where_the_save_gives_it(tmp_path):
    """The order given by a director at its station, through its own tool: its call is in its
    transcript, and a replay by the transcript makes that call again where the director made
    it. There it must perform nothing, as in play, and answer as it did: the order is given
    where the save's own input gives it, after the station's note. By both roads the log, the
    director's log and the director's own turns are the play's."""
    u = Under(tmp_path)
    w = u.g.world
    script = [reply("", call("world_order", text=ORDER)), Reply()]
    director = seat_director(w, Fake(script, loop=False, when_done=Reply()))
    for _ in range(6):
        if u.desk._stand_downs:
            break
        u.g.driver.tick(EVERY)
    assert u.desk._stand_downs, "the director's order was never held back"
    tick = w.clock.tick
    assert KEY in director_seats(w) and not u.h.agent.released
    results = str([t.content for t in director.turns])
    assert D.LAST_WORD_FIRST_WORDS in results
    assert TOLD.replace("{reason}", REASON) in u.held()
    u.b.serve("journal", {"note": NOTE})
    assert DONE.replace("{reason}", REASON) in u.held()
    u.desk.tend_stand_downs()
    assert u.h.agent.released and w.clock.tick == tick and _note_then_stood_down(u.h)
    u.g.driver.tick(2 * EVERY)
    data = json.loads(json.dumps(w.save()))
    told = u.seat_log()
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert [e.text for e in D.log_of(copy).entries] == told, road
        assert _note_then_stood_down(copy.agents[OFFICER]), road
        assert copy.save()["inputs"] == w.save()["inputs"], road
