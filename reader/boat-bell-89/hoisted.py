# ruff: noqa
"""657: the officer in the launch pulls back and stands by until a bell; he is hoisted in before it. And (disk) 216 where the save at the leaving fails."""
import os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
from freesail.agents.agent import officer, captain
from tests.test_crews import hove_to_world
def go(until, orders):
    w = hove_to_world(); bid, turns = list(orders), []
    def act(last, t):
        if bid:
            x = bid.pop(0); return reply("", call("submit_order", text=x))
        turns.append((w.clock.tick, str((last or {}).get("reason", ""))[:80], h.world.ship.name)); return reply("", call("stand_by", until=until if len(turns) == 1 else "an urgent event"))
    h = Harness(w.first_hull, officer(SamplingPolicy.in_lockstep(20, "urgent", "urgent"), world=w.first_hull), Fake([act], loop=True), save=lambda *_: None); h.model_name = "a-made-up-model"; h.start()
    w.run(3700); print(until, orders[-1], "| turns", turns, "|", [(e.tick, e.text[:60]) for e in w.first_hull.log if e.kind in ("boat.hoisted_in", "clock.bell", "boat.manned")], "| he is in", h.world.ship.name, h.agent.state)
go("five bells", ["go to the boat", "out oars", "give way", "steer north", "come alongside"]); go("five bells", ["go to the boat", "out oars", "give way", "steer north"])
if "disk" in sys.argv:
    from tests import test_hails as H; from tests.test_boat_command import Bid, nancy; from freesail.core import replay; from freesail.world.water import WaterState; import tempfile; from pathlib import Path
    w = replay.read_checkpoint(H._within_hail(H.CREWED, Path(tempfile.mkdtemp()) / "c.ckpt"))[1]; n = nancy(w); a, b = Bid(w, n, captain), Bid(w, n, officer); w.run(30)
    def full(*_): raise OSError(28, "No space left on device")
    a.h.save_fn = full
    with w.as_hull(n): n.water._founder(WaterState(), w.clock.tick)
    try: w.run(120); print("ran on", w.clock.tick, a.h.agent.released_reason, "|", b.h.agent.released_reason)
    except BaseException as e: print("disk full at the leaving: the second raised", type(e).__name__, e, "| tick", w.clock.tick, "fault", bool(w.fault))
if "hand" in sys.argv:
    # she is hoisted in by the game's own road, called by my hand, while he stands by in her
    from freesail.world import boats as B
    for at in (900, 1799, 1800):
        w = hove_to_world(); bid, turns = ["go to the boat", "out oars"], []
        def act(last, t):
            if bid: return reply("", call("submit_order", text=bid.pop(0)))
            turns.append((w.clock.tick, h.world.ship.name)); return reply("", call("stand_by", until="five bells" if len(turns) == 1 else "an urgent event"))
        h = Harness(w.first_hull, officer(SamplingPolicy.in_lockstep(20, "urgent", "urgent"), world=w.first_hull), Fake([act], loop=True), save=lambda *_: None); h.model_name = "a-made-up-model"; h.start()
        w.run(at); print("hoisted in at", at, "|", str(B.hoist_in(w, h.world))[:80]); w.run(3700 - at); print("    turns", turns)
