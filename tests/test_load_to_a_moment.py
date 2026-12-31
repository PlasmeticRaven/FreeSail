"""Truth 7-998, carried fault 345: a save loaded to a tick before its end is handed over there, and
"what the save holds after it is left out, and the game goes on from it". By the transcripts, the
road of a build's own save, it was not left out: each station's recorded replies, stand-downs and
seatings came again at their old ticks, whoever had the station by then. By the acts none did, and
the two roads made two games of one save."""

from __future__ import annotations

import json
from typing import Any

import pytest

from freesail.agents import Reply
from freesail.agents.fake import Fake, call
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.crews import station_world
from tests.test_clock_fault import ROADS, _apart, _held
from tests.test_crews import hove_to_world
from tests.test_ship_not_there import BRIG

# what the two roads write otherwise in a station's state among its acts, of a load to the save's
# end as of any: where in the play it was seated, and the mark of a reading said twice
OTHERWISE = {
    "sail_salt",
    *(
        f"station_acts[].{state}.{k}"
        for state in ("seated.state", "state")
        for k in ("_start_after_inputs", "_start_after_orders", "agent.repeat_digest")
    ),
}


def _speaks(words: str) -> Fake:
    def act(last: Any, turns: Any) -> Reply:
        if "tool_results" in last:
            return Reply()
        said = call("submit_order", text="say all is well")
        return Reply(calls=(call("journal", note=words), said))

    return Fake([act], loop=True)


@pytest.fixture(scope="module")
def played() -> dict[str, Any]:
    """Our second officer from 30, stood down at 70, and another model at his station from 120; our
    third from 90; and the X's captain from 30: each writes and gives an order every half minute."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(30)
    second = _held(w, "second officer", every=30)
    second.model = _speaks("one")
    hers = _held(station_world(w, "X")[1], "captain", every=30)
    hers.model = _speaks("hers")
    w.run(40)
    second.door_act("stand_down", "the driver stopped", "the door")
    w.run(20)
    _held(w, "third officer", every=30).model = _speaks("three")
    w.run(30)
    second.reseat(_speaks("two"), identity="another", door="runner")
    w.run(60)
    return json.loads(json.dumps(w.save()))


@pytest.mark.parametrize("to", [0, 20, 50, 80, 100, 130, None])
def test_truth_7_998_a_game_loaded_to_a_moment_is_one_game_by_either_road(to, played):
    games = [replay.replay(played, ship_factory, road=road, until_tick=to) for road in ROADS]
    at = games[0].clock.tick
    for more in (0, 90):
        for w in games:
            w.run(more)
        one, other = (json.loads(json.dumps(w.save())) for w in games)
        assert set(_apart(one, other)) <= OTHERWISE, more
    if to is None:
        return
    for w in games:
        for hull in w.hulls.values():
            for h in hull.agents.values():
                # nobody wrote, spoke, went or came of himself after it
                assert h.started and h.agent.stationed_tick <= at
                assert not [e for e in h.transcript if e["tick"] > at]
                assert h.agent.released_tick is None or h.agent.released_tick <= at


def test_a_model_takes_up_a_station_at_the_moment_loaded_and_is_the_one_heard(played):
    """What the player loads to an earlier moment for: another way from there."""
    w = replay.replay(played, ship_factory, until_tick=50)
    h = w.agents["second officer"]
    h.take_over(_speaks("another way"))
    w.run(90)
    assert h.agent.state == "stationed"  # and was not stood down at 70, as in the play
    notes = [e.text for e in h.journal.entries if e.kind == "note" and e.tick > 50]
    assert notes and set(notes) == {"another way"}
