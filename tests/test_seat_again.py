"""Carried fault 526, pieces 1 and 2: `seat again: <station or ship>`, the director's own.

Standard cases 17 and 18 are an ordinary save and reload in the middle of a story. A director's
seat held through a command-line agent's session came out of one with no session, since a game
read from a save starts none (truth 7-987, which stays), and the director's only way back was
`unseat:` then `seat:`: a seat of the voyage spent on each reload, and until carried fault 547
a budget begun whole again. The same for a session that ended of itself.

The owner's leave (31 December 2026): the director may have a seat's session started again
without the owner, within the grant and the door's switch, and it is not a new seat of the
voyage. What this file holds:

1. **The order on the World**: a held seat of a command-line door is given a number no session
   had; no seat of the voyage is counted; the save holds it as an input of its own kind, a
   replay holds the seat the same and a build from before refuses the save in words; the
   refusals.
2. **A seat ended by its door's drop is kept in the director's book** and offered at the same
   leave: held again as it stood, counted on from where it stood (in samples and in hours),
   said in the director's budget line; a station left by the model's own word is not kept.
3. **In the harbour, with a stand-in session**: the standard case played through (a seat
   admitted, the game saved and read again, nothing started by the harbour itself, the
   director's order, the fresh session taken again under the seat); a session ended of
   itself; and no second session beside one that runs.

No program of any maker is started by any test here: the door's program is the stand-in of
`tests/test_claude_door.py`, a script of the tests' own.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_agent_api import WEIGHTS, Game, _door, _granted, _reply  # noqa: E402
from test_claude_door import (  # noqa: E402
    LINE_WAIT_S,
    no_real_program,  # noqa: F401  (autouse here too: no test can find a real program)
    started,  # noqa: F401
)
from test_director_door import (  # noqa: E402
    DECLINED,
    SEATED,
    UNASKED,
    Directed,  # noqa: F401
    Ended,
    _seat,
    _world,
    directed_harbour,  # noqa: F401
)

from freesail.agents import consent  # noqa: E402
from freesail.agents import director as D  # noqa: E402
from freesail.agents.remote import STATION  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.ui import harbour as harbour_mod  # noqa: E402
from freesail.world import seats  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402

AGAIN = "seat again: lookout"


def _again(w: Any, words: str = AGAIN) -> Any:
    return w.world_order(words, "the director")


def _agains(inputs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [e["seat_again"] for e in inputs if "seat_again" in e]


# ---------------------------------------------------------------------------
# 1. The order on the World
# ---------------------------------------------------------------------------


def test_a_held_seat_is_given_a_number_no_session_had_and_no_seat_of_the_voyage_is_counted(
    tmp_path,
):
    w = _world(tmp_path)
    assert _seat(w, SEATED, "codex").data.get("result") == "done"
    (key,) = w.director_seats
    assert w.director_seats[key]["number"] == 1 and w.director_seats_made == 1
    held = dict(w.director_seats[key])
    e = _again(w)
    assert e.data.get("result") == "done", e.text
    assert "its session is to be started again" in e.text and "as MCP seat 2" in e.text
    assert seats.NO_NEW_SEAT_WORDS in e.text
    # the same seat, and nothing else of it but how often it was started again, and where its
    # station stood when it was (nobody has been at it: the rule of once reads that)
    assert w.director_seats[key] == held | {"number": 2, "again": 1, "started": [0, 0]}
    assert "started again 1 time" in D.budget_words(w)
    assert w.director_seats_made == 1 and w.director_seats_again == 1
    assert _agains(w.inputs) == [{"seat": key, "number": 2}]
    # the number is never one a session had: a new seat after it is the third
    assert w.world_order("unseat: lookout", "the director").data.get("result") == "done"
    assert _seat(w, SEATED, "codex").data.get("result") == "done"
    assert w.director_seats[key]["number"] == 3 and w.director_seats_made == 2


def test_the_voyages_seats_spent_do_not_refuse_it_where_a_new_seat_is_refused(tmp_path):
    """The whole of the owner's leave: with the seats of the voyage spent, `seat:` is refused
    and `seat again:` is not."""
    w = _world(tmp_path, seats_in_voyage=1)
    assert _seat(w, SEATED, "codex").data.get("result") == "done"
    assert _again(w).data.get("result") == "done"
    assert w.director_seats_made == 1
    # THE OWNER's PURSE (the officer's reader's edge; the lead's ruling): a seat no session has
    # ever joined is started again ONCE, and not a second time: each start of a command-line
    # session costs the owner's key its opening, and six orders had made seven sessions
    twice = _again(w)
    assert twice.data.get("result") == "refused", twice.text
    assert "has not yet been admitted" in twice.text and "started again once already" in twice.text
    assert w.director_seats_again == 1 and len(_agains(w.inputs)) == 1
    (held,) = w.director_seats.values()
    assert held["number"] == 2 and held["again"] == 1
    assert w.world_order("unseat: lookout", "the director").data.get("result") == "done"
    refused = _seat(w, SEATED, "codex")
    assert refused.data.get("result") == "refused" and "in this voyage are spent" in refused.text


def test_the_save_holds_the_order_as_an_input_of_its_own_and_a_replay_holds_the_seat_the_same(
    tmp_path,
):
    w = _world(tmp_path)
    assert _seat(w, SEATED, "codex").data.get("result") == "done"
    w.run(60)
    assert _again(w).data.get("result") == "done"
    w.run(60)
    data = json.loads(json.dumps(w.save()))
    (entry,) = [e for e in data["inputs"] if "seat_again" in e]
    # nothing of a session, a program or an account: the seat's key and its number
    assert set(entry) == {"tick", "seat_again"} and set(entry["seat_again"]) == {"seat", "number"}
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert copy.director_seats == w.director_seats, road
        assert (copy.director_seats_made, copy.director_seats_again) == (1, 1), road
        assert copy.save()["inputs"] == w.save()["inputs"], road
        assert copy.log.digest() == w.log.digest(), road
        told = [
            [e.text for e in D.log_of(x).entries if e.kind == "director.seat"] for x in (copy, w)
        ]
        assert told[0] == told[1] and "The seat again:" in told[1][-1], road


def test_a_build_from_before_this_order_refuses_such_a_save_in_words(tmp_path, monkeypatch):
    """The build before knew no `seat again:`: it would have replayed the order to a refusal
    for its form, and loaded another game with not a word. By the input's kind it refuses the
    save in words, by its own rule."""
    w = _world(tmp_path)
    assert _seat(w, SEATED, "codex").data.get("result") == "done"
    before = json.loads(json.dumps(w.save()))
    assert _again(w).data.get("result") == "done"
    data = json.loads(json.dumps(w.save()))
    replay.refuse_unknown(data)  # this build knows it
    monkeypatch.setattr(replay, "INPUT_KINDS", replay.INPUT_KINDS - {"seat_again"})
    with pytest.raises(replay.ReplayRefused) as refused:
        replay.refuse_unknown(data)
    assert "It cannot be opened here" in " ".join(refused.value.report.words)
    replay.refuse_unknown(before)  # and a save with no such order in it is opened as before


def test_what_the_order_is_refused_for_in_words(tmp_path):
    w = _world(tmp_path)
    # no seat there, held or ended
    e = _again(w)
    assert e.data.get("result") == "refused" and "has no seat at" in e.text
    assert "a new seat is given by 'seat:'" in e.text
    # a seat of the game's own door, held: the harbour starts that door itself
    assert _seat(w, SEATED).data.get("result") == "done"
    e = _again(w)
    assert e.data.get("result") == "refused" and "its door is the API door" in e.text
    assert w.director_seats_again == 0 and _agains(w.inputs) == []
    assert w.world_order("unseat: lookout", "the director").data.get("result") == "done"
    # the grant no longer names the model
    assert _seat(w, SEATED, "codex").data.get("result") == "done"
    w.scenario.director["models"] = [UNASKED, DECLINED]
    e = _again(w)
    assert e.data.get("result") == "refused" and "grant does not name" in e.text
    # a no put on record since the seat was held
    w.scenario.director["models"] = [SEATED, UNASKED, DECLINED]
    consent.Record(SEATED, "a test runtime", "2026-12-31", consent.NO, answer="No.").write(
        Path(w.consent_records_dir)
    )
    e = _again(w)
    assert e.data.get("result") == "refused"
    assert "the director seats no model whose yes does not stand" in e.text
    (held,) = w.director_seats.values()
    assert held["number"] == 2 and w.director_seats_again == 0  # nothing done by a refusal


def test_a_seat_on_another_ship_is_named_by_her_name_or_by_its_station(tmp_path):
    """`seat again: <ship>` where the director has one seat on her; by its station where there
    are two, and the refusal says which there are."""
    from test_director import put

    w = _world(tmp_path, seats=3)
    put(w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth")
    e = w.world_order(f"seat: {SEATED} as captain of X for 5 samples via codex", "the director")
    assert e.data.get("result") == "done", e.text
    assert _again(w, "seat again: X").data.get("result") == "done"
    assert w.director_seats["ship-1"]["number"] == 2
    assert seats.again_order(w, "ship-1", w.director_seats["ship-1"]) == "seat again: captain of X"
    # (by its station too: the same seat, which no session has joined, so not a second time)
    twice = _again(w, "seat again: captain of X")
    assert twice.data.get("result") == "refused" and "captain of X has not yet been" in twice.text
    assert w.director_seats["ship-1"]["number"] == 2 and w.director_seats_made == 1
    e = w.world_order(
        f"seat: {SEATED} as officer of the watch of X for 5 samples via codex", "the director"
    )
    assert e.data.get("result") == "done", e.text
    e = _again(w, "seat again: X")
    assert e.data.get("result") == "refused" and "more than one seat on X" in e.text
    assert "say which by its station" in e.text
    assert _again(w, "seat again: officer of the watch of X").data.get("result") == "done"
    assert w.director_seats["ship-1/officer of the watch"]["number"] == 4


# ---------------------------------------------------------------------------
# 2. A seat ended by its door's drop, kept in the director's book
# ---------------------------------------------------------------------------

KEY = "own/officer of the watch"
OFFICER = "seat again: officer of the watch"


def _seated(tmp_path: Path, budget: str, seats_at_once: int = 2) -> tuple[Game, dict[str, Any]]:
    g = Game(tmp_path)
    _granted(g, WEIGHTS, seats=seats_at_once)
    e = g.world.world_order(f"seat: {WEIGHTS} as officer for {budget}")
    assert e.data["result"] == "done", e.text
    return g, _door(g, "officer", WEIGHTS)


def _stand_by(g: Game, key: str, times: int, seconds: int = 600) -> None:
    for _ in range(times):
        _reply(g, "officer", key, "", ("stand_by", {"until": "ten minutes"}))
        g.driver.tick(seconds)


def _the_door_drops(g: Game, key: str) -> None:
    """The door goes, by nobody's word, and the minute's keeping of the seats finds it gone."""
    r = g.http.post("/api/agents/officer/release", json={"reason": "the door closed", "key": key})
    assert r.status_code == 200, r.text
    g.driver.tick(120)
    assert KEY not in director_seats(g.world)


def test_a_seat_ended_by_its_doors_drop_is_kept_and_held_again_as_it_stood(tmp_path):
    g, a = _seated(tmp_path, "10 samples")
    _stand_by(g, a["key"], 3)
    officer = g.world.agents["officer of the watch"]
    assert officer.agent.samples == 4
    _the_door_drops(g, a["key"])
    book = seats.ended_seats(g.world)
    assert book[KEY]["used"] == 4 and book[KEY]["model"] == WEIGHTS
    line = D.budget_words(g.world)
    assert "Ended when its session dropped, and yours to start again as it stood" in line
    assert f"{WEIGHTS} as the officer of the watch of" in line and "4 of 10 samples" in line
    e = g.world.world_order(OFFICER, "the director")
    assert e.data.get("result") == "done", e.text
    assert "held again as it stood when its session dropped" in e.text
    assert "(4 of 10 samples)" in e.text and seats.NO_NEW_SEAT_WORDS in e.text
    assert not seats.ended_seats(g.world) and "Ended when" not in D.budget_words(g.world)
    assert g.world.director_seats_made == 1  # no seat of the voyage counted for it
    seat = director_seats(g.world)[KEY]
    assert "used" not in seat and "ended" not in seat and "number" not in seat
    # the door that comes for it is taken again under the seat, never admitted anew
    again = _door(g, "officer", WEIGHTS)
    assert "Taken again under the director's seat: 5 of 10 samples used" in again["words"]
    assert [e["seat_admitted"] for e in g.world.inputs if "seat_admitted" in e] == [
        {"seat": KEY, "samples_at": 0}
    ]
    # and the budget is spent when ITS samples are, not ten more
    _stand_by(g, again["key"], 6)
    assert officer.agent.released and KEY not in director_seats(g.world)
    assert officer.agent.samples <= 10
    assert not seats.ended_seats(g.world)  # stood down for its budget: no drop, nothing kept


def test_the_hours_of_a_seat_kept_are_counted_on_from_where_they_stood(tmp_path):
    """The seat's hours are the hours its session had: the time between the drop and the
    director's order is none of them."""
    g, a = _seated(tmp_path, "2 hours")
    _stand_by(g, a["key"], 1, seconds=3000)
    _the_door_drops(g, a["key"])
    used = seats.ended_seats(g.world)[KEY]["used"]
    assert 3000 <= used <= 3000 + 120
    g.driver.tick(3 * 3600)  # the director is three hours about it
    assert g.world.world_order(OFFICER, "the director").data.get("result") == "done"
    seat = director_seats(g.world)[KEY]
    assert g.world.clock.tick - seat["admitted"] == used
    assert seats.used_words(g.world, KEY, seat).endswith("of 2 hours")
    assert seats.used_words(g.world, KEY, seat).startswith(f"{used / 3600:.1f}")


