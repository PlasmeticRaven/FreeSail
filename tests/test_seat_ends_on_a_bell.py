"""Carried fault 632: a director's seat of hours that ends on a bell replays by the acts.

The minute's keeping of the director's seats stands a station down INSIDE the World's tick,
before the tick's bell is struck. A replay by the acts gave a station's acts between two ticks:
the bell, and then the stand-down, where the play had them the other way round. It wants the
seat taken on a half hour, and a game's first second is one: a director seats a model for hours
as the game begins. The replay now gives the station's lines where the World stood it down
(`core.acts.stood_down_in_the_tick`).

No program of any maker is started and no model asked: the station is a bridge of the tests'.
"""

from __future__ import annotations

import json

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
from freesail.world.orders import director_seats  # noqa: E402


@pytest.mark.parametrize("taken_at", [0, 1800, 417])
def test_a_seat_of_hours_stood_down_by_the_look_replays_by_both_roads(tmp_path, taken_at):
    """Taken at the game's first second, on a later half hour, and at a second that is no
    bell's: an hour of the game on, the look stands the station down; at the two first a bell
    is struck in the same second, after it."""
    consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        tmp_path / "consent"
    )
    g = Game(tmp_path)
    w, driver = g.world, g.driver
    w.consent_records_dir = str(tmp_path / "consent")
    w.scenario.director = {"models": [WEIGHTS], "seats": 2, "seats_in_voyage": 4}
    D.set_brief(w, "quiet-passage", source="the test")
    if taken_at:
        driver.tick(taken_at)
    with driver.lock:
        e = w.world_order(f"seat: {WEIGHTS} as officer for 1 hours", "the director")
    assert e.data["result"] == "done", e.text
    client = GameClient("http://localhost:8000", "officer", http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    read_whole(b, b.serve("state", {}))
    b.serve("stand_by", UNTIL)
    officer = w.agents[OFFICER]
    assert director_seats(w)[KEY]["admitted"] == taken_at
    driver.tick(3600 + 120)
    ended = taken_at + 3600 if taken_at % 60 == 0 else (taken_at + 3600) // 60 * 60 + 60
    assert officer.agent.released and officer.agent.released_tick == ended
    kinds = [x.kind for x in w.log.all() if x.tick == ended]
    assert "agent.stopped" in kinds
    assert ("clock.bell" in kinds) is (taken_at % 1800 == 0)
    if "clock.bell" in kinds:
        assert kinds.index("agent.stopped") < kinds.index("clock.bell")  # as the play wrote them
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert [(x.tick, x.kind, x.text) for x in copy.log.all()] == [
            (x.tick, x.kind, x.text) for x in w.log.all()
        ], road
        assert copy.log.digest() == w.log.digest(), road
        assert copy.agents[OFFICER].agent.released and not director_seats(copy), road
        if road == replay.BY_ACTS:
            assert copy.save()["station_acts"] == data["station_acts"], road
