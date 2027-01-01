"""The long line's successor: the last word is asked once and never skipped, whoever asks and
however often; the owner's pause is the owner's; and a station told that nothing more is asked
of it is asked nothing more.

From its readers' verdicts on the line's tip (VERDICT-61, the officer's; VERDICT-62, the door's),
each ruled in by the lead on 1 January 2027:

1. **The director's `unseat` said again** while the station is being asked was given AT ONCE:
   the station was stood down before it had read a word. It now waits with the first, and is
   answered in the same words; the station is told once, in the owner's sentence, with the
   reason of the first; the seat is given up once.
2. **The owner's pause.** The clock ran; the order held it; the owner paused the game in the
   wait; when the last word was done the clock started by itself. A hold of the desk's that ends
   gives the clock back as it ran only when every such hold has ended and nobody else has set the
   clock meanwhile.
3. **A spent seat's model** was told "nothing more is asked of you" and stood down only at the
   next minute's look: with the clock held it was given turns after that. It is stood down when
   its last word is done (an input of its own kind, `seat_spent`).
4. **The owner's exit while a director's stand-down is being asked:** the station is let go
   because the game is ending, and is told so in the owner's exit sentences, once; it is not
   asked a second time, and the director's order that waited is not given.

No program of any maker is started and no model asked: the station is a bridge of the tests'.
"""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from test_claude_door import no_real_program  # noqa: E402, F401  (autouse here too)
from test_director import EVERY, call, reply, seat_director  # noqa: E402
from test_directors_last_word import (  # noqa: E402
    DONE,
    KEY,
    NOTE,
    OFFICER,
    ORDER,
    REASON,
    TOLD,
    UNTIL,
    Under,
    _after,
    _note_then_stood_down,
)

from freesail.agents import Fake, remote  # noqa: E402
from freesail.agents import director as D  # noqa: E402
from freesail.agents.model import Reply  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402

OTHER_WORDS = "unseat: officer, I said so already"


def _has_its_last_word(u: Under, reason: str = REASON) -> None:
    """The station is told in the owner's sentence, writes, and is told it is stood down."""
    assert not u.h.agent.released
    told = u.held()
    assert told.startswith(TOLD.replace("{reason}", reason)) and remote.LAST_WORD_HOW in told
    u.b.serve("journal", {"note": NOTE})
    assert not u.h.agent.released
    assert DONE.replace("{reason}", reason) in u.held()


def _the_play_again(w: Any, u: Under) -> None:
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert [e.text for e in D.log_of(copy).entries] == u.seat_log(), road
        assert _note_then_stood_down(copy.agents[OFFICER]), road


# ---------------------------------------------------------------------------
# 1. The order said again
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("second", [ORDER, OTHER_WORDS])
def test_the_directors_order_said_again_waits_with_the_first(tmp_path, second):
    u = Under(tmp_path)
    w, driver = u.g.world, u.g.driver
    driver.tick(60)
    driver.go()
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    # said again, in the same words or in others, while the station is being asked: held too,
    # and answered as the first was; nothing of the World is touched
    assert u.direct(second) == D.LAST_WORD_FIRST_WORDS
    assert not u.h.agent.released and KEY in director_seats(w) and _after(w.inputs) == []
    u.desk.tend_stand_downs()
    assert not u.h.agent.released and not driver.running
    tick = w.clock.tick
    _has_its_last_word(u)  # told once, with the reason of the first
    u.desk.tend_stand_downs()
    assert u.h.agent.released and KEY not in director_seats(w)
    assert u.h.agent.released_reason == f"stood down by the director: {REASON}"
    # the seat is given up ONCE: the second order finds no seat when its turn comes
    # and the save says of the second that it was held and not given
    given = {"tick": tick, "after_last_word": ORDER, "by": "the director"}
    assert _after(w.inputs) == [given, given | {"after_last_word": second, "not_given": True}]
    assert len([t for t in u.seat_log() if t.startswith("Given: unseat")]) == 1
    assert u.desk._stand_downs == [] and driver.running
    driver.hold()
    driver.tick(120)
    _the_play_again(w, u)