def test_a_station_left_by_the_models_own_word_is_not_kept_for_the_director(tmp_path):
    """A model's own leaving is its own: the seat that ends with it is not offered again. AND
    IT IS KNOWN THE MOMENT IT IS SAID (the officer's reader's must on df1ed2b95): until this
    test was made to bite it turned the clock two minutes before the order, past the look that
    ends the seat, and so passed while a held seat could be started again in the minute
    between. Here the clock does not move before the first order."""
    g, a = _seated(tmp_path, "10 samples")
    _reply(g, "officer", a["key"], "", ("stand_down", {"note": "I would rather not go on."}))
    tick = g.world.clock.tick
    assert KEY in director_seats(g.world)  # the minute's look has not come: it is in the list
    e = g.world.world_order(OFFICER, "the director")
    assert e.data.get("result") == "refused" and "is not started again" in e.text
    assert f"{WEIGHTS} stood down by its own word" in e.text and g.world.clock.tick == tick
    assert f"({WEIGHTS} stood down by its own word: the seat ends with that" in D.budget_words(
        g.world
    )
    g.driver.tick(120)
    assert KEY not in director_seats(g.world) and not seats.ended_seats(g.world)
    e = g.world.world_order(OFFICER, "the director")
    assert e.data.get("result") == "refused" and "has no seat at" in e.text
    # and no new seat of the director's puts it back at the station it stood down from
    e = g.world.world_order(f"seat: {WEIGHTS} as officer for 5 samples", "the director")
    assert e.data.get("result") == "refused" and "by its own word" in e.text
    assert "the owner may, at a door" in e.text and g.world.director_seats_made == 1


