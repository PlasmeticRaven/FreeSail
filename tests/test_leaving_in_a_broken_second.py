"""Truth 7-998, carried fault 302: a model that leaves in a second that then breaks has left. The
second is taken out of the game's record, and the leaving went with it: every later save of the
stopped game had the station held again, and a model that had left for good was barred from
nothing. A leaving is the model's own word, and is kept as of the last whole second; what the game
itself did in the second (a station let go as her ship strikes) is undone with it."""

from __future__ import annotations

import json
from typing import Any

import pytest

from freesail.agents import OPT_OUT_TOKEN, Harness, Reply, SamplingPolicy
from freesail.agents.agent import officer
from freesail.agents.fake import Fake, call
from freesail.agents.harness import seating
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from tests.test_clock_fault import ROADS, SAID, Broken, _held, frigate_world, tick_breaks
from tests.test_crews import hove_to_world

BRIG = (
    'ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth, intent: '
    "bound for Falmouth"
)
OURS, HERS = "a model aboard us", "a model aboard the X"
NOTE = "Nothing in sight, and the glass steady."
WAYS = {
    "for good": Reply(calls=(call("opt_out", reason="Enough.", final=True),)),
    "by the token": Reply(text=OPT_OUT_TOKEN),
    "a stand-down with a note": Reply(calls=(call("stand_down", note=NOTE),)),
    "a stand-down and no note": Reply(calls=(call("stand_down"),)),
}


@pytest.mark.parametrize("way", WAYS)
@pytest.mark.parametrize("who", [OURS, HERS])
def test_truth_7_998_a_model_that_leaves_in_a_second_that_breaks_has_left(
    who, way, monkeypatch, tmp_path
):
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    goes: set[str] = set()

    def seated(hull: Any, name: str) -> Harness:
        def act(last: Any, turns: Any) -> Reply:
            if "tool_results" in last:
                return Reply()
            return WAYS[way] if name in goes else Reply(calls=(call("journal", note="Here."),))

        policy = SamplingPolicy.in_lockstep(60, "urgent")
        h = Harness(hull, officer(policy, world=hull), Fake([act], loop=True))
        h.model_name, h.door, h.save_fn = name, "mcp", lambda *_: None
        h.start()
        return h

    held = {OURS: seated(w.first_hull, OURS), HERS: seated(w.vessels.find("X").crew, HERS)}
    w.run(70)
    goes.add(who)
    whole, gone = World._second, held[who].agent

    def breaks_as_it_leaves(self: World) -> None:
        whole(self)
        if self.is_followed and gone.released:
            raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", breaks_as_it_leaves)
        for _ in range(61):
            if gone.leavings:
                break
            try:
                w.tick()
            except Broken:
                break
    kept = w.fault.kept
    assert w.clock.tick == kept and gone.released
    (left,) = gone.leavings  # once, and of the last whole second
    assert left.tick == kept and left.final is (way == "for good")
    notes = [e.text for e in held[who].journal.entries if e.kind == "agent.handover"]
    assert [NOTE in n for n in notes] == ([True] if way == "a stand-down with a note" else [])

    saved = json.loads(json.dumps(w.save()))
    for road in ROADS:
        got = replay.replay(saved, ship_factory, road=road)
        assert got.clock.tick == kept
        on_watch = [
            h.model_name
            for hull in got.hulls.values()
            for h in hull.agents.values()
            if not h.agent.released
        ]
        assert on_watch == [name for name in held if name != who], road
        rule = seating(got, "captain", who)
        if way.startswith("a stand-down"):
            assert rule.ok and not rule.ask_again, road
        else:
            assert rule.ask_again if way == "by the token" else not rule.ok, road
        for hid, hull in w.hulls.items():
            assert got.hulls[hid].log.digest() == hull.log.digest(), (road, hid)
            for name, journal in hull.agent_journals.items():
                assert got.hulls[hid].agent_journals[name].save() == journal.save(), (road, hid)


def test_truth_7_998_with_the_deck_a_stand_down_and_a_leaving_after_it_are_both_kept(monkeypatch):
    """The lieutenant with the deck stands down with his note, and his model then leaves for good,
    all in the second that breaks: both are in the record, in their order, and the deck is back."""
    w = frigate_world()
    h = _held(w, "second officer", every=30)
    him = w.stations.holder("second officer").name
    w.submit(f"{him}, you have the deck")
    w.run(29)
    assert h.agent.deck
    h.model = Fake([Reply(calls=(call("stand_down", note=NOTE),))], loop=True)
    whole = World._second

    def leaves_twice(self: World) -> None:
        whole(self)
        assert h.agent.released
        last = Reply(calls=(call("opt_out", reason="And gone.", final=True),))
        assert h.heard_after_release(last, h.model_name)
        raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", leaves_twice)
        tick_breaks(w)
    saved = json.loads(json.dumps(w.save()))
    games = [replay.replay(saved, ship_factory, road=r) for r in ROADS]
    for game in (w, *games):
        a = game.agents["second officer"].agent
        assert [(x.how, x.tick, x.final) for x in a.leavings] == [
            ("stood down", 29, False),
            ("opted out", 29, True),
        ]
        assert a.released and not a.deck and game.log.digest() == w.log.digest()
        assert not seating(game, "captain", h.model_name).ok
        assert any(NOTE in e.text for e in game.log.all() if e.tick == 29)
