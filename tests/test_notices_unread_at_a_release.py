"""Carried fault 652, its one part built: what lies unread in a station's notices when it is
released is never read to another model seated there after.

Notices are read at a sample and a released station has none; a release did not empty them and
a seating again did not either. So the sentence laid for a model whose person was killed ("You
are killed: ... Your person is dead and the station ends with him; ...") was read by no door
to that model, and WAS the first notice of the next model admitted to the station.

(Whether the first model is given those words as it is let go, and whether a dead man's
station may be taken again at all, are the owner's questions, and nothing of them is here.)

No program of any maker is started and no model asked: the doors are the tests' own.
"""

from __future__ import annotations

import random

import pytest

pytest.importorskip("fastapi")

from test_directors_last_word import OFFICER, WEIGHTS  # noqa: E402
from test_mcp_server import Game  # noqa: E402

from freesail.agents import consent  # noqa: E402

OTHER = "made-up-model-the-second-7"
SENTENCE = "You are killed: a round shot."


def test_the_next_model_seated_is_not_read_what_was_said_to_the_one_before(tmp_path):
    for name in (WEIGHTS, OTHER):
        consent.Record(name, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
            tmp_path / "consent"
        )
    g = Game(tmp_path)
    w = g.world
    w.consent_records_dir = str(tmp_path / "consent")
    r = g.http.post("/api/agents/officer", json={"model_name": WEIGHTS, "door": "api"})
    assert r.status_code == 200, r.text
    g.driver.tick(120)
    h = w.agents[OFFICER]
    person = next(p for p, held in w.needs.stationed() if held is h)
    sailor = w.ship.extra["crew"].by_id[person.sailor_id]
    with g.driver.lock:
        w.health.hit(sailor, True, random.Random(1), w.clock.tick, how="a round shot")
    assert h.agent.released
    assert any(SENTENCE in n for n in h.agent.notices)  # laid, and read by nobody
    g.driver.tick(120)
    # another model is admitted to the station (as the game admits it today)
    r = g.http.post("/api/agents/officer", json={"model_name": OTHER, "door": "api"})
    assert r.status_code == 200, r.text
    key = r.json()["key"]
    assert not any(SENTENCE in n for n in h.agent.notices)
    g.driver.tick(600)
    turns = g.http.get(
        "/api/agents/officer/turns", params={"since": 0, "wait": 0.0, "key": key}
    ).json()["turns"]
    assert turns, "the new model has its first sample"
    assert SENTENCE not in " ".join(str(t) for t in turns)
