"""Truth 7-998, carried fault 300: the save made as a model leaves has its leaving, whichever ship
it left. The save is written before the act that leaves is over, and has what the act did in the
stations' acts too, by which another build loads it without its checkpoint: a consort's model was
at her watch again, held, and one that had left for good was barred from nothing."""

from __future__ import annotations

import json
import threading
from typing import Any

import pytest

from freesail.agents import Harness, Reply, SamplingPolicy
from freesail.agents.agent import officer
from freesail.agents.fake import Fake, call
from freesail.agents.harness import seating
from freesail.agents.remote import Desk
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_crews import hove_to_world

BRIG = (
    'ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth, intent: '
    "bound for Falmouth"
)
OURS, HERS = "a model aboard us", "a model aboard the X"


@pytest.mark.parametrize("followed", ["the ship", "X"])
@pytest.mark.parametrize("how", ["between two seconds", "by its own reply, inside one"])
@pytest.mark.parametrize("way", ["opt_out", "stand_down"])
@pytest.mark.parametrize("who", [OURS, HERS])
def test_truth_7_998_the_save_made_at_a_leaving_has_it_whichever_ship_was_left(
    who, way, how, followed, tmp_path
):
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    if followed == "X":
        w.follow("X")
    desk = Desk(threading.RLock(), lambda: w, saves_dir=tmp_path, say=lambda words: None)
    desk.world()
    leaves: dict[str, bool] = {}

    def seated(hull: Any, name: str) -> Harness:
        def act(last: Any, turns: Any) -> Reply:
            if "tool_results" in last:
                return Reply()
            if leaves.get(name) and way == "opt_out":
                return Reply(calls=(call("opt_out", reason="Enough.", final=True),))
            if leaves.get(name):
                return Reply(calls=(call("stand_down", note="All well."),))
            return Reply(calls=(call("journal", note="Here."),))

        policy = SamplingPolicy.in_lockstep(60, "urgent")
        h = Harness(hull, officer(policy, world=hull), Fake([act], loop=True))
        h.model_name, h.door = name, "mcp"
        h.start()
        return h

    held = {OURS: seated(w.first_hull, OURS), HERS: seated(w.vessels.find("X").crew, HERS)}
    w.run(5)
    if how == "between two seconds":
        act = "leave" if way == "opt_out" else "stand_down"
        held[who].door_act(act, "Enough.", "the opt_out tool", final=way == "opt_out")
    else:
        leaves[who] = True
        for _ in range(61):
            w.run(1)
            if held[who].agent.released:
                break
    assert held[who].agent.released
    (path,) = tmp_path.glob("*.json")
    # the save alone, as it is loaded where the checkpoint beside it is another build's or lost
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        got = replay.replay(json.loads(path.read_text()), ship_factory, road=road)
        there = [
            h.model_name
            for hull in got.hulls.values()
            for h in hull.agents.values()
            if not h.agent.released
        ]
        assert there == [name for name in held if name != who], road
        assert seating(got, "captain", who).ok is (way == "stand_down"), road
