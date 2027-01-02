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
        g.session = _door_comes(g)
    ship = w.own
    return g, ship, ship.agents.get(OFFICER)


def _ordered(g: Game, budget: str) -> None:
    with g.driver.lock:
        e = g.world.world_order(f"seat: {WEIGHTS} as officer for {budget}", "the director")
    assert e.data["result"] == "done", e.text


def _door_comes(g: Game) -> GameClient:
    """The seat's session comes, by a bridge of the tests', and stands by. Its client."""
    client = GameClient("http://localhost:8000", "officer", http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    read_whole(b, b.serve("state", {}))
    b.serve("stand_by", UNTIL)
    return client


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


def test_a_door_that_comes_while_he_is_away_is_seated_aboard_the_seats_ship(tmp_path):
    """Both readers' must on the first mend: the seat ordered aboard, the captain gone to his
    launch, and THEN the seat's door comes. A door that names no ship was put at the hull
    followed: it sat at the launch's officer, admitted under the seat, while the seat looked
    for it aboard the ship and "ended, its station released" within the minute, the model
    asked on under no budget. The desk seats it aboard the ship the seat is held on (the door's
    reader's road): it is counted there, and stood down at its hour; by both roads of a replay
    the same."""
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
    assert w.own is boat and seat["hull"] == ship.id
    officer = ship.agents[OFFICER]
    assert seats.holder_of_seat(w, KEY, seat) is officer and officer.model_name == WEIGHTS
    assert not officer.agent.released
    assert boat.agents.get(OFFICER) is None  # and nobody of it sits in the launch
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
    """The other way about: ordered while he is in his launch, its door come when he is aboard
    his ship again: it sits at the ship's officer, and is counted there. The order reads the
    station from his ship (carried fault 684); until then it read the hull followed, and a seat
    of an older game may be the launch's still, as the one here is made to be."""
    g, ship, _ = _seated(tmp_path, "")
    w = g.world
    boat = _into_the_launch(g, ship)
    g.driver.tick(60)
    _ordered(g, "500 samples")
    assert director_seats(w)[KEY]["hull"] == ship.id
    director_seats(w)[KEY]["hull"] = boat.id  # as the order wrote it before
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


def test_a_seat_held_again_while_he_is_away_counts_its_door(tmp_path):
    """The door's reader's second way in: the seat's session ended and the seat kept in the
    book; the captain in his launch; `seat again:` and then its door. It is seated aboard the
    ship, under the seat held again, and counted on from where it stood."""
    g, ship, officer = _seated(tmp_path, "500 samples")
    w = g.world
    g.driver.tick(120)
    g.session.release("its session ended")
    g.driver.tick(120)
    assert KEY not in director_seats(w) and KEY in w.director_seats_ended
    boat = _into_the_launch(g, ship)
    g.driver.tick(60)
    with g.driver.lock:
        e = w.world_order("seat again: officer", "the director")
    assert e.data["result"] == "done", e.text
    assert director_seats(w)[KEY]["hull"] == ship.id
    _door_comes(g)
    assert w.own is boat and boat.agents.get(OFFICER) is None
    assert ship.agents[OFFICER] is officer and not officer.agent.released
    for _ in range(5):
        g.driver.tick(60)
        seat = director_seats(w).get(KEY)
        assert seat is not None, _log_words(w)[-2:]
        assert seats.holder_of_seat(w, KEY, seat) is officer and not officer.agent.released
    assert seats.used_words(w, KEY, director_seats(w)[KEY]).endswith("of 500 samples")


def test_a_seat_of_samples_spent_on_the_minute_while_he_is_away_replays_by_both_roads(tmp_path):
    """Carried fault 658, on the road this mend opens: the ship's second is a part of the
    launch's while he is in her, and comes before the minute's look; a sample given her
    officer on the minute (a stand-by until a bell) was counted by that look, and the seat
    stood down as spent. A replay by the acts gave the sample after the look: the seat was
    not stood down there, and "ended, its station released" a minute late."""
    g, ship, _ = _seated(tmp_path, "")
    w = g.world
    _ordered(g, "3 samples")
    client = GameClient("http://localhost:8000", "officer", http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    read_whole(b, b.serve("state", {}))
    b.serve("stand_by", UNTIL)
    officer = ship.agents[OFFICER]
    boat = _into_the_launch(g, ship)
    g.driver.tick(30)
    read_whole(b, b.serve("state", {}))  # told that the captain has left her: its second sample
    b.serve("stand_by", UNTIL)
    assert officer.agent.samples == 2
    while not officer.agent.released:
        assert w.clock.tick < 6 * 3600, "eight bells are struck within four hours"
        g.driver.tick(60)
    assert w.own is boat and officer.agent.samples == 3
    assert officer.agent.released_tick % 60 == 0  # on the minute, by the look of that second
    assert KEY not in director_seats(w)
    assert "the director's budget of 3 samples is spent" in _log_words(w)[-1]
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert copy.log.digest() == w.log.digest(), road
        assert _log_words(copy) == _log_words(w), road
        assert not director_seats(copy) and not copy.director_seats_ended, road
        if road == replay.BY_ACTS:
            assert copy.save()["station_acts"] == data["station_acts"], road


def test_the_looks_hook_gives_nothing_in_a_second_with_no_release(tmp_path):
    """The officer's reader's should on 658's mend, by its scene: seated for an hour, its session
    ended and the seat kept; the captain in his launch; `seat again:` and its door; he comes
    alongside and is aboard again in a second that is a whole minute, and his officer, standing
    by until a notable event, is woken by it. In play that turn came after the minute's look.
    The look's hook gave it before the look in a replay by the acts, and the launch's log and
    the officer's turn stood the other way about. The hook gives only in a second that holds
    the station's release."""
    from test_replies_placed import call

    from freesail.agents.harness import all_agents
    from freesail.agents.model import Reply

    idle = call("stand_by", until="a notable event")
    g, ship, _ = _seated(tmp_path, "")
    w = g.world

    def run(seconds: int) -> None:
        for _ in range(seconds // 20):
            g.driver.tick(20)
            for _name, h, _w in all_agents(w):
                if h.open_sample is not None and not h.agent.released:
                    h.deliver(Reply(calls=(idle,)))

    def door() -> GameClient:
        client = GameClient("http://localhost:8000", "officer", http=g.http)
        client.station(WEIGHTS, "api")
        return client

    _ordered(g, "1 hours")
    first = door()
    run(120)
    first.release("its session ended")
    run(120)
    _into_the_launch(g, ship)
    run(120)
    with g.driver.lock:
        e = w.world_order("seat again: officer", "the director")
    assert e.data["result"] == "done", e.text
    door()
    run(300)
    g.driver.submit("come alongside")
    run(600)
    g.driver.submit("come aboard")
    run(120)
    assert w.own is ship and KEY in director_seats(w)
    # the scene is the one meant: his officer was woken in a whole minute's second, with the
    # launch's own line in it
    woken = [x.tick for x in w.log.all() if x.kind == "agent.resumed" and x.tick % 60 == 0]
    assert any(x.tick in woken and x.kind == "boat.log" for x in w.log.all()), woken
    data = json.loads(json.dumps(w.save()))
    played = [(x.tick, x.kind, x.text) for x in w.log.all()]
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert [(x.tick, x.kind, x.text) for x in copy.log.all()] == played, road
        assert copy.log.digest() == w.log.digest(), road
        assert _log_words(copy) == _log_words(w), road
