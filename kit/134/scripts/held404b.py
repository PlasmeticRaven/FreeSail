"""404: held by a model, told, then the station given back; and held and asleep."""
import sys
sys.path[:0] = [".", "tests"]
from tests.test_squadrons import convoy_world
from tests import test_prize_home as T
from freesail.world.crews import demote
who = sys.argv[1]
w, sq, harpy = convoy_world(cap=2)
w.scenario.crewed = {"range_nm": 200.0}
w.run(300)
v = next(v for v in w.vessels.vessels if v.id in sq.others() and v.crew and v.crew.awake); hull = v.crew
h = T._a_model_at_her_captains_station(hull); w.run(3)
if who == "asleep":
    w.scenario.crewed = {"range_nm": -2.0}; demote(w, v); w.run(60)
print("before", v.name, hull.awake, hull.captain.state, hull.captain.held, v.station_held(), v.state, v.plan, v.brain.state)
n = len(hull.log); harpy.done = True
w.run(180)
print("after", v.id in w.vessels.vessels or v in w.vessels.vessels, hull.awake, v.done, hull.captain.state, v.state, v.plan, round(v.speed_kn, 1), v.squadron == "", v.under_orders_of == "")
print([e.text for e in hull.log[n:] if "parted" in e.kind])
h.leave("the test is done", how="the test", final=True); w.run(300)
print("given back", hull.awake, hull.captain.state, [l.words for l in hull.captain.legs], v.state, [l[:1] + l[2:] for l in v.plan], hull.standing.books_loaded())
if who == "asleep":
    b = v.brain
    print("brain", b.state, b.planned, b.intent.words, v.station_held())
    for i in range(6):
        w.run(600); print(w.clock.tick, b.state, b.planned, v.state, [l[:1] + l[2:] for l in v.plan], round(v.speed_kn, 1))
