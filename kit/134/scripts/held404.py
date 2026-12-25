"""A member awake, her captain's station held by a model, the player's order over her, or neither;
and one of a detached division; the commodore (or the division's leader) done with the sea."""
import sys
sys.path[:0] = [".", "tests"]
from freesail.world.geo import bearing_and_distance as bd, destination
from tests.test_squadrons import convoy_world
from tests import test_prize_home as T
who = sys.argv[1]
w, sq, harpy = convoy_world(cap=3)
m = w.vessels.get(sq.members[1])
if who == "division":
    w.crewed_settings = {"cap": 0}
    w.run(180)
    ids = sq.members
    d = sq.detach(w, "the chase", ids[1], [ids[2], ids[3]])
    lead = w.vessels.get(ids[1]); mm = [w.vessels.get(i) for i in ids[2:4]]
    w.run(300)
    print("division", [(v.name, v.plan, round(v.speed_kn, 1), round(v.heading_deg)) for v in mm])
    lead.done = True
    for i in range(12):
        w.run(600)
        print(w.clock.tick, sq.members, list(sq.divisions), [(v.name, v.state, v.plan[:1], round(bd(v.position, harpy.position)[1] / 1852, 1), round(v.heading_deg)) for v in mm])
    raise SystemExit
# bring the player's ship within a mile of M0
at = destination(m.position, 0.0, 1500.0)
w.scenario.crewed = {"range_nm": 200.0}
w.run(240)
print("awake", [(v.name, bool(v.crew and v.crew.awake)) for v in w.vessels.vessels])
near = [v for v in w.vessels.vessels if v.crew is not None and v.crew.awake and v.id in sq.members and v is not harpy]
v = near[0]; hull = v.crew
print("she is", v.name, hull.captain.state, hull.captain.intent and hull.captain.intent.words)
if who == "model":
    h = T._a_model_at_her_captains_station(hull)
elif who == "player":
    with w.as_hull(hull): pass
    print(w.world_order(f'ship "{v.name}": her captain stands aside', "me").data.get("result"))
w.run(120)
n = len(hull.log)
print("before", hull.captain.state, hull.captain.held, hull.ship.extra.get("station"), hull.standing.books_loaded())
harpy.done = True
for i in range(10):
    w.run(300)
    print(w.clock.tick, v.id in sq.members, hull.captain.state, hull.ship.extra.get("station"), "%.1f kn %d" % (v.speed_kn, v.heading_deg), [l.words for l in hull.captain.legs[hull.captain.leg_i:]][:4], hull.standing.books_loaded())
print("told:")
for e in list(hull.log)[n:]: print("  ", e.kind, "|", e.text[:200])