@pytest.mark.parametrize("how", ["in one reply", "in the next reply", "in other words"])
def test_a_seated_director_that_repeats_itself_does_not_take_the_last_word_away(tmp_path, how):
    """The officer's reader's scene: a director at its station gives the order twice by its own
    tool. Both times the officer's held call returned "The station is released ...", and never
    the owner's sentence."""
    u = Under(tmp_path)
    w, driver = u.g.world, u.g.driver
    first = call("world_order", text=ORDER)
    again = call("world_order", text=OTHER_WORDS if how == "in other words" else ORDER)
    script = (
        [reply("", first, again)]
        if how != "in the next reply"
        else [reply("", first), reply("", again)]
    )
    director = seat_director(w, Fake(script, loop=False, when_done=Reply()))
    for _ in range(6):
        if len(u.desk._stand_downs) >= 2 or u.h.agent.released:
            break
        driver.tick(EVERY)
    assert len(u.desk._stand_downs) == 2 and not u.h.agent.released
    said = str([t.content for t in director.turns])
    assert said.count(D.LAST_WORD_FIRST_WORDS) == 2 and "given up (" not in said
    _has_its_last_word(u)
    u.desk.tend_stand_downs()
    assert u.h.agent.released and KEY not in director_seats(w)
    assert [bool(e.get("not_given")) for e in _after(w.inputs)] == [False, True]
    assert u.desk._stand_downs == []
    driver.tick(120)
    # (the order given once, and replayed by the acts to the play's digest: carried faults 564
    # and 576 hold with it)
    _the_play_again(w, u)


def test_the_owners_own_unseat_in_the_wait_ends_it_at_once_and_said_twice_is_refused(tmp_path):
    """The owner has the last say, and is asked no reason and no wait: as before. The director's
    order that waited finds no seat, and is not given."""
    u = Under(tmp_path)
    w, driver = u.g.world, u.g.driver
    driver.go()
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    with driver.lock:
        e = w.world_order("unseat: officer", "the owner")
        twice = w.world_order("unseat: officer", "the owner")
    assert e.data["result"] == "done" and u.h.agent.released
    assert twice.data["result"] == "refused" and "holds no seat" in twice.text
    assert u.h.agent.released_reason.startswith("stood down by the director")  # (the order's own)
    u.desk.tend_stand_downs()
    assert u.desk._stand_downs == []
    assert [e.get("not_given") for e in _after(w.inputs)] == [True]
    assert driver.running  # the owner gave an order and set no clock: it goes on as it ran
    driver.hold()


# ---------------------------------------------------------------------------
# 2. The owner's pause
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "owner, runs_after",
    [
        ("says nothing", True),
        ("pauses", False),
        ("pauses and goes on", True),
        ("runs a minute", False),
    ],
)
def test_a_hold_that_ends_gives_the_clock_back_as_the_owner_last_left_it(
    tmp_path, owner, runs_after
):
    u = Under(tmp_path)
    driver = u.g.driver
    driver.go()
    assert u.direct() == D.LAST_WORD_FIRST_WORDS and not driver.running
    if owner.startswith("pauses"):
        driver.hold()
    if owner == "pauses and goes on":
        driver.go()
    if owner == "runs a minute":
        driver.tick(60)  # a count of ticks by hand, which leaves the clock held
    _has_its_last_word(u)
    u.desk.tend_stand_downs()
    assert u.h.agent.released and u.desk._stand_downs == []
    assert driver.running is runs_after
    driver.hold()


