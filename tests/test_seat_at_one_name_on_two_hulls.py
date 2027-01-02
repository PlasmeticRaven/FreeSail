"""Carried fault 660, what is left of it above carried fault 684, and the door that comes for a
seat gone with its boat.

A seat at a station of the player's is kept under `own/<station>`, whichever of the player's
hulls it is held on. Since carried fault 684 a station with no ship named is the player's own
ship's wherever he is, but for one: the coxswain of his launch, who is her captain. His seat
takes the key `own/captain`, the ship's captain's.

- While it stood, a seat asked at the ship's captain was refused as there "already", which was
  untrue: it is now asked of the ship's own station (held by the player: refused for that),
  and where that station may be given a seat it is held under `<hull id>/<station>`, the
  coxswain's under `own/captain` as it was (the lead's rulings of 2 January 2027, road (C)
  narrowed to the one meeting that is left).
- THE DOOR THAT COMES AFTER (the lead's must of 2 January 2027): the launch hoisted in, her
  hull gone, a door naming `captain` was admitted under the coxswain's seat AT THE SHIP's
  CAPTAIN, the player's own station. A seat at the captain's of a hull that is gone is never
  at the hull its door comes to: the door is refused in the desk's existing words.
- A seat of an older game, ordered in the launch for a station the ship has (her master), is
  still at the ship when its door comes (carried fault 651), and is then SAID as the ship's.

What is NOT here: what becomes of a model seated at the coxswain's when she is hoisted in
(carried fault 687, the owner's).

No program of any maker is started and no model asked: the stations are the tests' own.
"""

from __future__ import annotations

import json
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

FIRST = "own/captain"
COXSWAINS = "captain of the Amazon's launch (Mr Lawson)"
HELD_BY_THE_PLAYER = "This station is held by the player."


def _seat(who: str, n: int = 50) -> str:
    return f"seat: {WEIGHTS} as {who} for {n} samples"


def _order(g: Any, words: str) -> Any:
    with g.driver.lock:
        return g.world.world_order(words, "the director")


def _done(g: Any, words: str) -> Any:
    e = _order(g, words)
    assert e.data.get("result") == "done", e.text
    return e


def _refused(g: Any, words: str) -> str:
    e = _order(g, words)
    assert e.data.get("result") == "refused", e.text
    return e.text


def _in_the_launch(tmp_path: Any) -> tuple[Any, Any, Any]:
    g, ship, _ = _seated(tmp_path, "")
    g.world.scenario.director["seats"] = 4  # (so that it is never the seats at once that refuse)
    boat = _into_the_launch(g, ship)
    g.driver.tick(30)
    return g, ship, boat


def _aboard_again(g: Any, ship: Any) -> None:
    g.driver.submit("come alongside")
    while g.world.own is not ship:
        assert g.world.clock.tick < 6000, "he was to be aboard again within the hour"
        g.driver.tick(1)


