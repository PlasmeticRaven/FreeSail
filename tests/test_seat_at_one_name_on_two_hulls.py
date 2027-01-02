"""Carried fault 660: one station's name, held on two hulls of the player's at once.

A seat at a station of the player's is kept under `own/<station>`, whichever of the player's
hulls it is held on, the ship or her launch. So with a seat at the ship's master, a `seat:` at
the launch's master, given from the launch, was refused ("There is a director's seat at the
master of the Amazon's launch already"), and either seat barred the other.

The mend (the lead's ruling of 2 January 2027, road (C)): `own/<station>` stays the key of
whichever seat is held first; a `seat:` at the same name on ANOTHER hull of the player's that
is in the game, while that one stands, is held under `<hull id>/<station>`. The director's
words (`unseat:`, `seat again:`) find, of the two, the seat of the hull spoken from; a door
that names only the station is seated aboard the hull followed, under her seat. A game that
never holds both has the keys it always had.

NOT mended here, and as it was: a seat ordered in the launch whose launch is hoisted in
before its door comes. Her hull is gone from the game, the seat is at the hull its door comes
to (carried fault 651), and a `seat:` at the ship's station of that name is refused while it
stands.

No program of any maker is started and no model asked: the stations are the tests' own.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from test_claude_door import no_real_program  # noqa: E402, F401  (autouse here too)
from test_directors_last_word import UNTIL, WEIGHTS  # noqa: E402
from test_kept_seat import read_whole  # noqa: E402
from test_seat_kept_while_he_is_away import _into_the_launch, _seated  # noqa: E402

from freesail.agents import director as D  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.remote import GameClient  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.world import seats  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402

FIRST = "own/master"
SHIPS, LAUNCHS = "the master of Amazon", "the master of the Amazon's launch"
SEAT = f"seat: {WEIGHTS} as master for 50 samples"


def _order(g: Any, words: str) -> Any:
    with g.driver.lock:
        return g.world.world_order(words, "the director")


def _done(g: Any, words: str) -> Any:
    e = _order(g, words)
    assert e.data.get("result") == "done", e.text
    return e


def _both(tmp_path: Path) -> tuple[Any, Any, Any, str]:
    """The ship's master seated; the captain into his launch; her master seated from her. The
    game, the ship, the launch, and the launch's seat's key."""
    g, ship, _ = _seated(tmp_path, "")
    _done(g, SEAT)
    boat = _into_the_launch(g, ship)
    g.driver.tick(30)
    _done(g, SEAT)
    return g, ship, boat, f"{boat.id}/master"


def _door(g: Any) -> tuple[GameClient, str]:
    """A door that names the station and no ship, by a bridge of the tests': its client, and
    what its model was given to read at its seating (the brief, then its state)."""
    client = GameClient("http://localhost:8000", "master", http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    told = read_whole(b, b.serve("state", {}))
    told += read_whole(b, b.serve("state", {}))
    b.serve("stand_by", UNTIL)
    return client, told


def test_the_ships_seat_and_her_launchs_at_one_name_are_both_held(tmp_path):
    g, ship, boat, second = _both(tmp_path)
    held = director_seats(g.world)
    assert list(held) == [FIRST, second]
    assert (held[FIRST]["hull"], held[FIRST]["what"]) == (ship.id, SHIPS)
    assert (held[second]["hull"], held[second]["what"]) == (boat.id, LAUNCHS)
    assert held[second]["station"] == "master" and held[second]["ship"] == ""
    assert seats.hull_of_seat(g.world, held[FIRST]) is ship
    # a third at that name, from the launch, is the launch's again: refused as any seat twice
    g.world.scenario.director["seats"] = 3  # (so that it is not the seats at once that refuse)
    e = _order(g, SEAT.replace("50", "20"))
    assert e.data.get("result") == "refused", e.text
    assert f"There is a director's seat at {LAUNCHS} already" in e.text
    # `unseat:` from the launch is the launch's, and the ship's stands
    e = _done(g, "unseat: master")
    assert f"the director's seat at {LAUNCHS} given up" in e.text
    assert list(director_seats(g.world)) == [FIRST]
    assert director_seats(g.world)[FIRST]["what"] == SHIPS
    # said again, with none of the launch's left: the seat under the station's first key, as
    # it was before there were two
    e = _done(g, "unseat: master")
    assert f"the director's seat at {SHIPS} given up" in e.text
    assert not director_seats(g.world)


def test_a_seat_in_the_launch_alone_has_the_key_it_always_had(tmp_path):
    g, ship, _ = _seated(tmp_path, "")
    boat = _into_the_launch(g, ship)
    g.driver.tick(30)
    _done(g, SEAT)
    assert list(director_seats(g.world)) == [FIRST]
    assert director_seats(g.world)[FIRST]["hull"] == boat.id
    assert seats.unseat_keys(g.world, "unseat: master") == ([FIRST], "")


def test_a_launchs_seat_whose_launch_is_hoisted_in_bars_the_ships_as_it_did(tmp_path):
    """NOT mended (said in this file's head): her hull gone, the seat is where its door will
    come, which is the ship, and a second there is refused."""
    g, ship, _ = _seated(tmp_path, "")
    w = g.world
    _into_the_launch(g, ship)
    g.driver.tick(30)
    _done(g, SEAT)
    g.driver.submit("come alongside")
    while w.own is not ship:
        assert w.clock.tick < 6000, "he was to be aboard again within the hour"
        g.driver.tick(1)
    assert seats.hull_of_seat(w, director_seats(w)[FIRST]) is None, "her hull is in the game yet"
    e = _order(g, SEAT)
    assert e.data.get("result") == "refused" and "already" in e.text, e.text
    assert list(director_seats(w)) == [FIRST]


def test_a_door_that_names_only_the_station_is_seated_aboard_the_hull_followed(tmp_path):
    g, ship, boat, second = _both(tmp_path)
    w = g.world
    _client, told = _door(g)
    assert "master" in boat.agents and "master" not in ship.agents
    held = director_seats(w)
    assert held[second].get("admitted") == w.clock.tick and "admitted" not in held[FIRST]
    assert seats.holder_of_seat(w, second, held[second]) is boat.agents["master"]
    assert seats.holder_of_seat(w, FIRST, held[FIRST]) is None
    assert [e["seat_admitted"]["seat"] for e in w.inputs if "seat_admitted" in e] == [second]
    # what its model was given to read says which hull it sits in, in the game's own words of
    # a seating, and never the ship's
    assert "You are a language model taking the station of the master" in told
    assert "The Amazon's launch: a ship's boat of the Amazon's" in told
    # the budget counted is the launch's seat's, and the ship's is not spent by it
    g.driver.tick(120)
    assert seats.used_words(w, second, held[second]).endswith("of 50 samples")
    assert seats.used_words(w, FIRST, held[FIRST]) == "held for 50 samples, no door yet"


def test_a_save_that_holds_both_comes_to_the_same_seats_by_every_road(tmp_path):
    g, ship, boat, second = _both(tmp_path)
    w = g.world
    _door(g)
    g.driver.tick(180)
    held = json.loads(json.dumps(director_seats(w)))
    assert set(held) == {FIRST, second}
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert json.loads(json.dumps(director_seats(copy))) == held, road
        h = seats.holder_of_seat(copy, second, director_seats(copy)[second])
        assert h is not None and not h.agent.released and h.model_name == WEIGHTS, road
        assert seats.holder_of_seat(copy, FIRST, director_seats(copy)[FIRST]) is None, road
    w.consent_records_dir = str(tmp_path / "consent")
    saved = g.driver.save("two")
    assert saved.kind == "driver.saved", saved.text
    back, report = replay.load_report(Path(saved.data["path"]), ship_factory)
    assert report.how == "checkpoint", report.words
    assert json.loads(json.dumps(director_seats(back))) == held
    back.run(120)
    assert set(director_seats(back)) == {FIRST, second} and not back.director_seats_ended


def test_the_book_of_ended_seats_keeps_the_second_key_and_it_is_held_again(tmp_path):
    g, ship, boat, second = _both(tmp_path)
    w = g.world
    client, _told = _door(g)
    g.driver.tick(60)
    client.release("its session ended")
    g.driver.tick(120)
    assert list(director_seats(w)) == [FIRST]
    book = seats.ended_seats(w)
    assert list(book) == [second] and book[second]["what"] == LAUNCHS
    # by the record and by the checkpoint the book is the same, under the same key
    kept = json.loads(json.dumps(book))
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert json.loads(json.dumps(seats.ended_seats(copy))) == kept, road
        assert list(director_seats(copy)) == [FIRST], road
    w.consent_records_dir = str(tmp_path / "consent")
    saved = g.driver.save("book")
    assert saved.kind == "driver.saved", saved.text
    back, report = replay.load_report(Path(saved.data["path"]), ship_factory)
    assert report.how == "checkpoint", report.words
    assert json.loads(json.dumps(seats.ended_seats(back))) == kept
    # `seat again:` from the launch is the launch's, out of the book; the ship's as it stood
    e = _done(g, "seat again: master")
    assert LAUNCHS in e.text, e.text
    assert list(director_seats(w)) == [FIRST, second] and not seats.ended_seats(w)
    assert director_seats(w)[FIRST]["what"] == SHIPS and "admitted" not in director_seats(w)[FIRST]


def test_a_seat_whose_launch_is_gone_is_said_as_the_ships_once_its_door_is_admitted(tmp_path):
    """Until its door comes the seat is said as it was ordered, in the launch. Admitted, its
    model sits as the ship's master, and the director is told so: the admission's line, the
    seats' list and the seat's own words, the same by every road of a save."""
    g, ship, _ = _seated(tmp_path, "")
    w = g.world
    _into_the_launch(g, ship)
    g.driver.tick(30)
    _done(g, SEAT)
    g.driver.submit("come alongside")
    while w.own is not ship:
        assert w.clock.tick < 6000, "he was to be aboard again within the hour"
        g.driver.tick(1)
    assert director_seats(w)[FIRST]["what"] == LAUNCHS
    _door(g)
    seat = director_seats(w)[FIRST]
    assert "master" in ship.agents and seat["hull"] == ship.id
    assert seat["what"] == SHIPS
    said = [x for x in _seat_lines(w) if "door admitted" in x]
    assert said == [f"The seat's door admitted: {WEIGHTS} as {SHIPS}, under its budget."], said
    assert f"{WEIGHTS} as {SHIPS}, " in D.budget_words(w) and LAUNCHS not in D.budget_words(w)
    g.driver.tick(120)
    held = json.loads(json.dumps(director_seats(w)))
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert json.loads(json.dumps(director_seats(copy))) == held, road
        assert _seat_lines(copy) == _seat_lines(w), road
    e = _done(g, "unseat: master")
    assert f"the director's seat at {SHIPS} given up" in e.text


def _seat_lines(world: Any) -> list[str]:
    return [x.text for x in D.log_of(world).entries if x.kind == "director.seat"]