def _a_second_hold(u: Under, how: str) -> Any:
    """Another hold of the desk's while the first stands: the order said again in other words,
    or another station's (a stand-in, which this returns to be ended by the test)."""
    if how == "the order again":
        assert u.direct(OTHER_WORDS) == D.LAST_WORD_FIRST_WORDS
        return None
    other = SimpleNamespace(released=False, last_word="asked", kept_until=None, director_seat="")
    with u.desk.lock:
        u.desk._hold_for(u.g.world, [other])  # type: ignore[list-item]
    return other


@pytest.mark.parametrize("second", ["the order again", "another station's hold"])
@pytest.mark.parametrize("owner, runs_after", [("goes on", True), ("pauses", False)])
def test_the_owners_word_between_two_holds_is_what_the_clock_is_given_back_as(
    tmp_path, second, owner, runs_after
):
    """The door's reader's must on 76f915597. The clock runs; the director's order holds it; the
    owner sees the game stand and sets it going (or pauses it, which changes nothing to see);
    a second hold comes and stops it again; the last word is done and every hold ends. The
    clock is as the owner last left it: going, where the owner set it going. (Marked at the
    first hold alone, it stood, and nothing set it going.)"""
    u = Under(tmp_path)
    driver = u.g.driver
    driver.go()
    assert u.direct() == D.LAST_WORD_FIRST_WORDS and not driver.running
    if owner == "goes on":
        driver.go()
        assert driver.running
    else:
        driver.hold()
    other = _a_second_hold(u, second)
    assert not driver.running
    _has_its_last_word(u)
    if other is not None:
        other.last_word = "done"
    u.desk.tend_stand_downs()
    assert u.h.agent.released and u.desk._stand_downs == []
    assert driver.running is runs_after
    driver.hold()


def test_three_holds_and_the_owners_go_before_the_last(tmp_path):
    u = Under(tmp_path)
    driver = u.g.driver
    driver.go()
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    first = _a_second_hold(u, "another station's hold")
    driver.hold()  # the owner pauses; and then thinks better of it
    driver.go()
    third = _a_second_hold(u, "another station's hold")
    assert not driver.running and len(u.desk._stand_downs) == 3
    _has_its_last_word(u)
    first.last_word = "done"
    u.desk.tend_stand_downs()
    assert len(u.desk._stand_downs) == 1 and not driver.running  # one hold still stands
    third.last_word = "done"
    u.desk.tend_stand_downs()
    assert u.desk._stand_downs == [] and driver.running
    driver.hold()


@pytest.mark.parametrize("owner, runs_after", [("goes on", True), ("pauses", False)])
def test_a_hold_ends_while_another_stands_and_the_owner_sets_the_clock_between(
    tmp_path, owner, runs_after
):
    """The first hold ends with the second still standing: nothing is set going. The owner then
    sets the clock, and the second ends: the clock is as the owner set it, whichever way."""
    u = Under(tmp_path)
    driver = u.g.driver
    driver.go()
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    other = _a_second_hold(u, "another station's hold")
    _has_its_last_word(u)
    u.desk.tend_stand_downs()
    assert u.h.agent.released and len(u.desk._stand_downs) == 1 and not driver.running
    if owner == "goes on":
        driver.go()  # the owner's own word, over a hold that still stands: the owner's to give
    else:
        driver.hold()
    other.last_word = "done"
    u.desk.tend_stand_downs()
    assert u.desk._stand_downs == [] and driver.running is runs_after
    driver.hold()


def test_a_fault_that_stops_the_clock_in_the_wait_keeps_it_stopped(tmp_path):
    """A fault between two ticks holds the clock while the last word is awaited: the desk's
    hold, ending, does not set going a clock that a fault has stopped, nor let the fault go."""
    u = Under(tmp_path)
    driver = u.g.driver
    driver.go()
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    with driver.lock:
        driver._held_by(RuntimeError("a round of the driver's own raised"))
    assert driver.fault is not None and not driver.running
    _has_its_last_word(u)
    u.desk.tend_stand_downs()
    assert u.h.agent.released and u.desk._stand_downs == []
    assert not driver.running and driver.fault is not None


