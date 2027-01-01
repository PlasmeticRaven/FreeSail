"""Carried fault 580: a seat is never ended by hours no session ran (the lead's ruling of
1 January 2027).

A seat of HOURS is spent by the game's clock while a session of it is at the station. A save
holds the station as it stood, held and not released; the session ended with the game that was
closed. Read again and played on with no session there, the clock ran the seat's hours on, the
director was told of hours nobody had used, and at the hour the minute's look stood the
station down as spent.

The mend: whoever reads a game from a save to be played on marks its seats of hours from that
second (`seats.left_unattended`; `ui.console.start_world` does it for every driver), and the
hours stand still until a session takes the station again (`seats.taken`). Both are inputs of
their own kinds, so that a replay counts the same and a build from before refuses such a save
in words.

No program of any maker is started and no model asked: the door is the tests' own.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")

from test_agent_api import WEIGHTS, Game, _door, _granted, _reply  # noqa: E402

from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.ui import console  # noqa: E402
from freesail.world import seats  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402

KEY = "own/officer of the watch"
OFFICER = "officer of the watch"


def _ten_minutes_of_a_seat(tmp_path: Path, budget: str = "1 hours") -> tuple[Game, Path]:
    """A seat, its door come, ten minutes of its session; the game saved. The game and the
    save's file."""
    g = Game(tmp_path)
    _granted(g, WEIGHTS, seats=2)
    e = g.world.world_order(f"seat: {WEIGHTS} as officer for {budget}")
    assert e.data["result"] == "done", e.text
    a = _door(g, "officer", WEIGHTS)
    _reply(g, "officer", a["key"], "", ("stand_by", {"until": "ten minutes"}))
    g.driver.tick(600)
    # (the folder as the drivers give it, in words: a checkpoint holds no path of the tests')
    g.world.consent_records_dir = str(g.records)
    saved = g.driver.save("held")
    assert saved.kind == "driver.saved", saved.text
    return g, Path(saved.data["path"])


def _read_again(tmp_path: Path, path: Path, g: Game, marked: bool = True) -> Game:
    back, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    if marked:
        assert seats.left_unattended(back) == [KEY]  # as the loader does it (`start_world`)
    g2 = Game(tmp_path, world=back)
    g2.world.consent_records_dir = g.records
    return g2


def _told(w: Any) -> str:
    return seats.used_words(w, KEY, director_seats(w)[KEY])


def _marks(w: Any) -> list[dict[str, Any]]:
    return [
        {k: v for k, v in e.items() if k != "tick"} | {"tick": e["tick"]}
        for e in w.inputs
        if "seats_unattended" in e or "seat_attended" in e
    ]


def test_the_hours_stand_still_after_a_load_until_a_session_takes_the_station_again(tmp_path):
    g, path = _ten_minutes_of_a_seat(tmp_path)
    assert _told(g.world) == "0.2 of 1 hours"
    g2 = _read_again(tmp_path, path, g)
    w = g2.world
    read_at = w.clock.tick
    h = w.agents[OFFICER]
    for _ in range(4):  # eighty minutes with nobody there: more than the seat's whole hour
        g2.driver.tick(20 * 60)
        assert KEY in director_seats(w) and not h.agent.released
        assert _told(w) == "0.2 of 1 hours"  # what the director is told is true
        assert not seats.spent(w, KEY) and not seats.spent_or_nearly(w, KEY)
    # and the director's line says that nobody is there, what mends it and what ends it
    assert (
        "0.2 of 1 hours; nobody is at its station since the game was read from a save: its "
        "hours stand still until a session comes ('seat again: officer of the watch' where its "
        "door is a command-line agent's), and 'unseat:' ends it" in seats.spending_words(w)
    )
    # a session at the station again: counted on from where it stood
    again = _door(g2, "officer", WEIGHTS)
    assert "Taken again under the director's seat" in again["words"], again["words"]
    assert "unattended" not in director_seats(w)[KEY]
    assert "nobody is at its station" not in seats.spending_words(w)  # a session is there
    assert _marks(w) == [
        {"seats_unattended": [KEY], "tick": read_at},
        {"seat_attended": KEY, "tick": read_at + 80 * 60},
    ]
    _reply(g2, "officer", again["key"], "", ("stand_by", {"until": "ten minutes"}))
    g2.driver.tick(30 * 60)
    assert _told(w) == "0.7 of 1 hours" and not h.agent.released
    # and spent by the hours its sessions ran, fifty minutes of this one and ten of the first
    g2.driver.tick(21 * 60)
    assert h.agent.released and KEY not in director_seats(w)
    assert "the director's budget of 1 hours is spent" in h.agent.released_reason


def test_without_the_mark_the_seat_was_ended_by_hours_no_session_ran(tmp_path):
    """The fault itself, kept in sight: a game read by a road that does not mark it (a test's
    own reading, as here) runs the hours on. The mark is what keeps them."""
    g, path = _ten_minutes_of_a_seat(tmp_path)
    g2 = _read_again(tmp_path, path, g, marked=False)
    g2.driver.tick(20 * 60)
    assert _told(g2.world) == "0.5 of 1 hours"