def test_a_seat_kept_is_held_again_only_within_the_grant_and_a_new_seat_there_drops_it(tmp_path):
    g, a = _seated(tmp_path, "10 samples", seats_at_once=1)
    _stand_by(g, a["key"], 1)
    _the_door_drops(g, a["key"])
    # the seats at once: another seat held meanwhile fills the grant
    other = g.world.world_order(f"seat: {WEIGHTS} as lookout for 5 samples")
    assert other.data["result"] == "done", other.text
    e = g.world.world_order(OFFICER, "the director")
    assert e.data.get("result") == "refused" and "seats at once are spent" in e.text
    assert KEY in seats.ended_seats(g.world)  # kept still
    assert g.world.world_order("unseat: lookout").data["result"] == "done"
    # a new seat given at the station: the one that ended is no longer offered
    new = g.world.world_order(f"seat: {WEIGHTS} as officer for 3 samples")
    assert new.data["result"] == "done", new.text
    assert not seats.ended_seats(g.world)
    assert director_seats(g.world)[KEY]["budget"] == 3


def test_the_book_is_in_the_save_and_the_order_after_a_reload_counts_on(tmp_path):
    g, a = _seated(tmp_path, "10 samples")
    _stand_by(g, a["key"], 3)
    _the_door_drops(g, a["key"])
    kept = dict(seats.ended_seats(g.world))
    data = json.loads(json.dumps(g.world.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        assert seats.ended_seats(replay.replay(data, ship_factory, road=road)) == kept, road
    # (the folder as the drivers give it, in words: a checkpoint holds no path of the tests')
    g.world.consent_records_dir = str(g.records)
    saved = g.driver.save("kept")
    assert saved.kind == "driver.saved", saved.text
    back, report = replay.load_report(Path(saved.data["path"]), ship_factory)
    assert report.how == "checkpoint", report.words
    assert seats.ended_seats(back) == kept
    g2 = Game(tmp_path, world=back)
    g2.world.consent_records_dir = g.records
    assert g2.world.world_order(OFFICER, "the director").data.get("result") == "done"
    again = _door(g2, "officer", WEIGHTS)
    assert "Taken again under the director's seat: 5 of 10 samples used" in again["words"]
    assert g2.world.director_seats_made == 1


# ---------------------------------------------------------------------------
# 3. In the harbour, with a stand-in session
# ---------------------------------------------------------------------------

WATCHER = "seat again: watcher"


def _admitted(d: Any, ended: Ended) -> tuple[Any, Any]:
    """The director's seat held, its session started, the model's yes given, the station taken."""
    assert d.order().data.get("result") == "done"
    d.tend()
    door = ended.started_and_admitted()
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    b.call("answer", {"text": "Yes."})
    assert b.phase == STATION
    d.tend()
    return door, b


def _ordered(d: Any, words: str = WATCHER) -> Any:
    """The director's order as its tool gives it: asked of the harbour first, then given."""
    why = D.uncallable_seat(d.world, words)
    if why:
        return why
    with d.s.g.driver.lock:
        return d.world.world_order(words, "the director")


def _a_fresh_session_takes_the_station_again(d: Any, ended: Ended, first: Any) -> None:
    d.s.seen_at.unlink(missing_ok=True)
    d.tend()
    d.tend()
    second = ended.started_and_admitted()
    assert second is not first and (second.by, second.seat_number) == ("the director", 2)
    assert not any("No door was started" in t for t in d.told), d.told
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    assert b.phase == STATION  # no consent conversation a second time: its yes is on record
    (seat,) = director_seats(d.world).values()
    assert (seat["number"], seat["admitted"], seat["samples_at"]) == (2, 0, 0)
    # one admission in the save, the first; one seat of the voyage
    assert len([e for e in d.world.inputs if "seat_admitted" in e]) == 1
    assert d.world.director_seats_made == 1
    assert second.running


def test_the_standard_case_a_save_read_again_in_the_middle_of_a_story(
    directed_harbour,  # noqa: F811
    monkeypatch,
):
    """Standard cases 17 and 18, with a stand-in session. A seat of the director's is admitted
    and its watch kept a while; the game is saved and read again from the harbour's own page.
    The harbour starts nothing of itself, however often it tends (truth 7-987), stops the old
    game's session, and tells the director the order and what is left. The director gives the
    order: a fresh session is started as seat 2 and takes the station again under the seat it
    had, the budget counted on, no seat of the voyage counted."""
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    first, _b = _admitted(d, ended)
    driver = d.s.g.driver
    driver.tick(120)
    used = seats.used_words(d.world, "own/watcher", director_seats(d.world)["own/watcher"])
    saved = driver.save("mid-story")
    assert saved.kind == "driver.saved", saved.text
    r = d.s.g.http.post("/api/harbour/start", json={"load": Path(saved.data["path"]).name})
    assert r.status_code == 200, r.text
    d.world = driver.world
    assert d.world.loaded_from
    told = len(d.told)
    d.tend()
    ended.stopped()  # the old game's session, stopped by the harbour
    for _ in range(5):
        d.tend()
    assert not first.running and [x for x in d.harbour.doors.values() if x.running] == []
    (line,) = d.told[told:]
    assert "A game read from a save starts no session" in line
    assert f"'{WATCHER}' has a fresh session started for this same seat" in line
    assert f"counted on from where it stood ({used})" in line and used.endswith("of 20 samples")
    assert any(f"'{WATCHER}'" in x for x in r.json()["lines"])  # and the one who loaded it
    e = _ordered(d)
    assert not isinstance(e, str) and e.data.get("result") == "done", e
    _a_fresh_session_takes_the_station_again(d, ended, first)
    assert [x["seat_again"] for x in d.world.inputs if "seat_again" in x] == [
        {"seat": "own/watcher", "number": 2}
    ]


def test_a_session_ended_of_itself_is_started_again_by_the_directors_order(
    directed_harbour,  # noqa: F811
    monkeypatch,
):
    """The session's program ends of itself: its station is released by its door's going, the
    director is told the order, and the seat that ends with the station is kept in the book.
    The order holds it again as it stood and the harbour starts a fresh session for it."""
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    first, _b = _admitted(d, ended)
    first.proc.kill()
    first.proc.wait(timeout=LINE_WAIT_S)
    d.tend()
    assert "The session started for MCP seat 1 ended" in d.told[-1]
    assert f"'{WATCHER}' has a fresh session started for this same seat" in d.told[-1]
    with d.s.g.driver.lock:
        d.world.run(120)
    assert not director_seats(d.world) and "own/watcher" in seats.ended_seats(d.world)
    d.tend()
    e = _ordered(d)
    assert not isinstance(e, str) and e.data.get("result") == "done", e
    assert "held again as it stood when its session dropped" in e.text
    _a_fresh_session_takes_the_station_again(d, ended, first)
    assert not ended.done.is_set()  # no stop was run for a session that had ended


def test_the_order_given_at_once_after_a_session_joined_and_dropped_is_done(
    directed_harbour,  # noqa: F811
    monkeypatch,
):
    """The officer's reader's should (VERDICT-68): started again once; that session JOINS, and
    drops; the order is given at once, before the minute's look, with the seat still held: it
    is done, for a session has joined since the last start."""
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    first, _b = _admitted(d, ended)
    first.proc.kill()
    first.proc.wait(timeout=LINE_WAIT_S)
    d.tend()
    with d.s.g.driver.lock:
        d.world.run(120)
    d.tend()
    e = _ordered(d)
    assert not isinstance(e, str) and e.data.get("result") == "done", e
    _a_fresh_session_takes_the_station_again(d, ended, first)
    (second,) = [x for x in d.harbour.doors.values() if x.running]
    second.proc.kill()
    second.proc.wait(timeout=LINE_WAIT_S)
    d.tend()
    assert "own/watcher" in director_seats(d.world)  # the look has not been: still held
    again = d.world.director_seats_again
    e = _ordered(d)
    assert not isinstance(e, str) and e.data.get("result") == "done", e
    assert d.world.director_seats_again == again + 1
    assert director_seats(d.world)["own/watcher"]["number"] == 3


def test_an_admitted_seat_is_started_again_once_until_a_session_has_joined(
    directed_harbour,  # noqa: F811
    monkeypatch,
):
    """The officer's reader's should of VERDICT-61, ruled in (it spends the owner's money): an
    ADMITTED seat whose sessions never join was started again without end, six orders and six
    sessions more. Once since a session last joined: the order said again before one has is
    refused in words, by the director's door and by the owner's own; when a session has joined
    and dropped, the order is the director's to give once more."""
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    first, _b = _admitted(d, ended)
    first.proc.kill()
    first.proc.wait(timeout=LINE_WAIT_S)
    d.tend()
    with d.s.g.driver.lock:
        d.world.run(120)
    assert "own/watcher" in seats.ended_seats(d.world)
    d.tend()
    e = _ordered(d)
    assert not isinstance(e, str) and e.data.get("result") == "done", e
    again = d.world.director_seats_again
    # no session has joined yet, and the order is given again: by the director, by the owner
    for source in ("the director", "the owner"):
        with d.s.g.driver.lock:
            twice = d.world.world_order(WATCHER, source)
        assert twice.data.get("result") == "refused", twice.text
        assert "was started again once already, and none has joined it since" in twice.text
        assert "not started a second time until one has" in twice.text
        assert "'unseat:' gives the seat up" in twice.text
    assert d.world.director_seats_again == again
    (seat,) = director_seats(d.world).values()
    assert seat["number"] == 2 and seat["again"] == 1
    # the session joins: it is the seat's to be started again once more, when that one drops
    _a_fresh_session_takes_the_station_again(d, ended, first)
    (second,) = [x for x in d.harbour.doors.values() if x.running]
    second.proc.kill()
    second.proc.wait(timeout=LINE_WAIT_S)
    d.tend()
    with d.s.g.driver.lock:
        d.world.run(120)
    d.tend()
    e = _ordered(d)
    assert not isinstance(e, str) and e.data.get("result") == "done", e
    assert d.world.director_seats_again == again + 1
    data = json.loads(json.dumps(d.world.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert copy.log.digest() == d.world.log.digest(), road
        assert director_seats(copy) == director_seats(d.world), road
        assert copy.director_seats_again == d.world.director_seats_again, road


def test_no_second_session_is_started_beside_one_that_runs_and_the_switch_is_asked(
    directed_harbour,  # noqa: F811
    monkeypatch,
):
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    first, _b = _admitted(d, ended)
    assert _ordered(d) == "the seat's session is running, and no second is started beside it"
    (seat,) = director_seats(d.world).values()
    assert seat["number"] == 1 and d.world.director_seats_again == 0
    first.proc.kill()
    first.proc.wait(timeout=LINE_WAIT_S)
    d.tend()
    d.switch(False)  # the owner's switch for the door, turned off meanwhile
    refused = _ordered(d)
    assert isinstance(refused, str) and refused == d.harbour.claude_seat_refusal()
    assert d.world.director_seats_again == 0
    d.switch(True)
    assert not isinstance(_ordered(d), str)  # on again, and the session gone: the order is given


def test_a_session_the_owner_stopped_is_the_owners_word_and_not_kept_for_the_director(
    directed_harbour,  # noqa: F811
    monkeypatch,
):
    """The lead's ruling (1 January 2027): the owner's Stop on the harbour's page is the
    owner's word, as a standing down by the owner is. The station is stood down by the owner,
    the seat that ends with it is not kept, the director is told and is not offered the order;
    a new seat within the grant is still the director's."""
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    first, _b = _admitted(d, ended)
    r = d.s.g.http.post(f"/api/harbour/doors/{first.id}/stop")
    assert r.status_code == 200, r.text
    watcher = d.world.agents["watcher"]
    assert watcher.agent.released
    assert watcher.agent.released_reason == "stood down by the owner: the owner stopped its session"
    assert d.told[-1] == harbour_mod._OWNER_STOPPED_WORDS.format(where="at watcher")
    with d.s.g.driver.lock:
        d.world.run(120)
    assert not director_seats(d.world) and not seats.ended_seats(d.world)
    assert "Ended when" not in D.budget_words(d.world)
    refused = _ordered(d)
    assert not isinstance(refused, str) and refused.data.get("result") == "refused"
    assert "has no seat at" in refused.text
    d.tend()
    assert d.order().data.get("result") == "done"  # a new seat, within the grant
    assert d.world.director_seats_made == 2


def test_a_kept_seat_whose_ship_is_lost_is_said_so_in_the_budget_line_and_refused(tmp_path):
    from test_director import put

    w = _world(tmp_path)
    put(w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth")
    kept = {"model": SEATED, "budget": 5, "unit": "samples", "tick": 0, "admitted": 0}
    seats.ended_seats(w)["ship-1"] = kept | {"samples_at": 0, "used": 2, "ended": 60}
    line = seats.spending_words(w)
    assert f"{SEATED} as captain of X, 2 of 5 samples." in line and "lost" not in line
    w.vessels.find("X").done = True
    line = seats.spending_words(w)
    assert "2 of 5 samples (her ship is lost: it cannot be started again)" in line
    e = _again(w, "seat again: captain of X")
    assert e.data.get("result") == "refused", e.text


# ---------------------------------------------------------------------------
# 4. A leaving is known the moment it is said (the officer's reader's must on df1ed2b95)
# ---------------------------------------------------------------------------


def _opts_out(d: Any, b: Any, door: Any) -> None:
    b.call("opt_out", {"reason": "I do not want this."})


def _stands_down(d: Any, b: Any, door: Any) -> None:
    b.call("stand_down", {"note": "I would rather not go on."})


def _the_captain_stands_it_down(d: Any, b: Any, door: Any) -> None:
    with d.s.g.driver.lock:
        d.world.submit("stand down the watcher")


def _the_owner_stops_it(d: Any, b: Any, door: Any) -> None:
    assert d.s.g.http.post(f"/api/harbour/doors/{door.id}/stop").status_code == 200


LEFT = {
    "its own opt_out": (_opts_out, "left the game by its own word"),
    "its own stand-down": (_stands_down, "stood down by its own word"),
    "the captain's order": (_the_captain_stands_it_down, "stood down by the captain"),
    "the owner's Stop": (_the_owner_stops_it, "stood down by the owner"),
}


@pytest.mark.parametrize("by", list(LEFT))
def test_a_station_left_by_a_word_is_known_at_once_and_nothing_starts_it_again(
    directed_harbour,  # noqa: F811
    monkeypatch,
    by,
):
    """The reader's three scenes and the owner's Stop, in the harbour with a stand-in session
    of a command-line door, THE CLOCK HELD THROUGHOUT: the station is left by a word and, in
    the same tick, its session's program ends. Until the minute's look the seat is still in
    the list. The harbour's telling does not offer `seat again:` and says how the station was
    left; the order is refused in words; the budget line says it; however often the harbour
    tends, no session is started. When the look has come, no new seat of the director's opens
    the consent question for a model that said it would not go on, or puts back one that stood
    down; a station the captain or the owner stood down is the director's to seat anew."""
    leave, how = LEFT[by]
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    first, b = _admitted(d, ended)
    tick = d.world.clock.tick
    leave(d, b, first)
    watcher = d.world.agents["watcher"]
    assert watcher.agent.released and director_seats(d.world)  # the look has not come
    if first.running:
        first.proc.kill()  # the session's program ends, in the same tick
        first.proc.wait(timeout=LINE_WAIT_S)
    d.tend()
    told = " ".join(d.told)
    assert "has a fresh session started" not in told, told  # never offered
    if by != "the owner's Stop":
        assert "ended" in d.told[-1] and "was left by a word" in d.told[-1] and how in d.told[-1]
    refused = _ordered(d)
    assert not isinstance(refused, str) and refused.data.get("result") == "refused"
    assert "is not started again" in refused.text and how in refused.text
    assert how in D.budget_words(d.world) and "the seat ends with that" in D.budget_words(d.world)
    for _ in range(5):
        d.tend()
    assert [x for x in d.harbour.doors.values() if x.running] == [] and len(d.harbour.doors) == 1
    assert d.world.clock.tick == tick and d.world.director_seats_again == 0
    with d.s.g.driver.lock:
        d.world.run(120)  # the minute's look: the seat ends, and nothing is kept
    assert not director_seats(d.world) and not seats.ended_seats(d.world)
    d.tend()
    anew = d.order()  # a new seat of the director's for the same model at that station
    result = anew if isinstance(anew, str) else anew.data.get("result")
    if by in ("its own opt_out", "its own stand-down"):
        assert result == "refused" and "by its own word" in anew.text, anew
        for _ in range(3):
            d.tend()
        assert [x for x in d.harbour.doors.values() if x.running] == []
    else:
        assert result == "done", anew


# ---------------------------------------------------------------------------
# 5. The officer's reader's second word on df1ed2b95: a seat held again WAITS for its session;
#    a door on the owner's key is never admitted outside the seat's budget; and the book's
#    entry is over once the station is taken or left again
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("road", ["kept in the book", "still in the list"])
def test_a_seat_held_again_waits_for_its_session_however_long_the_clock_runs(
    directed_harbour,  # noqa: F811
    monkeypatch,
    road,
):
    """Must 2. The seat held again comes back admitted, its station released as the drop left
    it; the minute's look read that as an ending and ended the seat a minute after the order,
    stopped the fresh session, and its bridge was told that its launch had no station. No
    test turned the clock between the order and the session's coming. Here it is turned two
    minutes, and then ten: the seat is held and waits, its session runs, and the bridge that
    comes takes the station again under it. By both roads of the order: a seat kept in the
    book, and one still in the list (its session ended and the order given within the minute)."""
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    first, _b = _admitted(d, ended)
    first.proc.kill()
    first.proc.wait(timeout=LINE_WAIT_S)
    d.tend()
    if road == "kept in the book":
        with d.s.g.driver.lock:
            d.world.run(120)
        assert "own/watcher" in seats.ended_seats(d.world)
    e = _ordered(d)
    assert not isinstance(e, str) and e.data.get("result") == "done", e
    d.s.seen_at.unlink(missing_ok=True)
    d.tend()
    d.tend()
    second = ended.started_and_admitted()
    assert second.seat_number == 2
    for seconds in (120, 600):
        with d.s.g.driver.lock:
            d.world.run(seconds)
        d.tend()
        assert "own/watcher" in director_seats(d.world), seconds
        assert not seats.ended_seats(d.world) and second.running, seconds
    assert not ended.done.is_set()  # and nothing stopped its session
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    assert b.phase == STATION
    assert len([x for x in d.world.inputs if "seat_admitted" in x]) == 1
    assert d.world.director_seats_made == 1


def test_a_seat_of_the_api_door_held_again_waits_and_its_door_is_admitted_under_its_budget(
    tmp_path,
):
    """The same for a seat of the API door, whose door runs on the owner's key: held again, the
    clock turned two minutes and ten, and the door that comes is taken again under the seat,
    its samples counted on. (The reader saw it take the station with no budget at all, the
    seat having gone back to the book at the minute.)"""
    g, a = _seated(tmp_path, "10 samples")
    _stand_by(g, a["key"], 3)
    _the_door_drops(g, a["key"])
    assert g.world.world_order(OFFICER, "the director").data.get("result") == "done"
    for seconds in (120, 600):
        g.driver.tick(seconds)
        assert KEY in director_seats(g.world) and not seats.ended_seats(g.world), seconds
    again = _door(g, "officer", WEIGHTS, door="api")
    assert "Taken again under the director's seat: 5 of 10 samples used" in again["words"]
    assert len([e for e in g.world.inputs if "seat_admitted" in e]) == 1


def test_a_door_on_the_owners_key_is_not_admitted_outside_a_kept_seats_budget(tmp_path):
    """The owner's purse. A seat that dropped is in the book; a door of the API, which spends
    the owner's key, asks for that station for that model. It took the station with NO budget,
    its samples counted by nothing. It is refused in words that name the order; when the order
    has held the seat again it is admitted under the budget, counted on."""
    from freesail.agents import remote

    g, a = _seated(tmp_path, "10 samples")
    _stand_by(g, a["key"], 3)
    _the_door_drops(g, a["key"])
    r = g.http.post("/api/agents/officer", json={"model_name": WEIGHTS, "door": "api"})
    assert r.status_code == 409, r.text
    assert r.json()["detail"] == remote.KEPT_SEAT_WORDS.format(
        model=WEIGHTS, station="officer of the watch"
    )
    assert g.world.agents["officer of the watch"].agent.released
    assert g.world.world_order(OFFICER, "the director").data.get("result") == "done"
    again = _door(g, "officer", WEIGHTS, door="api")
    assert "Taken again under the director's seat: 5 of 10 samples used" in again["words"]


LEFT_AGAIN = {
    "its own stand-down": ("stand_down", {"note": "I would rather not go on."}),
    "its own opt_out": ("opt_out", {"reason": "I do not want this."}),
    "the captain's order": None,
}


@pytest.mark.parametrize("by", list(LEFT_AGAIN))
def test_the_owners_own_seating_is_never_refused_and_the_kept_seat_is_over_with_it(tmp_path, by):
    """The second road of must 1, and the owner's own act. A seat dropped and is kept. The
    owner seats the same model at that station at a chat door, which spends nothing of the
    key: it is never refused for the book's entry, and is admitted with no seat. From that
    moment the kept seat is not offered and not to be had; the station is then left by a word
    (the model's own, or the captain's), with the clock not moved: still not offered, the order
    refused; and at the minute's look the entry is gone from the book."""
    g, a = _seated(tmp_path, "10 samples")
    _stand_by(g, a["key"], 1)
    _the_door_drops(g, a["key"])
    assert "Ended when its session dropped" in D.budget_words(g.world)
    owned = _door(g, "officer", WEIGHTS)  # the owner's own seating, at a chat door
    assert "director's seat" not in owned["words"]
    officer = g.world.agents["officer of the watch"]
    assert not officer.agent.released and KEY not in director_seats(g.world)
    assert "Ended when" not in D.budget_words(g.world)  # not offered while another act holds it
    call = LEFT_AGAIN[by]
    if call is None:
        assert g.world.submit("stand down the officer of the watch") is not None
    else:
        _reply(g, "officer", owned["key"], "", call)
    assert officer.agent.released
    tick = g.world.clock.tick
    assert "Ended when" not in D.budget_words(g.world)
    e = g.world.world_order(OFFICER, "the director")
    assert e.data.get("result") == "refused" and "is over" in e.text, e.text
    assert g.world.clock.tick == tick and KEY not in director_seats(g.world)
    g.driver.tick(120)
    assert not seats.ended_seats(g.world)
    e = g.world.world_order(OFFICER, "the director")
    assert e.data.get("result") == "refused" and "has no seat at" in e.text


# ---------------------------------------------------------------------------
# 6. The officer's reader's VERDICT-55: what it found no test to hold
# ---------------------------------------------------------------------------

OTHER_MODEL = "made-up-model-of-another-maker-3"


def test_a_seat_spent_as_its_door_dropped_is_not_kept_and_not_offered(tmp_path):
    """The budget line offered a seat already spent (10 of 10) as "yours to start again", and
    the order was then refused as spent. A seat spent as it dropped is over: it is not put in
    the book, so it is not offered, and the order finds no seat."""
    g, a = _seated(tmp_path, "1 samples")  # the taking's own sample spends it
    assert seats.spent(g.world, KEY) and KEY in director_seats(g.world)
    _the_door_drops(g, a["key"])
    assert not seats.ended_seats(g.world) and "Ended when" not in D.budget_words(g.world)
    e = g.world.world_order(OFFICER, "the director")
    assert e.data.get("result") == "refused" and "has no seat at" in e.text


def test_another_models_drop_at_the_station_is_not_kept_as_the_seats(tmp_path):
    """The seat's model is stood down by the captain; within the minute another model takes the
    station at a door and its door drops. The look finds the station left by a door: but it is
    the other model's drop, and the seat's own leaving was a word. Nothing is kept."""
    g, a = _seated(tmp_path, "10 samples")
    _granted(g, WEIGHTS, OTHER_MODEL)
    assert g.world.submit("stand down the officer of the watch") is not None
    other = _door(g, "officer", OTHER_MODEL)
    r = g.http.post(
        "/api/agents/officer/release", json={"reason": "the door closed", "key": other["key"]}
    )
    assert r.status_code == 200, r.text
    officer = g.world.agents["officer of the watch"]
    assert officer.agent.released and officer.agent.leavings[-1].by == "the MCP bridge"
    g.driver.tick(120)
    assert KEY not in director_seats(g.world) and not seats.ended_seats(g.world)


def test_a_kept_seat_is_not_held_again_where_another_holds_its_station(tmp_path):
    """The free station is asked: another model at the station, and the kept seat is not to be
    had (it is over from that moment: the station has been taken since the drop)."""
    g, a = _seated(tmp_path, "10 samples")
    _granted(g, WEIGHTS, OTHER_MODEL)
    _stand_by(g, a["key"], 1)
    _the_door_drops(g, a["key"])
    _door(g, "officer", OTHER_MODEL)
    e = g.world.world_order(OFFICER, "the director")
    assert e.data.get("result") == "refused", e.text
    assert "is over" in e.text and KEY not in director_seats(g.world)


def test_the_hours_of_a_seat_do_not_run_while_it_waits_for_its_session(tmp_path):
    """The lead's ruling on the reader's edge: a seat's hours are the hours a session of it has
    run. Held again, it waits ten minutes for its door: its hours stand where they stood (to
    the minute of the look), and the door that comes is taken again at that count."""
    g, a = _seated(tmp_path, "2 hours")
    _stand_by(g, a["key"], 1, seconds=3000)
    _the_door_drops(g, a["key"])
    stood = seats.ended_seats(g.world)[KEY]["used"]
    assert g.world.world_order(OFFICER, "the director").data.get("result") == "done"
    g.driver.tick(600)
    seat = director_seats(g.world)[KEY]
    assert KEY in director_seats(g.world) and seat["idle"] >= 540
    assert abs(seats._run_s(g.world, seat) - stood) <= 60
    again = _door(g, "officer", WEIGHTS)
    assert f"Taken again under the director's seat: {stood / 3600:.1f} of 2 hours" in again["words"]
    # and with a session there they run again
    _stand_by(g, again["key"], 1, seconds=1200)
    assert seats._run_s(g.world, director_seats(g.world)[KEY]) >= stood + 1140


def test_a_held_seat_is_not_started_again_for_a_model_that_left_the_game_at_another_station(
    tmp_path,
):
    """Not tried by the reader: a seat held through a command-line door, never yet joined; its
    model, seated by the owner at ANOTHER station, leaves the game by its own word. The order
    is refused by the game's one rule of seating, whatever station the leaving was at: once
    for an `opt_out`, and in the rule's own words for a leaving for good."""
    for final in (False, True):
        folder = tmp_path / ("for good" if final else "opted out")
        folder.mkdir()
        g = Game(folder)
        _granted(g, WEIGHTS)
        e = g.world.world_order(f"seat: {WEIGHTS} as lookout for 5 samples via codex")
        assert e.data["result"] == "done", e.text
        at = _door(g, "officer", WEIGHTS)  # the owner's own seating of it, at another station
        _reply(
            g,
            "officer",
            at["key"],
            "",
            ("opt_out", {"reason": "Not this game."} | {"final": final}),
        )
        assert g.world.agents["officer of the watch"].agent.released
        refused = g.world.world_order("seat again: lookout", "the director")
        assert refused.data.get("result") == "refused", refused.text
        words = "left this game for good" if final else "left this game by its own word"
        assert words in refused.text and g.world.director_seats_again == 0


def test_the_harbours_own_api_door_is_started_again_for_a_seat_held_again_and_counts_on(
    tmp_path, monkeypatch
):
    """Not tried by the reader, and the owner's purse: the HARBOUR's OWN API door, which runs on
    the owner's key. Without a subprocess, the door's start recorded (as the harbour's own test
    of a seat's door does): the harbour starts the API door for the seat; the door takes its
    station and is admitted under the budget; its session drops and the seat is kept; the
    order holds it again; the harbour starts the API door a second time for the same seat; the
    clock runs ten minutes and the seat waits; the door that comes is taken again under the
    seat, its samples counted on, and never with no budget."""
    from own_page import PageClient
    from test_harbour import PLACEHOLDER, Port

    model, key = "placeholder-two", "own/officer of the watch"
    port = Port(
        tmp_path,
        {
            "doors": {
                "api": {"model": PLACEHOLDER, "models": [{"name": model, "dialect": "openrouter"}]}
            }
        },
    )
    begun: list[dict[str, Any]] = []

    class FakeDoor:
        def __init__(self, ident: str):
            self.id, self.running = ident, True
            self.station, self.ship = "officer of the watch", ""

        def stop(self) -> None:
            self.running = False

    def start_door(kind, station, ship="", *, seat="", seat_model="", by=""):
        ident = f"d{len(begun) + 1}"
        begun.append({"kind": kind, "seat": seat, "model": seat_model, "by": by})
        port.harbour.doors[ident] = FakeDoor(ident)
        return {"id": ident}

    monkeypatch.setattr(port.harbour, "start_door", start_door)
    monkeypatch.setattr(port.harbour, "_stop_seat_door", lambda door: door.stop())
    with PageClient(port.app) as c:
        c.post("/api/harbour/start", json={"scenario": "data/scenarios/lesson-falmouth.yaml"})
        w = port.driver.world
        consent.Record(
            model, "a test runtime", "2026-10-23", consent.YES, answer="Yes.", drill="passed"
        ).write(port.records)
        w.consent_records_dir = port.records
        w.scenario.director = {"models": [model], "seats": 2, "seats_in_voyage": 3}
        D.set_brief(w, "quiet-passage", source="the test")
        said = D.direct(w, f"seat: {model} as officer for 10 samples", by="the test")
        assert said.startswith("Done:"), said
        port.harbour.tend_seats()
        assert [(x["kind"], x["seat"], x["by"]) for x in begun] == [("api", key, "the director")]
        asked = {"model_name": model, "door": "api"}
        a = c.post("/api/agents/officer", json=asked).json()
        assert "Admitted under the director's seat: 10 samples" in a["words"]
        port.harbour.doors["d1"].running = False  # its session drops
        r = c.post(
            "/api/agents/officer/release", json={"reason": "the door closed", "key": a["key"]}
        )
        assert r.status_code == 200, r.text
        port.driver.tick(120)
        assert key in seats.ended_seats(w) and key not in director_seats(w)
        port.harbour.tend_seats()
        assert D.direct(w, "seat again: officer of the watch", by="the test").startswith("Done:")
        port.harbour.tend_seats()
        port.harbour.tend_seats()
        assert [(x["kind"], x["seat"]) for x in begun] == [("api", key), ("api", key)]
        port.driver.tick(600)  # the seat waits for its door, however long
        assert key in director_seats(w) and not seats.ended_seats(w)
        again = c.post("/api/agents/officer", json=asked).json()
        assert "Taken again under the director's seat: 2 of 10 samples used" in again["words"]
        assert len([e for e in w.inputs if "seat_admitted" in e]) == 1


def test_the_voice_of_a_person_is_held_again_from_the_book_and_his_voice_bound_again(tmp_path):
    """Not tried by the reader: the seat of a person's voice. Its door drops; the seat ends and
    his voice is unbound with it; the seat is kept. The order binds his voice again and holds
    the seat; it waits two minutes; the door that comes is taken again under it."""
    g = Game(tmp_path)
    _granted(g, WEIGHTS)
    w = g.world
    held = {w.stations.holder(n).name for n in w.stations.names() if w.stations.holder(n)}
    who = next(p.name for p in w.people.all if p.name not in held)
    e = w.world_order(f"seat: {WEIGHTS} as {who} for 6 samples")
    assert e.data["result"] == "done" and f"the voice of {who}" in e.text, e.text
    (key,) = director_seats(w)
    station = director_seats(w)[key]["station"]
    a = _door(g, station, WEIGHTS)
    assert "Admitted under the director's seat: 6 samples" in a["words"]
    r = g.http.post(
        f"/api/agents/{station}/release", json={"reason": "the door closed", "key": a["key"]}
    )
    assert r.status_code == 200, r.text
    g.driver.tick(120)
    assert key in seats.ended_seats(w) and station not in w.stations.names()
    e = w.world_order(f"seat again: {who}", "the director")
    assert e.data.get("result") == "done", e.text
    assert station in w.stations.names()  # his voice bound again
    g.driver.tick(120)
    assert key in director_seats(w) and station in w.stations.names()
    again = _door(g, station, WEIGHTS)
    assert "Taken again under the director's seat: 2 of 6 samples used" in again["words"]
    assert w.director_seats_made == 1