def test_a_save_in_the_wait_sets_no_clock(tmp_path):
    u = Under(tmp_path)
    driver = u.g.driver
    driver.go()
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    saved = driver.save("in the wait")
    assert saved.kind == "driver.saved" and not driver.running
    _has_its_last_word(u)
    u.desk.tend_stand_downs()
    assert u.h.agent.released and driver.running  # it ran, nobody set it, and it runs again
    driver.hold()


def test_the_clock_stood_before_the_hold_and_stands_after_it(tmp_path):
    u = Under(tmp_path)
    assert not u.g.driver.running
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    _has_its_last_word(u)
    u.desk.tend_stand_downs()
    assert u.h.agent.released and not u.g.driver.running


def test_the_clock_goes_on_only_when_every_hold_has_ended(tmp_path, monkeypatch):
    """Two holds at once: the first ends and gives its order; the second still waits for a
    station of its own (a stand-in here). The clock stays held until that one has ended too."""
    u = Under(tmp_path)
    driver = u.g.driver
    driver.go()
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    other = SimpleNamespace(released=False, last_word="asked", kept_until=None, director_seat="")
    with u.desk.lock:
        u.desk._hold_for(u.g.world, [other])  # type: ignore[list-item]
    _has_its_last_word(u)
    u.desk.tend_stand_downs()
    assert u.h.agent.released and len(u.desk._stand_downs) == 1
    assert not driver.running  # a hold still stands
    other.last_word = "done"
    u.desk.tend_stand_downs()
    assert u.desk._stand_downs == [] and driver.running
    driver.hold()


# ---------------------------------------------------------------------------
# 3. A spent seat's model, told that nothing more is asked of it
# ---------------------------------------------------------------------------


def test_a_spent_seat_is_stood_down_when_its_last_word_is_done_and_has_no_turn_after(tmp_path):
    """The officer's reader's scene, the clock held throughout as an owner holds it: the station
    was told it was stood down, a word of the captain's then opened its turns again, and it had
    four samples of its two."""
    u = Under(tmp_path, budget="2 samples")
    w = u.g.world
    u.b.wait = 0.0
    u.b.serve("say", {"text": "A word."})
    u.b.serve("stand_by", UNTIL)
    u.desk.tend_stand_downs()
    u.b.wait = 30.0
    why = "the director's budget of 2 samples is spent"
    _has_its_last_word(u, why)
    u.desk.tend_stand_downs()
    assert u.h.agent.released and KEY not in director_seats(w)
    assert not u.g.driver.running  # it stood, and stands
    samples = u.h.agent.samples
    with u.g.driver.lock:
        w.submit("tell the officer: what do you see?")
    u.b.wait = 0.0
    for _ in range(3):
        assert "The station is released" in u.b.serve("say", {"text": "Sir."})
    assert u.h.agent.samples == samples


def test_a_seat_of_hours_within_its_last_minute_is_stood_down_the_same(tmp_path):
    u = Under(tmp_path, budget="1 hours")
    w, driver = u.g.world, u.g.driver
    driver.tick(3600 - 30)
    assert not u.h.agent.released and KEY in director_seats(w)
    u.desk.tend_stand_downs()
    why = "the director's budget of 1 hours is spent"
    _has_its_last_word(u, why)
    tick = w.clock.tick
    u.desk.tend_stand_downs()
    assert u.h.agent.released and w.clock.tick == tick
    assert [e for e in w.inputs if "seat_spent" in e] == [{"tick": tick, "seat_spent": KEY}]
    driver.tick(120)
    _the_play_again(w, u)