def test_every_driver_marks_a_game_it_reads_from_a_save(tmp_path):
    """`ui.console.start_world` is the one reading of `--load` for the console, the browser's
    server and a game the harbour starts: the mark is made there."""
    g, path = _ten_minutes_of_a_seat(tmp_path)
    args = argparse.Namespace(load=str(path), until=None, replay_anyway=False, scenario=None)
    back, _scenario = console.start_world(args)
    assert director_seats(back)[KEY]["unattended"] == back.clock.tick
    assert _marks(back) == [{"seats_unattended": [KEY], "tick": back.clock.tick}]
    # read a second time with no session between: the first mark stands, and no second input
    assert seats.left_unattended(back) == []


def test_the_consoles_own_replay_of_a_save_marks_it_too(tmp_path):
    """The officer's reader's should (VERDICT-69): `replay FILE` at the console reads a save
    and plays on, and did not mark: after an hour with nobody there the seat was spent and the
    station stood down, as before the mend."""
    import io

    g, path = _ten_minutes_of_a_seat(tmp_path)
    c = console.Console(Game(tmp_path / "other").world, out=io.StringIO())
    c.handle_line(f"replay {path}")
    w = c.world
    assert w is not g.world and director_seats(w)[KEY]["unattended"] == w.clock.tick
    assert _marks(w) == [{"seats_unattended": [KEY], "tick": w.clock.tick}]
    w.run(61 * 60)
    assert KEY in director_seats(w) and not w.agents[OFFICER].agent.released
    assert _told(w) == "0.2 of 1 hours"


@pytest.mark.parametrize("saved_when", ["nobody has come back", "a session has come back"])
def test_a_game_saved_after_such_a_load_replays_to_the_same_seat_by_both_roads(
    tmp_path, saved_when
):
    g, path = _ten_minutes_of_a_seat(tmp_path)
    g2 = _read_again(tmp_path, path, g)
    w = g2.world
    g2.driver.tick(80 * 60)
    if saved_when == "a session has come back":
        again = _door(g2, "officer", WEIGHTS)
        _reply(g2, "officer", again["key"], "", ("stand_by", {"until": "ten minutes"}))
        g2.driver.tick(20 * 60)
    with g2.driver.lock:
        data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert director_seats(copy) == director_seats(w), road
        assert KEY in director_seats(copy) and not copy.agents[OFFICER].agent.released, road
        assert _told(copy) == _told(w), road


def test_a_seat_of_samples_is_not_marked(tmp_path):
    g, path = _ten_minutes_of_a_seat(tmp_path, budget="10 samples")
    back, _report = replay.load_report(path, ship_factory)
    assert seats.left_unattended(back) == [] and not _marks(back)


def test_a_build_that_knows_the_mark_and_not_the_coming_back_refuses_it_too(tmp_path, monkeypatch):
    """`seat_attended` by itself: each kind is refused by a build that has no branch for it."""
    g, path = _ten_minutes_of_a_seat(tmp_path)
    g2 = _read_again(tmp_path, path, g)
    g2.driver.tick(60)
    before = json.loads(json.dumps(g2.world.save()))
    again = _door(g2, "officer", WEIGHTS)
    assert "Taken again under the director's seat" in again["words"]
    data = json.loads(json.dumps(g2.world.save()))
    assert [e for e in data["inputs"] if "seat_attended" in e]
    replay.refuse_unknown(data)  # this build knows it
    monkeypatch.setattr(replay, "INPUT_KINDS", replay.INPUT_KINDS - {"seat_attended"})
    with pytest.raises(replay.ReplayRefused) as refused:
        replay.refuse_unknown(data)
    assert "It cannot be opened here" in " ".join(refused.value.report.words)
    replay.refuse_unknown(before)  # the save before the session came back has none of it


def test_a_build_from_before_refuses_such_a_save_in_words(tmp_path, monkeypatch):
    g, path = _ten_minutes_of_a_seat(tmp_path)
    before = json.loads(json.dumps(g.world.save()))
    g2 = _read_again(tmp_path, path, g)
    g2.driver.tick(60)
    data = json.loads(json.dumps(g2.world.save()))
    replay.refuse_unknown(data)  # this build knows it
    monkeypatch.setattr(replay, "INPUT_KINDS", replay.INPUT_KINDS - {"seats_unattended"})
    with pytest.raises(replay.ReplayRefused) as refused:
        replay.refuse_unknown(data)
    assert "It cannot be opened here" in " ".join(refused.value.report.words)
    replay.refuse_unknown(before)  # and a save with no such load in it is opened as before


def test_a_number_of_hours_that_is_none_is_refused_in_words(tmp_path):
    """Carried fault 596: `for half hours` was taken and held as a budget of 0 hours, and its
    station was stood down at the first look, "the director's budget of 0 hours is spent"."""
    g = Game(tmp_path)
    _granted(g, WEIGHTS, seats=2)
    e = g.world.world_order(f"seat: {WEIGHTS} as officer for half hours")
    assert e.data["result"] == "refused" and "'half' is no budget" in e.text, e.text
    assert not director_seats(g.world)
    e = g.world.world_order(f"seat: {WEIGHTS} as officer for one hours")
    assert e.data["result"] == "done" and director_seats(g.world)[KEY]["budget"] == 1
