"""Carried fault 564: an `unseat` given as an input replays by its acts to the log of the play.

Found on 1 January 2027 by the replay of another piece of work, and older than it. A station
held by a model under a director's seat, stood down by an `unseat` that is an INPUT of the save
(the owner's own `world: unseat:`, the director's at the console): in play the station's
stand-down line is written inside the order, before the order's own line. A replay by the
transcript gave the same. A replay BY THE ACTS gave the order's line first and the station's
after it, since the station's lines are its acts and were given after the input: the same
lines, the other way round, and another digest. The replay had this case and its mend for a
station stood down by its unbinding (package 42); the same is done here, the station's release
left to the order, whose words say whom it stood down.

No program of any maker is started and no model asked: the station is a bridge of the tests'.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from test_kept_seat import read_whole  # noqa: E402
from test_mcp_server import Game  # noqa: E402

from freesail.agents import consent  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.remote import GameClient  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402

# (a name of the tests' own with no " as " in it, which the seat's form reads the station after)
MODEL = "made-up-model-of-the-watch-8"
OFFICER = "officer of the watch"
KEY = f"own/{OFFICER}"


def _an_officer_under_a_seat(tmp_path: Path) -> tuple[Any, Any]:
    consent.Record(MODEL, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        tmp_path / "consent"
    )
    g = Game(tmp_path)
    w = g.world
    w.consent_records_dir = str(tmp_path / "consent")
    w.scenario.director = {"models": [MODEL], "seats": 2, "seats_in_voyage": 4}
    e = w.world_order(f"seat: {MODEL} as officer for 20 samples", "the director")
    assert e.data["result"] == "done", e.text
    client = GameClient("http://localhost:8000", "officer", http=g.http)
    b = M.Bridge(client, MODEL, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    read_whole(b, b.serve("state", {}))
    b.serve("stand_by", {"until": "eight bells"})
    assert director_seats(w)[KEY].get("admitted") is not None
    return g, w.agents[OFFICER]


@pytest.mark.parametrize("source", ["the owner", "the director"])
def test_an_unseat_given_as_an_input_replays_by_both_roads_to_the_log_of_the_play(tmp_path, source):
    g, officer = _an_officer_under_a_seat(tmp_path)
    w = g.world
    g.driver.tick(120)
    with g.driver.lock:
        e = w.world_order("unseat: officer, the watch is relieved", source)
    assert e.data["result"] == "done" and officer.agent.released
    at = [x.kind for x in w.log.all() if x.tick == 120]
    assert at.index("agent.stopped") < at.index("world.order")  # as the play wrote them
    g.driver.tick(120)
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert [x.kind for x in copy.log.all() if x.tick == 120] == at, road
        assert copy.log.digest() == w.log.digest(), road
        assert copy.agents[OFFICER].agent.released and not director_seats(copy), road
