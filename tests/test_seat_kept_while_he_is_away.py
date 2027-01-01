"""Carried fault 651: a seat on the player's own ship is hers whichever hull he is in.

The minute's keeping of the director's seats is made for the hull followed, and a seat's
station on the player's own ship was looked for there. With the captain gone down into his
launch the hull followed is the launch, which has no such station: within the minute the seat
"ended, its station released", the director was told so, and the model went on being asked
aboard the ship under no seat and no budget.

The mend: a seat on the player's own ship keeps the hull it was held on (`seat["hull"]`) and
its station is looked for there (`seats.hull_of_seat`). A seat held before that was kept (an
older save) is the player's ship's.

No program of any maker is started and no model asked: the station is a bridge of the tests'.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from test_claude_door import no_real_program  # noqa: E402, F401  (autouse here too)
from test_directors_last_word import KEY, OFFICER, UNTIL, WEIGHTS  # noqa: E402
from test_kept_seat import read_whole  # noqa: E402
from test_mcp_server import Game  # noqa: E402

from freesail.agents import consent  # noqa: E402
from freesail.agents import director as D  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.remote import GameClient  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.world import seats  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402
from freesail.world.scenarios import begin, load_scenario, make_scenario_world  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ENDS = "The seat ends:"
STOOD_DOWN = "The seat stood down:"


def _seated(tmp_path: Path, budget: str) -> tuple[Game, Any, Any]:
    """Falmouth's lesson (a frigate with a launch), hove to and her way off her; the officer's
    station under a director's seat, its session come. The game, her hull, the station."""
    consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        tmp_path / "consent"
    )
    sf = load_scenario(str(ROOT / "data/scenarios/lesson-falmouth.yaml"))
    world = make_scenario_world(sf)
    begin(world, sf)
    g = Game(tmp_path, world=world)
    w, driver = g.world, g.driver
    w.consent_records_dir = str(tmp_path / "consent")
    w.scenario.director = {"models": [WEIGHTS], "seats": 2, "seats_in_voyage": 4}
    D.set_brief(w, "quiet-passage", source="the test")
    driver.tick(600)
    driver.submit("heave to")
    driver.tick(600)
    if budget:
        _ordered(g, budget)
        _door_comes(g)
    ship = w.own
    return g, ship, ship.agents.get(OFFICER)


def _ordered(g: Game, budget: str) -> None:
    with g.driver.lock:
        e = g.world.world_order(f"seat: {WEIGHTS} as officer for {budget}", "the director")
    assert e.data["result"] == "done", e.text