def _door(g: Any, station: str) -> tuple[GameClient, str]:
    """A door that names the station and no ship, by a bridge of the tests': its client, and
    what its model was given to read (the brief and its state, or the refusal)."""
    client = GameClient("http://localhost:8000", station, http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    told = read_whole(b, b.serve("state", {}))
    if "No station is offered" not in told:
        told += read_whole(b, b.serve("state", {}))
        b.serve("stand_by", UNTIL)
    return client, told


def _seat_lines(world: Any) -> list[str]:
    return [x.text for x in D.log_of(world).entries if x.kind == "director.seat"]


def test_the_coxswains_seat_does_not_stand_for_one_at_the_ships_captain(tmp_path):
    g, ship, boat = _in_the_launch(tmp_path)
    w = g.world
    assert COXSWAINS in _done(g, _seat("coxswain")).text
    held = director_seats(w)
    assert list(held) == [FIRST] and held[FIRST]["hull"] == boat.id
    assert held[FIRST]["what"] == COXSWAINS
    # the ship's captain asked: refused for what is so of HER captain's station, and not by a
    # seat "at captain of Amazon already", which there is none of
    why = _refused(g, _seat("captain"))
    assert "Captain of Amazon is held by the player" in why and "already" not in why
    # the coxswain's asked again is the coxswain's: refused as any seat twice
    assert f"There is a director's seat at {COXSWAINS} already" in _refused(g, _seat("coxswain"))
    assert list(director_seats(w)) == [FIRST]
    assert f"the director's seat at {COXSWAINS} given up" in _done(g, "unseat: coxswain").text
    assert not director_seats(w)


def test_where_the_ships_captain_may_be_seated_it_has_a_key_of_its_own(tmp_path, monkeypatch):
    """The second key itself. In this scene the ship's captain is the player's and no seat is
    given there, so the rule of reach is stood aside for the one order (a game where the player
    holds another post has it so): the ship's captain's seat is held beside the coxswain's,
    each under its own key, and each found from the launch by its own words."""
    g, ship, boat = _in_the_launch(tmp_path)
    w = g.world
    _done(g, _seat("coxswain"))
    with monkeypatch.context() as m:
        m.setattr(seats, "_free_or_refuse", lambda world, target: None)
        _done(g, _seat("captain", 20))
    second = f"{ship.id}/captain"
    held = director_seats(w)
    assert list(held) == [FIRST, second]
    assert not seats.gone_with_her_boat(w, held[FIRST])  # (her hull is in the game)
    assert not seats.gone_with_her_boat(w, held[second])
    assert not seats.gone_with_her_boat(w, {k: v for k, v in held[second].items() if k != "hull"})
    assert (held[FIRST]["hull"], held[FIRST]["what"]) == (boat.id, COXSWAINS)
    assert (held[second]["hull"], held[second]["what"]) == (ship.id, "captain of Amazon")
    assert seats.unseat_keys(w, "unseat: captain") == ([second], "")
    assert seats.unseat_keys(w, "unseat: coxswain") == ([FIRST], "")
    assert "the director's seat at captain of Amazon given up" in _done(g, "unseat: captain").text
    assert list(director_seats(w)) == [FIRST]
    # with none of the ship's left, `own/captain` is what the words find, as it always was
    assert seats.unseat_keys(w, "unseat: captain") == ([FIRST], "")


def test_a_door_in_the_launch_is_seated_at_her_coxswains(tmp_path):
    g, ship, boat = _in_the_launch(tmp_path)
    w = g.world
    _done(g, _seat("coxswain"))
    _client, told = _door(g, "captain")
    assert "captain" in boat.agents and "captain" not in ship.agents
    assert boat.agents["captain"].station.person == "Mr Lawson"
    assert director_seats(w)[FIRST].get("admitted") == w.clock.tick
    assert "The Amazon's launch: a ship's boat of the Amazon's" in told


@pytest.mark.parametrize("kept", [True, False], ids=["its hull kept", "a game of before"])
def test_the_door_that_comes_after_she_is_hoisted_in_is_refused_and_seated_nowhere(tmp_path, kept):
    """`kept` False: the seat as a game from before carried fault 651 has it, with no hull
    written on it: told by its words alone, and refused the same."""
    g, ship, boat = _in_the_launch(tmp_path)
    w = g.world
    _done(g, _seat("coxswain"))
    if not kept:
        del director_seats(w)[FIRST]["hull"]
    _aboard_again(g, ship)
    seat = director_seats(w)[FIRST]
    assert not kept or seats.hull_of_seat(w, seat) is None
    assert seats.gone_with_her_boat(w, seat)
    assert seats.match(w, "", "captain", WEIGHTS, ship) is None
    was = json.loads(json.dumps(seat))
    _client, told = _door(g, "captain")
    assert told == f"No station is offered in this session: {HELD_BY_THE_PLAYER}", told
    assert "captain" not in ship.agents, "a model sits at the player's own station"
    assert director_seats(w)[FIRST] == was  # not admitted, not moved to the ship, not renamed
    assert not [e for e in w.inputs if "seat_admitted" in e]
    assert not [x for x in _seat_lines(w) if "admitted" in x]
    if not kept:
        return  # (the seat was altered by hand: a replay would make it as this build does)
    # and the game as saved replays to the same by both roads
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert json.loads(json.dumps(director_seats(copy))) == {FIRST: was}, road


def test_an_older_games_seat_at_a_station_the_ship_has_is_still_hers_and_said_so(tmp_path):
    """An older game ordered `master` in the launch and was given "the master of the Amazon's
    launch", its hull the launch's (since carried fault 684 the order is read of the ship). The
    seat here is made as that game had it, hull and words. Her hull gone, its door sits at the
    ship's master (carried fault 651), and from then the director is told it as the ship's: the
    admission's line, the seats' list and the seat's own words, the same by every road."""
    g, ship, boat = _in_the_launch(tmp_path)
    w = g.world
    _done(g, _seat("master"))
    key, launchs = "own/master", "the master of the Amazon's launch"
    director_seats(w)[key].update(hull=boat.id, what=launchs)  # as the order wrote it before
    _aboard_again(g, ship)
    assert not seats.gone_with_her_boat(w, director_seats(w)[key])
    _door(g, "master")
    seat = director_seats(w)[key]
    assert "master" in ship.agents and seat["hull"] == ship.id
    assert seat["what"] == "the master of Amazon"
    said = [x for x in _seat_lines(w) if "door admitted" in x]
    assert said == [
        f"The seat's door admitted: {WEIGHTS} as the master of Amazon, under its budget."
    ], said
    assert launchs not in D.budget_words(w)
    assert "the director's seat at the master of Amazon given up" in _done(g, "unseat: master").text
