"""Carried fault 595: a station a replay has made ahead holds nothing, outside the seats too.

The same fault as carried fault 577 (`tests/test_seats_made_ahead.py`), reached from ordinary
play by the view's reader (VERDICT-54) at places that are not the seats'. A replay by the
transcript makes the stations of a save ahead of their time; a reader that asked only "is a
harness there, and not released" took one for somebody at the station:

- **The player sat there first** (`agents/seat.py`): the player takes a seat, stands it down,
  and a model comes to that station after. Opened by its journal the save was refused: "the
  player is not seated where a model is". No game at all.
- **The owner in a boat, then a model captain** (`world/boats.py`, `world/knowledge.py`): the
  owner goes down into the boat and comes alongside, and ten minutes on a model comes to the
  captain's station. The replay took the man in the boat for a model captain's, and parted.
- **Another ship's own log** (`world/crews.py`): her captain seated and her seats given up; she
  falls astern and sleeps; another station of hers is filled later. Her log in the replay had
  the line for a ship with somebody seated.

Each asks the one question now (`agents.agent.there`, `holds_now`). Each scene by the
transcript, by the acts and by the checkpoint.

No program of any maker is started and no model asked: the doors are the tests' own.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")

from own_page import DoorClient  # noqa: E402
from test_brains import world_at  # noqa: E402

from freesail.agents import consent  # noqa: E402
from freesail.agents.seat import seat_player  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.ui.server import Driver, create_app  # noqa: E402

MODEL = "made-up-model-of-the-watch-8"
ANOTHER = "made-up-model-of-another-maker-5"


class Play:
    """The frigate hove to off the Lizard, a driver and a door of the tests'."""

    def __init__(self, tmp_path: Path, ships: tuple[str, ...] = ()):
        self.tmp = tmp_path
        w = self.w = world_at(49.5, -5.5)
        w.submit("set plain sail")
        w.submit("heave to")
        w.scenario.director = {"models": [MODEL, ANOTHER], "seats": 6, "seats_in_voyage": 20}
        records = tmp_path / "consent"
        records.mkdir()
        for m in (MODEL, ANOTHER):
            consent.Record(m, "t", "2026-10-16", consent.YES, answer="Yes.", drill="passed").write(
                records
            )
        w.consent_records_dir = records
        for k, name in enumerate(ships):
            e = w.world_order(
                f'ship: a merchant brig "{name}" of Britain at 49 {33 - k} N 5 {30 + 3 * k} W, '
                "bound for Falmouth, intent: bound for Falmouth",
                "the owner",
            )
            assert e.data["result"] == "done", e.text
        w.run(61)
        self.d = Driver(w, compression=60.0)
        app = create_app(self.d, game="a test", consent_records=records, saves_dir=tmp_path / "s")
        self.http = DoorClient(app)
        self.http.__enter__()

    def close(self) -> None:
        self.http.__exit__(None, None, None)

    def world(self, words: str) -> None:
        with self.d.lock:
            e = self.w.world_order(words, "the owner")
        assert e.data["result"] == "done", e.text

    def order(self, words: str) -> str:
        with self.d.lock:
            return str(self.w.submit(words).kind)

    def come(self, station: str, ship: str = "", model: str = MODEL) -> None:
        body = {"model_name": model, "door": "mcp"} | ({"ship": ship} if ship else {})
        a = self.http.post(f"/api/agents/{station}", json=body).json()
        assert a.get("phase") == "station", a

    def crews(self, w: Any) -> dict[str, str]:
        return {v.id: v.crew.log.digest() for v in w.vessels.vessels if v.crew is not None}

    def the_same_by_all_three_roads(self) -> None:
        self.d.tick(120)
        w = self.w
        with self.d.lock:
            assert w.fault is None, w.fault
            path = self.tmp / "game.json"
            w.consent_records_dir = str(w.consent_records_dir)
            replay.save_to_file(w, path)
            data = json.loads(json.dumps(w.save()))
            lines = [(x.tick, x.kind, x.text) for x in w.log.all()]
            crews = self.crews(w)
        for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
            copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
            assert [(x.tick, x.kind, x.text) for x in copy.log.all()] == lines, road
            assert copy.log.digest() == w.log.digest(), road
            assert self.crews(copy) == crews, road
        opened, report = replay.load_report(path, ship_factory)
        assert report.how == "checkpoint", report.words
        assert opened.log.digest() == w.log.digest() and self.crews(opened) == crews
        # and by its journal alone, as a save of the same build opens with no checkpoint
        # beside it: it opens, and says nothing of a game that parted
        alone = self.tmp / "alone"
        alone.mkdir()
        (alone / "game.json").write_bytes(path.read_bytes())
        opened, report = replay.load_report(alone / "game.json", ship_factory)
        assert report.how == "replay", report.words
        assert opened.log.digest() == w.log.digest(), report.words


@pytest.fixture
def play(tmp_path):
    made: list[Play] = []

    def make(ships: tuple[str, ...] = ()) -> Play:
        made.append(Play(tmp_path, ships))
        return made[-1]

    yield make
    for p in made:
        p.close()


@pytest.mark.parametrize("station", ["officer of the watch", "master", "lookout"])
def test_the_player_sat_there_first_and_a_model_comes_after(play, station):
    p = play()
    with p.d.lock:
        seat_player(p.w, station)
    p.d.tick(300)
    assert p.order(f"stand down the {station.split()[0]}") != "order.rejected"
    p.d.tick(60)
    p.come(station.split()[0])
    p.d.tick(60)
    p.the_same_by_all_three_roads()


@pytest.mark.parametrize("station", ["captain", "officer"])
def test_the_owner_in_a_boat_and_then_a_model_at_a_station(play, station):
    p = play()
    assert p.order("go to the boat") != "order.rejected"
    p.d.tick(60)
    assert p.order("come alongside") != "order.rejected"
    p.d.tick(600)
    p.come(station)
    p.d.tick(60)
    p.the_same_by_all_three_roads()


def test_another_ships_own_log_while_she_sleeps_between_two_stations(play):
    """The narrow one: her captain seated; her seats given up; the frigate stands away until
    she is beyond the range and sleeps; and then her lookout's station is taken by hand."""
    p = play(("X",))
    p.world(f"seat: {MODEL} as captain of X for 20 samples")
    p.come("captain", "X")
    p.d.tick(60)
    p.world("unseat: X, enough")
    p.order("steer south")
    p.order("make sail")
    crew = p.w.vessels.find("X").crew
    for _ in range(60):
        p.d.tick(600)
        if crew.shape != "full":
            break
    assert crew.shape != "full"
    p.come("lookout", "X", ANOTHER)
    p.the_same_by_all_three_roads()


@pytest.mark.parametrize(
    "orders, station",
    [
        (("send for the first lieutenant",), "officer"),
        (("send for the master",), "master"),
        (("every glass then tell the surgeon all is well",), "master"),
        (("go to the cabin", "send for the first lieutenant", "go to the quarterdeck"), "officer"),
    ],
)
def test_the_captains_ordinary_orders_and_then_a_model_at_a_station(play, orders, station):
    """Orders whose answers say where an officer is, or which stations may be told: given
    before anybody is at the station, and a model comes to it ten minutes on."""
    p = play()
    for words in orders:
        p.order(words)
        p.d.tick(120)
    p.d.tick(600)
    p.come(station)
    p.d.tick(60)
    p.the_same_by_all_three_roads()