def test_a_build_from_before_refuses_a_save_with_a_seat_so_ended(tmp_path, monkeypatch):
    u = Under(tmp_path, budget="2 samples")
    u.b.wait = 0.0
    u.b.serve("say", {"text": "A word."})
    u.b.serve("stand_by", UNTIL)
    u.desk.tend_stand_downs()
    u.b.wait = 30.0
    _has_its_last_word(u, "the director's budget of 2 samples is spent")
    u.desk.tend_stand_downs()
    data = json.loads(json.dumps(u.g.world.save()))
    replay.refuse_unknown(data)
    monkeypatch.setattr(replay, "INPUT_KINDS", replay.INPUT_KINDS - {"seat_spent"})
    with pytest.raises(replay.ReplayRefused):
        replay.refuse_unknown(data)


# ---------------------------------------------------------------------------
# 4. The owner's exit while a director's stand-down is being asked
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("when", ["before it is told", "while it writes"])
def test_the_owners_exit_in_a_directors_stand_down_is_told_in_the_owners_exit_words(tmp_path, when):
    u = Under(tmp_path)
    w = u.g.world
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    if when == "while it writes":
        assert u.held().startswith(TOLD.replace("{reason}", REASON))
        u.b.serve("journal", {"note": NOTE})
    assert u.desk.ask_last_word() == 1  # the one station, asked for both
    assert u.desk.last_words_awaited() == [f"the {OFFICER}"]
    if when == "before it is told":
        told = u.held()
        assert told.startswith(remote.LAST_WORD_WORDS) and remote.LAST_WORD_HOW in told
        assert "director" not in told
        u.b.serve("journal", {"note": NOTE})
    assert u.held() == remote.LAST_WORD_DONE  # let go for the owner's exit, and told so
    assert u.desk.last_words_awaited() == []
    assert u.desk.ask_last_word() == 0  # never a second time
    assert u.desk.stand_down_asked() == 1
    # let go because the game was closed (package 152's words for it, and what it held is
    # held over for the same model), and not for the director's reason
    assert u.h.agent.released and u.h.agent.released_reason == "the game was closed"
    assert u.h.agent.let_go == "game closed" and REASON not in u.h.agent.released_reason
    assert NOTE in [e.text for e in u.h.journal.entries][-2]
    # the director's order that waited is not given: the game is ending
    u.desk.tend_stand_downs()
    assert u.desk._stand_downs == []
    assert [e.get("not_given") for e in _after(w.inputs)] == [True]


# ---------------------------------------------------------------------------
# 5. Two guards the officer's reader found held by no test (its should 3)
# ---------------------------------------------------------------------------


def test_an_order_held_back_is_not_given_in_another_game_begun_meanwhile(tmp_path):
    """The order waits; the owner begins another game in the wait. Nothing of the old game is
    given to the new one, and nothing of it is written there."""
    from test_mcp_server import frigate_world

    u = Under(tmp_path)
    old, driver = u.g.world, u.g.driver
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    new = frigate_world()
    driver.replace_world(new)
    inputs = len(new.inputs)
    u.desk.tend_stand_downs()
    assert u.desk._stand_downs == []  # over at once: it does not wait out its two minutes
    assert len(new.inputs) == inputs and _after(old.inputs) == []
    assert not driver.running  # a game taken up is held, and the old hold starts no clock


def test_a_station_taken_again_is_given_its_last_word_again(tmp_path):
    """Stood down by the director with its last word, seated again and taken again at the same
    door: a second stand-down is a last word of its own. (The desk's line that takes the
    first's mark off a seat taken again is a second guard, and this test does not hold it: a
    taking after a release makes a new seat at the desk by every road played here.)"""
    u = Under(tmp_path)
    w = u.g.world
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    _has_its_last_word(u)
    u.desk.tend_stand_downs()
    assert u.h.agent.released and KEY not in director_seats(w)
    with u.g.driver.lock:
        e = w.world_order(f"seat: {u.h.model_name} as officer for 20 samples", "the director")
    assert e.data["result"] == "done", e.text
    u.b = u.bridge()  # (a bridge whose station was released takes none again: a new one)
    u.b.serve("state", {})
    u.b.serve("stand_by", UNTIL)
    assert not u.h.agent.released and director_seats(w)[KEY].get("admitted") is not None
    u.b.wait = 30.0
    again = "the watch is over a second time"
    assert u.direct(f"unseat: officer, {again}") == D.LAST_WORD_FIRST_WORDS
    assert not u.h.agent.released
    assert u.held().startswith(TOLD.replace("{reason}", again))


