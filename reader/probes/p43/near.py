import sys; sys.path[:0] = ["tests", "."]
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.api import queries
from freesail.world.geo import bearing_and_distance
for n in ("smack-falmouth", "lugger-roscoff", "convoy", "dispatches-falmouth", "first-passage", "merchant-ship"):
    sf = load_scenario(f"data/scenarios/{n}.yaml"); w = make_scenario_world(sf); begin(w, sf)
    for t in (0, 600):
        w.run(t); s = queries.snapshot(w)
        near = [(v.name, v.kind, v.state, round(bearing_and_distance(w.position, v.position)[1]), v.speed_kn, getattr(v, "sails", None) or getattr(v, "sail_words", None)) for v in w.vessels.vessels if v.position and bearing_and_distance(w.position, v.position)[1] < 1000]
        print(n, "tick", w.clock.tick, near, "| served", [(x.get("at"), x.get("length_m"), x.get("sails") if not isinstance(x.get("sails"), list) else [q.get("state") for q in x["sails"]][:6]) for x in (s.get("ships") or []) if x.get("at") and abs(x["at"][0]) + abs(x["at"][1]) < 1000])
