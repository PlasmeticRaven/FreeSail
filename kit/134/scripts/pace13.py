import os, sys
sys.path.insert(0, os.getcwd())
from freesail import units
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf = load_scenario("data/scenarios/captive.yaml"); w = make_scenario_world(sf); begin(w, sf)
w.run(300)
sq = w.squadrons.sets[0]; b = w.vessels.get("the ship"); d = w.vessels.get("didon")
print(type(b).__name__, b.plan, b.state, sq.prizes, sq.members, getattr(b, "polar", None) and b.polar.closest_deg, b.sailing_factor, b.sail_state)
for off in (45, 60, 67, 80, 90, 135, 180):
    print(off, round(b.pace_kn(225 + off, 225, 15), 2), round(d.pace_kn(225 + off, 225, 15), 2))
print(sq.pace_factor, w.captain.state, getattr(w.captain, "intent", None))
