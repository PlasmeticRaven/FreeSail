"""Carried fault 669: an act made inside the World's second says so, and whose second it was.

A tick's number is on two kinds of a station's acts: what was made INSIDE the second (a turn
the game opened) and what its door sent AFTER the whole second (its reply). A replay by the
acts gave both between two ticks. For a station on a hull that is not the one followed that
was too late for the first kind: the captain comes back aboard from his launch in a whole
minute's second, the lookout's line of that minute wakes his officer in the SHIP's second, and
the launch's log is written into the ship's after it, in the launch's; by the acts the
officer's turn stood after the launch's lines.

The mend: one word more on an act made inside a second, the hull whose second it was
(`acts.IN_THE_SECOND`); a replay by the acts gives such acts where that hull's second ends,
when she is not the one followed (`acts.hulls_second_ended`). An act without the word (a save
of before) is given between the ticks as it was.

No program of any maker is started and no model asked: the stations are the tests' own.
"""

from __future__ import annotations

import json
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from test_claude_door import no_real_program  # noqa: E402, F401  (autouse here too)
from test_directors_last_word import OFFICER, UNTIL, WEIGHTS  # noqa: E402
from test_kept_seat import read_whole  # noqa: E402
from test_replies_placed import call  # noqa: E402
from test_seat_kept_while_he_is_away import _into_the_launch, _ordered, _seated  # noqa: E402

from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.harness import all_agents  # noqa: E402
from freesail.agents.model import Reply  # noqa: E402
from freesail.agents.remote import GameClient  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import acts, replay  # noqa: E402

IDLE = call("stand_by", until="a notable event")


def _there_and_back(tmp_path, away: int) -> tuple[Any, Any, int]:
    """The officer a model's, standing by until a notable event and answered between two ticks
    as it is woken; the captain to his launch, `away` seconds, `come alongside`, and aboard
    again. The World, the ship, and the second he is aboard in; twenty seconds more are played."""
    g, ship, _ = _seated(tmp_path, "")
    w = g.world
    _ordered(g, "500 samples")
    client = GameClient("http://localhost:8000", "officer", http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0.0, slice_s=0.05, tell_owner=lambda text: None)
    read_whole(b, b.serve("state", {}))
    b.serve("stand_by", UNTIL)
    g.driver.tick(120)
    _into_the_launch(g, ship)

    def answer() -> None:
        for _name, h, _w in all_agents(w):
            if h.open_sample is not None and not h.agent.released:
                h.deliver(Reply(calls=(IDLE,)))

    for _ in range(away):
        g.driver.tick(1)
        answer()
    answer()
    g.driver.submit("come alongside")
    while w.own is not ship:
        assert w.clock.tick < 6000, "he was to be aboard again within the hour"
        g.driver.tick(1)
        answer()
    at = w.clock.tick
    g.driver.tick(20)
    answer()
    assert not ship.agents[OFFICER].agent.released
    return w, ship, at


def _lines(world: Any) -> list[tuple[int, str, str]]:
    return [(e.tick, e.kind, e.text) for e in world.log.all()]


@pytest.mark.parametrize("away", [102, 67], ids=["on the minute", "off it"])
def test_the_officer_woken_as_his_captain_comes_aboard_replays_by_both_roads(tmp_path, away):
    w, ship, at = _there_and_back(tmp_path, away)
    assert (at % 60 == 0) is (away == 102), f"aboard at {at}: the scene's length must be found anew"
    woken = [a for a in w.station_acts if a["tick"] == at and a.get("station") == OFFICER]
    inside = [a for a in woken if a.get(acts.IN_THE_SECOND)]
    after = [a for a in woken if not a.get(acts.IN_THE_SECOND)]
    assert inside and after, "a turn opened inside the second, and its reply after it"
    assert woken == inside + after  # and in that order
    # on the minute it is the ship's own second that woke him (her lookout's line); off it the
    # launch's, which wrote into her as she came alongside
    whose = {a[acts.IN_THE_SECOND] for a in inside}
    assert whose == ({str(ship.id)} if away == 102 else {f"{ship.id}:launch"}), whose
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert _lines(copy) == _lines(w), road
        assert copy.log.digest() == w.log.digest(), road
        if road == replay.BY_ACTS:  # (the transcript's road keeps its own record of acts)
            assert copy.save()["station_acts"] == data["station_acts"], road


def test_a_save_of_before_has_no_such_word_and_is_replayed_as_it_was(tmp_path):
    """The same game's save with the word taken from every act, as a build of before wrote it:
    by the acts it parts at the second of his return exactly as it did (the launch's line
    before the officer's turn), and the record of acts comes back as it was read, no word
    added to it."""
    w, _ship, at = _there_and_back(tmp_path, 102)
    data = json.loads(json.dumps(w.save()))
    for a in data["station_acts"]:
        a.pop(acts.IN_THE_SECOND, None)
    copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=replay.BY_ACTS)
    assert copy.save()["station_acts"] == data["station_acts"]
    mine, theirs = _lines(w), _lines(copy)
    assert sorted(mine) == sorted(theirs) and mine != theirs
    first = next(i for i, (x, y) in enumerate(zip(mine, theirs, strict=True)) if x != y)
    assert mine[first][:2] == (at, "agent.resumed") and theirs[first][:2] == (at, "boat.log")
    assert copy.state() == w.state()
