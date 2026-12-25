"""A member held by a model, let go of her set; asleep before or after it; then her station given back asleep.
held404d.py ROAD(done|detach) WHEN(asleep-before|asleep-after)"""
import sys
sys.path[:0] = [".", "tests"]
from tests.test_squadrons import convoy_world
from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
from freesail.agents.remote import make_station
def seat(hull):
    stand = reply("", call("stand_by", until="eight bells"))
    st = make_station(hull, "captain", SamplingPolicy.in_lockstep(600, "notable", "urgent"))
    h = Harness(hull, st, Fake([stand] * 60, when_done=stand), save=lambda w, r: None)
    h.model_name, h.door = "the fake captain", "runner"; h.start(); return h
from freesail.world.crews import demote
road, when = sys.argv[1:3]
w, sq, harpy = convoy_world(cap=2)
w.scenario.crewed = {"range_nm": 200.0}
w.run(300)
v = next(v for v in w.vessels.vessels if v.id in sq.others() and v.crew and v.crew.awake); hull = v.crew
h = seat(hull); w.run(3)
def sleep(): w.scenario.crewed = {"range_nm": -2.0}; demote(w, v); w.run(60)
b = v.brain
def see(t): print(t, "awake", hull.awake, "held", v.station_held(), "| captain", hull.captain.state, "| body", v.state, [l[:1] + l[2:] for l in v.plan], "%.1f kn" % v.speed_kn, "| brain", b.state, b.planned, "set", repr(v.squadron), flush=True)
if when == "asleep-before": sleep()
see("before")
if road == "done": harpy.done = True
else: print(w.world_order(f'squadron "the convoy": detach {v.name}', "me").data.get("result"))
w.run(180); see("let go")
if when == "asleep-after": sleep(); see("asleep")
h.leave("the test is done", how="the test", final=True); w.run(120); see("given back")
w.run(900); see("15 min on")
