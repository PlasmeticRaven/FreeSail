"""Case 12's Amazon: her reefs, topgallants and way beside her prize, every 10 minutes (run in a tree): amz492.py HOURS"""
import os, sys
sys.path.insert(0, os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance
sf = load_scenario("data/scenarios/prize-home.yaml"); w = make_scenario_world(sf); begin(w, sf); w.run(240)
sq = next(s for s in w.squadrons.sets if s.prizes)
pz = next(iter(sq.prizes)); last = {}
old = sq._set_perception
def see(world, cap, p):
    last.update(way=round(float(p.speed_kn), 1), reefs=p.topsail_reefs, st=cap.state); return old(world, cap, p)
sq._set_perception = see
while w.clock.tick < float(sys.argv[1]) * 3600 + 240:
    w.run(600)
    v = w.vessels.get(pz); s = w.ship
    tg = sum(1 for i in s.groups.get("topgallants", []) if getattr(s.sails[i], "is_set", False) or "set" == str(getattr(s.sails[i], "state", "")).split(".")[-1].lower())
    d = bearing_and_distance(w.position, v.position)[1] / 1852
    n = sum("shortening sail (the squadron" in e.text for e in w.log)
    print(w.clock.tick, last, "tg", tg, "prize %.2f nm" % d, "in company" if pz in sq.prizes else "PARTED", getattr(v, "state", ""), "shortened", n, flush=True)