def test_an_order_given_after_the_owner_ran_the_game_on_replays_held_where_it_was_said(tmp_path):
    """A seated director's order is held; the owner runs a minute by hand in the wait; the
    station then has its last word and the order is given, a minute after it was said. The save
    says where it was said, and a replay holds it back there."""
    u = Under(tmp_path)
    w, driver = u.g.world, u.g.driver
    seat_director(
        w, Fake([reply("", call("world_order", text=ORDER))], loop=False, when_done=Reply())
    )
    for _ in range(6):
        if u.desk._stand_downs:
            break
        driver.tick(EVERY)
    said = w.clock.tick
    assert len(u.desk._stand_downs) == 1 and not u.h.agent.released
    driver.tick(60)
    assert not u.h.agent.released
    _has_its_last_word(u)
    u.desk.tend_stand_downs()
    assert u.h.agent.released
    (given,) = _after(w.inputs)
    assert (given["tick"], given["said"]) == (said + 60, said)
    driver.tick(120)
    _the_play_again(w, u)


# ---------------------------------------------------------------------------
# 6. Where this line meets package 152's (a word to leave; a game replaced or ended)
# ---------------------------------------------------------------------------

from test_mcp_server import frigate_world  # noqa: E402

from freesail.agents.agent import OPT_OUT_TOKEN  # noqa: E402
from freesail.ui import server  # noqa: E402


def _leaves(u: Under, how: str) -> str:
    u.b.wait = 0.0
    if how == "plain":
        return u.b.serve("stand_down", {"note": "I go of my own word."})
    if how == "for good":
        return u.b.serve("opt_out", {"reason": "Not this game again.", "final": True})
    return u.b.serve("say", {"text": OPT_OUT_TOKEN})


@pytest.mark.parametrize("how", ["plain", "for good", "the token"])
@pytest.mark.parametrize("when", ["told", "not yet told"])
def test_a_model_asked_for_its_last_word_that_answers_with_a_word_to_leave(tmp_path, how, when):
    """Its leaving is its own, at once, and never the director's; the desk's wait ends with it;
    the director's order is then given, finds its seat, gives it up and stands nobody down."""
    u = Under(tmp_path)
    w = u.g.world
    u.g.driver.tick(60)
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    if when == "told":
        assert u.held().startswith(TOLD.replace("{reason}", REASON))
    said = _leaves(u, how)
    assert "by the director" not in said and u.h.agent.released
    left = u.h.agent.leavings[-1]
    assert "the director" not in u.h.agent.released_reason and left.by != "the director"
    assert u.h.agent.no_return is (how == "for good")
    assert KEY in director_seats(w) and len(u.desk._stand_downs) == 1
    u.desk.tend_stand_downs()
    assert KEY not in director_seats(w) and u.desk._stand_downs == []
    assert [bool(e.get("not_given")) for e in _after(w.inputs)] == [False]
    assert "the director" not in u.h.agent.released_reason
    u.g.driver.tick(120)
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert [e.text for e in D.log_of(copy).entries] == u.seat_log(), road


