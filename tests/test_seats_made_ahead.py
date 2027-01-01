"""Carried fault 577: a station a replay has made ahead of its time holds no seat yet.

A replay by the transcript makes the stations of the save ahead (the player's ship's at its
beginning; another ship's when the first door comes aboard her), each to be seated at the place
its door seated it (package 138). Until then nobody is there, as nobody was in
play: the deck's readers have asked so since nudge 555 (`Harness.awaited`). The seats did not:
they asked only "is a harness there, and not released", and took the station made ahead for a
model holding it. Two scenes parted by the transcript, and were right by the acts (which make
no station ahead):

- **Two seats of one model in one other ship** (the door's reader's, found beside carried fault
  564): the second `seat:` was refused in the replay as held already by that very model.
- **A seat nobody has filled, given up, and the seat's own model seated at that station by hand
  in the same second** (package 148's, by the test of 564's successor): the replay's `unseat`
  found the station made ahead and stood it down before its door came.

Two more places in the seats asked the same, each with its scene here: the minute's look (a
seat of hours spent before its door came) and a ship's `unseat` (a station named as the owner's
before anybody was at it).

No program of any maker is started and no model asked: the stations are doors of the tests'.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from own_page import DoorClient  # noqa: E402
from test_brains import world_at  # noqa: E402
from test_kept_seat import read_whole  # noqa: E402
from test_mcp_server import Game  # noqa: E402

from freesail.agents import consent  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.remote import GameClient  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.ui.server import Driver, create_app  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402

# (a name of the tests' own with no " as " in it, which the seat's form reads the station after)
MODEL = "made-up-model-of-the-watch-8"
OFFICER = "officer of the watch"
ROADS = (replay.BY_TRANSCRIPT, replay.BY_ACTS)


def _records(tmp_path: Path) -> Path:
    consent.Record(MODEL, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        tmp_path / "consent"
    )
    return tmp_path / "consent"


def _the_play_again(w: Any, data: dict[str, Any], road: str) -> Any:
    copy = replay.replay(data, ship_factory, road=road)
    assert [(x.tick, x.kind, x.text) for x in copy.log.all()] == [
        (x.tick, x.kind, x.text) for x in w.log.all()
    ], road
    assert copy.log.digest() == w.log.digest(), road
    assert director_seats(copy) == director_seats(w), road
    return copy


@pytest.mark.parametrize("road", ROADS)
def test_two_seats_of_one_model_in_one_other_ship_replay_to_the_play(tmp_path, road):
    """Carried fault 577's own scene. A brig put on the sea by the owner's order; the model
    seated as her captain, and its door come; a minute on, the same model seated as her lookout,
    and its door come. By the transcript the second seat was refused ("The lookout of X is held
    by ..."): her lookout's station, made ahead for the door that comes after the order, was
    read as held."""
    w = world_at(49.5, -5.5)
    w.submit("set plain sail")
    w.submit("heave to")
    w.scenario.director = {"models": [MODEL], "seats": 2, "seats_in_voyage": 3}
    w.consent_records_dir = _records(tmp_path)
    e = w.world_order(
        'ship: a merchant brig "X" of Britain at 49 33 N 5 30 W, bound for Falmouth, '
        "intent: bound for Falmouth",
        "the owner",
    )
    assert e.data["result"] == "done", e.text
    w.run(61)
    driver = Driver(w, compression=60.0)
    app = create_app(
        driver, game="a test", consent_records=w.consent_records_dir, saves_dir=tmp_path / "s"
    )
    with DoorClient(app) as http:
        for station in ("captain", "lookout"):
            with driver.lock:
                e = w.world_order(f"seat: {MODEL} as {station} of X for 5 samples")
            assert e.data["result"] == "done", e.text
            a = http.post(
                f"/api/agents/{station}", json={"model_name": MODEL, "door": "mcp", "ship": "X"}
            ).json()
            assert a["phase"] == "station", a
            driver.tick(60)
        with driver.lock:
            crew = w.vessels.find("X").crew
            assert not crew.agents["captain"].agent.released
            assert not crew.agents["lookout"].agent.released
            assert all(s.get("admitted") is not None for s in director_seats(w).values())
            data = json.loads(json.dumps(w.save()))
            copy = _the_play_again(w, data, road)
    theirs = copy.vessels.find("X").crew
    assert not theirs.agents["captain"].agent.released
    assert not theirs.agents["lookout"].agent.released


@pytest.mark.parametrize("road", ROADS)
def test_a_seat_given_up_before_its_own_model_comes_by_hand_stands_nobody_down(tmp_path, road):
    """The second scene. A seat held for the officer's station, nobody at it; a hundred seconds;
    the owner's `unseat`; and in the same second (the clock held) the seat's own model takes
    that station at a door by hand, with no seat. The order stood nobody down, and the model
    keeps its station. By the transcript the replay's order found the station made ahead, under
    that model's name, and stood it down: the station's stand-down, then the order, then its
    seating, where the play had the order, the seating and its standing by."""
    g = Game(tmp_path)
    w = g.world
    w.consent_records_dir = str(_records(tmp_path))
    w.scenario.director = {"models": [MODEL], "seats": 2, "seats_in_voyage": 4}
    e = w.world_order(f"seat: {MODEL} as officer for 20 samples", "the director")
    assert e.data["result"] == "done", e.text
    g.driver.tick(100)
    with g.driver.lock:
        e = w.world_order("unseat: officer, not wanted", "the owner")
    assert e.data["result"] == "done" and "stood down" not in e.text, e.text
    client = GameClient("http://localhost:8000", "officer", http=g.http)
    b = M.Bridge(client, MODEL, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    read_whole(b, b.serve("state", {}))
    b.serve("stand_by", {"until": "eight bells"})
    assert w.clock.tick == 100  # in the same second as the order
    assert not w.agents[OFFICER].agent.released
    g.driver.tick(120)
    at = [x.kind for x in w.log.all() if x.tick == 100]
    assert "agent.stopped" not in at and at.index("world.order") < at.index("agent.stationed")
    with g.driver.lock:
        data = json.loads(json.dumps(w.save()))
        copy = _the_play_again(w, data, road)
    assert not copy.agents[OFFICER].agent.released


def _a_brig_and_her_captain_seated(tmp_path: Path) -> tuple[Any, Any, Any]:
    """The brig X put on the sea by the owner's order, the model seated as her captain under a
    seat of samples and its door come: from here a replay by the transcript has her stations
    of the save made, each waiting for its own door."""
    w = world_at(49.5, -5.5)
    w.submit("set plain sail")
    w.submit("heave to")
    w.scenario.director = {"models": [MODEL], "seats": 2, "seats_in_voyage": 3}
    w.consent_records_dir = _records(tmp_path)
    e = w.world_order(
        'ship: a merchant brig "X" of Britain at 49 33 N 5 30 W, bound for Falmouth, '
        "intent: bound for Falmouth",
        "the owner",
    )
    assert e.data["result"] == "done", e.text
    w.run(61)
    e = w.world_order(f"seat: {MODEL} as captain of X for 400 samples")
    assert e.data["result"] == "done", e.text
    driver = Driver(w, compression=60.0)
    app = create_app(
        driver, game="a test", consent_records=w.consent_records_dir, saves_dir=tmp_path / "s"
    )
    return w, driver, app


def _comes(http: Any, station: str) -> None:
    a = http.post(
        f"/api/agents/{station}", json={"model_name": MODEL, "door": "mcp", "ship": "X"}
    ).json()
    assert a["phase"] == "station", a


@pytest.mark.parametrize("road", ROADS)
def test_a_seat_of_hours_whose_door_comes_after_them_is_not_spent_before_it(tmp_path, road):
    """The minute's look (`seats.enforce`) asks the same question. Her captain seated; then a
    seat of one hour for her lookout, and its door comes after more than an hour: in play
    nobody was there to stand down, and the hours run from the door's coming. Read as there,
    the lookout's station made ahead would be stood down as spent, at the hour from the order,
    before its door came."""
    w, driver, app = _a_brig_and_her_captain_seated(tmp_path)
    with DoorClient(app) as http:
        _comes(http, "captain")
        driver.tick(60)
        with driver.lock:
            e = w.world_order(f"seat: {MODEL} as lookout of X for 1 hours")
        assert e.data["result"] == "done", e.text
        given = w.clock.tick
        driver.tick(3700)  # sixty-one looks and more, and the seat is there still, unfilled
        with driver.lock:
            assert director_seats(w)["ship-1/lookout"].get("admitted") is None
        _comes(http, "lookout")
        driver.tick(60)
        with driver.lock:
            assert not w.vessels.find("X").crew.agents["lookout"].agent.released
            assert director_seats(w)["ship-1/lookout"]["admitted"] == given + 3700
            data = json.loads(json.dumps(w.save()))
            copy = _the_play_again(w, data, road)
    assert not copy.vessels.find("X").crew.agents["lookout"].agent.released


@pytest.mark.parametrize("road", ROADS)
def test_a_ships_seats_given_up_name_nobody_whose_door_has_not_come(tmp_path, road):
    """`unseat: <ship>` says, of a station in her held under no seat, that it is not the
    director's to stand down. Her captain under a seat; the ship's seats given up; and in the
    same second her lookout's station taken at a door by hand, with no seat. The order's words
    in play say nothing of a lookout: nobody was there. Read as there, the lookout's station
    made ahead was named in the replay's order as the owner's."""
    w, driver, app = _a_brig_and_her_captain_seated(tmp_path)
    with DoorClient(app) as http:
        _comes(http, "captain")
        driver.tick(60)
        with driver.lock:
            e = w.world_order("unseat: X, the brig is home")
            assert e.data["result"] == "done" and "stood down" in e.text, e.text
            assert "seated by the owner" not in e.text, e.text
            at = w.clock.tick
        _comes(http, "lookout")
        with driver.lock:
            assert w.clock.tick == at  # in the same second as the order
        driver.tick(60)
        with driver.lock:
            crew = w.vessels.find("X").crew
            assert crew.agents["captain"].agent.released
            assert not crew.agents["lookout"].agent.released
            data = json.loads(json.dumps(w.save()))
            copy = _the_play_again(w, data, road)
    assert not copy.vessels.find("X").crew.agents["lookout"].agent.released
