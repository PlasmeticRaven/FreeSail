"""Carried faults 591 and 592: a seat's order replays to the outcome of its own turn, and a
refused one to the play's own words.

Found by the officer's reader on the long line's tip (VERDICT-61); the root is older.

- **591.** `replay()` kept the play's outcomes by (tick, order), so that the last one won. The
  same order given twice in one second (the clock held, as it is when an owner or a chat
  director orders), done and then refused: in the replay the first was judged anew, read a
  consent folder a replay has not, and was refused too. A plain `seat:` so replayed held no seat
  at all; `seat again:` of a seat never admitted, refused the second time by the rule of once,
  replayed with its old number and no start counted.
- **592.** Any refused `seat:` or `seat again:` replayed with another reason: the play said
  "The director's seats at once are spent (1)", the replay "No consent is on record for ...":
  the same game and another log.

The mend: each outcome is kept in its turn with the words the play answered, and an order the
play refused is refused in those words before anything is read (`seats._played`).

No program of any maker is started and no model asked.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")

from test_agent_api import WEIGHTS, Game, _door, _granted  # noqa: E402

from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.world import seats  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402

SEAT = f"seat: {WEIGHTS} as "


def _game(tmp_path: Path, at_once: int = 3) -> Game:
    g = Game(tmp_path)
    _granted(g, WEIGHTS, seats=at_once)
    g.world.consent_records_dir = str(g.records)
    g.driver.tick(60)
    return g


def _order(g: Game, words: str) -> Any:
    with g.driver.lock:
        return g.world.world_order(words, "the director")


def _the_play_again(g: Game, data: dict[str, Any] | None = None) -> None:
    w = g.world
    data = json.loads(json.dumps(w.save())) if data is None else data
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert [x.text for x in copy.log.all()] == [x.text for x in w.log.all()], road
        assert copy.log.digest() == w.log.digest(), road
        assert director_seats(copy) == director_seats(w), road
        assert copy.director_seats_made == w.director_seats_made, road
        assert copy.director_seats_again == w.director_seats_again, road


def test_a_seat_given_twice_in_one_second_keeps_its_seat_in_a_replay(tmp_path):
    g = _game(tmp_path)
    first = _order(g, SEAT + "officer for 10 samples")
    twice = _order(g, SEAT + "officer for 10 samples")
    assert first.data["result"] == "done" and twice.data["result"] == "refused"
    assert first.tick == twice.tick and "already" in twice.text
    g.driver.tick(60)
    assert list(director_seats(g.world)) == ["own/officer of the watch"]
    _the_play_again(g)


def test_seat_again_twice_in_one_second_replays_with_its_start_counted(tmp_path):
    g = _game(tmp_path)
    assert _order(g, SEAT + "watcher for 5 samples via codex").data["result"] == "done"
    g.driver.tick(60)
    first = _order(g, "seat again: watcher")
    twice = _order(g, "seat again: watcher")
    assert first.data["result"] == "done" and twice.data["result"] == "refused"
    assert first.tick == twice.tick and "started again once already" in twice.text
    g.driver.tick(60)
    (seat,) = director_seats(g.world).values()
    assert (seat["number"], seat["again"]) == (2, 1) and g.world.director_seats_again == 1
    _the_play_again(g)


def test_the_same_order_three_times_done_refused_and_done(tmp_path):
    """Each in its turn, and not the first or the last for all: held, refused as held, given up
    in between by another order, and held again, all in one second."""
    g = _game(tmp_path)
    order = SEAT + "officer for 10 samples"
    results = [_order(g, order).data["result"], _order(g, order).data["result"]]
    assert _order(g, "unseat: officer, not yet").data["result"] == "done"
    results.append(_order(g, order).data["result"])
    assert results == ["done", "refused", "done"]
    g.driver.tick(60)
    assert g.world.director_seats_made == 2
    _the_play_again(g)


@pytest.mark.parametrize("scene", ["one there already", "the seats at once", "seat again"])
def test_a_refused_order_replays_in_the_plays_own_words(tmp_path, scene):
    """592: each of these was refused in the replay for "No consent is on record"."""
    g = _game(tmp_path, at_once=3 if scene == "one there already" else 1)
    assert _order(g, SEAT + "officer for 9 samples").data["result"] == "done"
    g.driver.tick(120)
    if scene == "one there already":
        e = _order(g, SEAT + "officer for 9 samples")
        assert "There is a director's seat at the officer of the watch" in e.text
    elif scene == "the seats at once":
        e = _order(g, SEAT + "watcher for 9 samples")
        assert "The director's seats at once are spent (1)" in e.text
    else:
        a = _door(g, "officer", WEIGHTS)
        g.driver.tick(60)
        r = g.http.post(
            "/api/agents/officer/release", json={"reason": "the door closed", "key": a["key"]}
        )
        assert r.status_code == 200, r.text
        g.driver.tick(120)
        assert "own/officer of the watch" in seats.ended_seats(g.world)
        assert _order(g, SEAT + "watcher for 9 samples").data["result"] == "done"
        g.driver.tick(120)
        e = _order(g, "seat again: officer of the watch")
        assert "The director's seats at once are spent (1)" in e.text
    assert e.data["result"] == "refused" and "No consent" not in e.text
    g.driver.tick(120)
    _the_play_again(g)


def test_an_older_save_with_no_words_kept_keeps_its_seat_and_is_refused_as_it_was(tmp_path):
    """A save whose outcomes have no words with them: the outcome of each turn is still known,
    so the seat that was held is held (591); the order that was refused is judged anew, as it
    always was there, and is refused, in whatever words the replay finds (592 as it stood)."""
    g = _game(tmp_path)
    assert _order(g, SEAT + "officer for 10 samples").data["result"] == "done"
    assert _order(g, SEAT + "officer for 10 samples").data["result"] == "refused"
    g.driver.tick(60)
    data = json.loads(json.dumps(g.world.save()))
    for o in data["world_orders"]:
        o.pop("words", None)
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert director_seats(copy) == director_seats(g.world), road
        assert [o["result"] for o in copy.world_orders] == ["done", "refused"], road