@pytest.mark.parametrize("how", ["for good", "the token", "plain"])
def test_a_spent_seat_stood_down_at_its_last_word_whose_model_then_leaves(tmp_path, how):
    """Nothing is refused. A withdrawal after the stand-down is kept as the model's own, in the
    trunk's own words for a station already released; a plain stand-down finds nothing to
    stand down from."""
    u = Under(tmp_path, budget="2 samples")
    u.b.wait = 0.0
    u.b.serve("say", {"text": "A word."})
    u.b.serve("stand_by", UNTIL)
    u.desk.tend_stand_downs()
    u.b.wait = 30.0
    why = "the director's budget of 2 samples is spent"
    _has_its_last_word(u, why)
    u.desk.tend_stand_downs()
    assert u.h.agent.released and u.h.agent.leavings[-1].by == "the director"
    said = _leaves(u, how)
    if how == "plain":
        assert said.startswith(f"The station is released: stood down by the director: {why}")
        assert u.h.agent.leavings[-1].by == "the director" and not u.h.agent.no_return
    else:
        assert said.startswith("The station was already released; your leaving is now kept as")
        assert u.h.agent.leavings[-1].by != "the director"
        assert u.h.agent.no_return is (how == "for good")
    assert u.h.agent.released_reason == f"stood down by the director: {why}"


@pytest.mark.parametrize("when", ["told", "not yet told"])
def test_another_game_begun_while_a_directors_stand_down_waits(tmp_path, when):
    """Nothing of the waiting order is given or written in either game; the old game's station
    and seat are as they stood; the hold is over at once; and the model's next call is
    answered in package 152's words, with the ways to leave."""
    u = Under(tmp_path)
    old, h = u.g.world, u.h
    u.g.driver.go()
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    if when == "told":
        assert u.held().startswith(TOLD.replace("{reason}", REASON))
    new = frigate_world(seed=11)
    u.g.driver.replace_world(new)
    u.desk.tend_stand_downs()
    assert u.desk._stand_downs == [] and not u.g.driver.running
    assert not h.agent.released and KEY in director_seats(old)
    assert _after(old.inputs) == [] and not new.inputs
    u.b.wait = 0.0
    # the NEW game's exit does not wait for the old game's officer (the door's reader's
    # should, VERDICT-71: left marked as asked, it was waited for two minutes)
    assert u.desk.last_words_awaited() == []
    assert u.desk.ask_last_word() == 0 and u.desk.last_words_awaited() == []
    told = u.b.serve("stand_by", UNTIL)
    assert told.startswith("Your call to stand_by was not run: the game holds no station")
    assert "stand_down or opt_out" in told and OPT_OUT_TOKEN in told


def test_the_game_ended_at_the_harbour_while_a_directors_stand_down_waits(tmp_path, monkeypatch):
    """The owner's exit road: the station is let go as a game closed (package 152's rule), what
    it held is held over for the same model, and the director's order is kept in the old game
    as held and not given."""
    monkeypatch.setattr(server, "LAST_WORDS_WAIT_S", 0.3)
    u = Under(tmp_path)
    old, h = u.g.world, u.h
    assert u.direct() == D.LAST_WORD_FIRST_WORDS
    r = u.g.http.post("/api/harbour/end", json={"lose_unsaved": True})
    assert r.status_code == 200, r.text
    assert h.agent.released and h.agent.released_reason == "the game was closed"
    assert h.agent.let_go == "game closed" and h.agent.held_over
    assert KEY in director_seats(old)
    assert [e.get("not_given") for e in _after(old.inputs)] == [True]
    u.desk.tend_stand_downs()
    assert u.desk._stand_downs == []
    u.b.wait = 0.0
    told = u.b.serve("stand_by", UNTIL)
    assert "the game its station was in has been ended, and no game is in play" in told


from test_claude_door import started  # noqa: E402, F401
from test_director_door import Ended, directed_harbour  # noqa: E402, F401

from freesail.agents.remote import STATION  # noqa: E402