def _door_comes(g: Game) -> str:
    """The seat's session comes, by a bridge of the tests', and stands by. What it was told."""
    client = GameClient("http://localhost:8000", "officer", http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    told = read_whole(b, b.serve("state", {}))
    b.serve("stand_by", UNTIL)
    return told


def _into_the_launch(g: Game, ship: Any) -> Any:
    g.driver.submit("go to the boat")
    boat = g.world.own
    assert boat is not ship, "he is in his launch, and she is the hull followed"
    for words in ("out oars", "give way"):
        g.driver.submit(words)
    return boat


def _log_words(w: Any) -> list[str]:
    """What the director has been told of the seats (the director's own log)."""
    return [x.text for x in D.log_of(w).entries if x.kind == "director.seat"]


def test_a_seat_is_kept_while_the_captain_is_in_his_launch_and_when_he_is_back(tmp_path):
    g, ship, officer = _seated(tmp_path, "500 samples")
    w = g.world
    assert director_seats(w)[KEY]["hull"] == ship.id
    told = seats.used_words(w, KEY, director_seats(w)[KEY])
    boat = _into_the_launch(g, ship)
    for _ in range(5):  # five of the minute's looks, each made for the launch
        g.driver.tick(60)
        assert w.own is boat
        assert KEY in director_seats(w), _log_words(w)[-3:]
        assert seats.holder_of_seat(w, KEY, director_seats(w)[KEY]) is officer
        assert not officer.agent.released
    assert not any(ENDS in line or STOOD_DOWN in line for line in _log_words(w))
    assert not w.director_seats_ended
    # what the director is told of it is of the same seat, counted on
    assert seats.used_words(w, KEY, director_seats(w)[KEY]).endswith("of 500 samples")
    assert told.endswith("of 500 samples")
    assert seats.spending_words(w).count(WEIGHTS) == 1
    # and aboard again, it is as it was
    g.driver.submit("come alongside")
    g.driver.tick(600)
    g.driver.submit("come aboard")
    g.driver.tick(120)
    assert w.own is ship, "he is aboard his ship again"
    assert seats.holder_of_seat(w, KEY, director_seats(w)[KEY]) is officer
    assert not officer.agent.released and not w.director_seats_ended
    assert not any(ENDS in line or STOOD_DOWN in line for line in _log_words(w))


def test_a_budget_spent_while_he_is_away_stands_the_station_down_then(tmp_path):
    g, ship, officer = _seated(tmp_path, "1 hours")
    w = g.world
    admitted = director_seats(w)[KEY]["admitted"]
    boat = _into_the_launch(g, ship)
    g.driver.tick(1800)
    assert w.own is boat and KEY in director_seats(w) and not officer.agent.released
    g.driver.tick(1800 + 120)
    assert w.own is boat, "he is still away"
    ended = admitted + 3600 if admitted % 60 == 0 else (admitted + 3600) // 60 * 60 + 60
    assert officer.agent.released and officer.agent.released_tick == ended
    assert KEY not in director_seats(w)
    mine = [line for line in _log_words(w) if STOOD_DOWN in line]
    assert len(mine) == 1 and "1 hours" in mine[0], mine
    assert not any(ENDS in line for line in _log_words(w))


def test_the_roads_of_a_save_made_while_he_is_away_come_to_the_same_seat(tmp_path):
    g, ship, officer = _seated(tmp_path, "500 samples")
    w = g.world
    _into_the_launch(g, ship)
    g.driver.tick(300)
    seat = dict(director_seats(w)[KEY])
    used = seats.used_words(w, KEY, director_seats(w)[KEY])
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert director_seats(copy)[KEY] == seat, road
        h = seats.holder_of_seat(copy, KEY, director_seats(copy)[KEY])
        assert h is not None and not h.agent.released and h.model_name == WEIGHTS, road
        assert seats.used_words(copy, KEY, director_seats(copy)[KEY]) == used, road
        assert not copy.director_seats_ended, road
    # saved and opened (the checkpoint's road), and played on a minute with nobody aboard her
    w.consent_records_dir = str(tmp_path / "consent")
    saved = g.driver.save("away")
    assert saved.kind == "driver.saved", saved.text
    back, report = replay.load_report(Path(saved.data["path"]), ship_factory)
    assert report.how == "checkpoint", report.words
    assert {k: v for k, v in director_seats(back)[KEY].items()} == seat
    h = seats.holder_of_seat(back, KEY, director_seats(back)[KEY])
    assert h is not None and not h.agent.released and h.model_name == WEIGHTS
    assert seats.used_words(back, KEY, director_seats(back)[KEY]) == used
    back.run(120)
    assert KEY in director_seats(back) and not back.director_seats_ended


def test_a_seat_held_before_its_hull_was_kept_is_the_players_ships(tmp_path):
    """An older save's seat has no hull said: it is the player's ship's, and is kept while he
    is in his launch as the new seat is."""
    g, ship, officer = _seated(tmp_path, "500 samples")
    w = g.world
    del director_seats(w)[KEY]["hull"]
    assert seats.holder_of_seat(w, KEY, director_seats(w)[KEY]) is officer  # as before, aboard
    boat = _into_the_launch(g, ship)
    g.driver.tick(180)
    assert w.own is boat and KEY in director_seats(w) and not officer.agent.released
    assert seats.holder_of_seat(w, KEY, director_seats(w)[KEY]) is officer
    assert not any(ENDS in line for line in _log_words(w))


def test_a_seat_whose_hull_is_gone_from_the_game_finds_no_station(tmp_path):
    """The hull it was held on no longer in the game (she foundered): the seat's station is
    nowhere, and no other hull's station of that name is taken for it."""
    g, ship, officer = _seated(tmp_path, "500 samples")
    w = g.world
    seat = dict(director_seats(w)[KEY], hull="a hull that is gone")
    assert seats.hull_of_seat(w, seat) is None
    assert seats.holder_of_seat(w, KEY, seat) is None


def test_a_seat_given_up_while_he_is_away_is_the_ships_and_is_said_so(tmp_path):
    """`unseat:` given while the captain is in his launch stands the ship's station down, and
    says the seat as it was held: the words read at the hull followed named the launch."""
    g, ship, officer = _seated(tmp_path, "500 samples")
    w = g.world
    held = director_seats(w)[KEY]["what"]
    assert held == f"the {OFFICER} of {ship.ship.name}"
    boat = _into_the_launch(g, ship)
    g.driver.tick(120)
    with g.driver.lock:
        e = w.world_order("unseat: officer", "the director")
    assert e.data["result"] == "done", e.text
    assert w.own is boat and officer.agent.released and KEY not in director_seats(w)
    assert f"the director's seat at {held} given up (the director's word)" in e.text
    assert boat.ship.name not in e.text
    assert _log_words(w)[-1] == f"The seat at {held} given up (the director's word)."


def test_a_door_that_comes_while_he_is_away_is_counted_where_it_sits(tmp_path):
    """Both readers' must on the first mend: the seat ordered aboard, the captain gone to his
    launch, and THEN the seat's door comes. A door that names no ship is put at the hull
    followed: it sits at the launch's officer, admitted under the seat. The seat looked for it
    aboard the ship and "ended, its station released" within the minute, the model asked on
    under no budget. The seat is at the hull its door came to, is counted there, and stands the
    station down at its hour; by both roads of a replay the same."""
    g, ship, _ = _seated(tmp_path, "")
    w = g.world
    _ordered(g, "1 hours")
    assert director_seats(w)[KEY]["hull"] == ship.id
    boat = _into_the_launch(g, ship)
    g.driver.tick(120)
    _door_comes(g)
    seat = director_seats(w)[KEY]
    assert seat.get("admitted") is not None, "its door is admitted under the seat"
    admitted = seat["admitted"]
    assert seat["hull"] == boat.id
    officer = boat.agents[OFFICER]
    assert seats.holder_of_seat(w, KEY, seat) is officer and officer.model_name == WEIGHTS
    for _ in range(5):
        g.driver.tick(60)
        assert KEY in director_seats(w) and not officer.agent.released, _log_words(w)[-2:]
    assert not any(ENDS in line for line in _log_words(w))
    g.driver.tick(3600)
    ended = admitted + 3600 if admitted % 60 == 0 else (admitted + 3600) // 60 * 60 + 60
    assert officer.agent.released and officer.agent.released_tick == ended
    assert KEY not in director_seats(w)
    assert len([line for line in _log_words(w) if STOOD_DOWN in line]) == 1
    assert not any(ENDS in line for line in _log_words(w))
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert not director_seats(copy) and _log_words(copy) == _log_words(w), road


def test_a_seat_ordered_from_the_launch_whose_door_comes_when_he_is_back(tmp_path):
    """The other way about: ordered while he is in his launch (the launch's station, as the
    order reads the hull followed), its door come when he is aboard his ship again: it sits
    at the ship's officer, and is counted there."""
    g, ship, _ = _seated(tmp_path, "")
    w = g.world
    boat = _into_the_launch(g, ship)
    g.driver.tick(60)
    _ordered(g, "500 samples")
    assert director_seats(w)[KEY]["hull"] == boat.id
    g.driver.submit("come alongside")
    g.driver.tick(600)
    g.driver.submit("come aboard")
    g.driver.tick(120)
    assert w.own is ship, "he is aboard his ship again"
    assert KEY in director_seats(w), _log_words(w)[-2:]
    _door_comes(g)
    seat = director_seats(w)[KEY]
    assert seat.get("admitted") is not None, "its door is admitted under the seat"
    assert seat["hull"] == ship.id
    officer = ship.agents[OFFICER]
    for _ in range(5):
        g.driver.tick(60)
        assert KEY in director_seats(w) and not officer.agent.released, _log_words(w)[-2:]
        assert seats.holder_of_seat(w, KEY, seat) is officer
    assert not any(ENDS in line for line in _log_words(w))