def test_a_session_the_harbour_started_has_its_last_word_and_is_then_stopped(
    directed_harbour,  # noqa: F811
    monkeypatch,
):
    """A director's seat through a command-line agent, its session started by the harbour (a
    stand-in): the director's order is held back; the session is told, writes, and is told it
    is stood down; the order is given; and only then does the harbour stop the session, by
    its own road for a session it started (package 152's)."""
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
    for _ in range(3):
        d.tend()
        desk.tend_stand_downs()
    assert first.running and not ended.done.is_set() and director_seats(d.world)
    b.wait = 20.0
    assert TOLD.replace("{reason}", why) in b.call("stand_by", UNTIL)
    b.call("journal", {"note": NOTE})
    assert DONE.replace("{reason}", why) in b.call("stand_by", UNTIL)
    assert first.running and director_seats(d.world)  # not yet: the desk gives the order
    desk.tend_stand_downs()
    watcher = d.world.agents["watcher"]
    assert not director_seats(d.world) and watcher.agent.released
    assert watcher.agent.released_reason == f"stood down by the director: {why}"
    assert NOTE in [e.text for e in watcher.journal.entries][-2]
    d.tend()
    ended.stopped()  # and only now is its session stopped
    assert not first.running


# ---------------------------------------------------------------------------
# 7. A game saved while a director's order waits (the officer's reader's should, VERDICT-68)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("opened", ["by its checkpoint", "by its journal alone"])
def test_a_game_saved_while_a_seated_directors_order_waits_opens_with_nothing_given(
    tmp_path, opened
):
    """A seated director's order is that station's act, and a replay gives an act where it was
    said unless the save says it was held. Saved in the wait, the save had no word of it: opened
    without its checkpoint, the order was given where it was said, the station released and the
    seat gone. The save now says which orders wait; a replay holds them back; and a game read
    from such a save tells the director, once, that its order waits no more."""
    import argparse

    from test_directors_last_word import _waiting

    from freesail.ui import console

    u = Under(tmp_path)
    w, driver = u.g.world, u.g.driver
    seat_director(
        w, Fake([reply("", call("world_order", text=ORDER))], loop=False, when_done=Reply())
    )
    for _ in range(6):
        if u.desk._stand_downs:
            break
        driver.tick(EVERY)
    said = w.clock.tick
    assert len(u.desk._stand_downs) == 1 and not u.h.agent.released
    assert _waiting(w.inputs) == [
        {"tick": said, "after_last_word": ORDER, "waits": True, "by": _waiting(w.inputs)[0]["by"]}
    ]
    assert _after(w.inputs) == []
    path = tmp_path / "saved" / "in-the-wait.json"
    path.parent.mkdir()
    with driver.lock:
        replay.save_to_file(w, path)
        data = json.loads(json.dumps(w.save()))
    # a replay of it, by either road: held back where it was said, and nothing given
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert KEY in director_seats(copy) and not copy.agents[OFFICER].agent.released, road
    # opened to be played on: the director is told, once
    if opened == "by its journal alone":
        alone = tmp_path / "alone"
        alone.mkdir()
        (alone / path.name).write_bytes(path.read_bytes())
        path = alone / path.name
    args = argparse.Namespace(load=str(path), until=None, replay_anyway=False, scenario=None)
    back, _scenario = console.start_world(args)
    assert back.load_report.how == ("checkpoint" if opened == "by its checkpoint" else "replay")
    assert KEY in director_seats(back) and not back.agents[OFFICER].agent.released
    (closed,) = _after(back.inputs)
    assert closed["not_given"] and closed["at_load"] and closed["said"] == said
    log = [e.text for e in D.log_of(back).entries]
    assert log[-1] == f"Held when the game was saved, and not given: {ORDER}"
    told = D.WAITS_NO_MORE_WORDS.format(order=ORDER)
    assert D.seated(back).agent.notices[-1] == told
    assert D.waits_no_more(back) == []  # told once
    # and that game, played on and saved, replays to itself by both roads
    back.run(120)
    again = json.loads(json.dumps(back.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(again)), ship_factory, road=road)
        assert copy.log.digest() == back.log.digest(), road
        assert [e.text for e in D.log_of(copy).entries] == [
            e.text for e in D.log_of(back).entries
        ], road
