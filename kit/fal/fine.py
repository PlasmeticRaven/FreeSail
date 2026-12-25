"""The prize's own track by the Black Rock, each ten seconds: python3 fine.py ROOT TAG SEED"""
import sys, os, json, math
root, tag, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]); sys.path.insert(0, root); os.chdir(root)
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf = load_scenario("data/scenarios/prize-home.yaml"); w = make_scenario_world(sf, seed=seed); begin(w, sf)
R = (50.14536, -5.03324); w.run(30000); out = []
v = next(v for v in w.vessels.vessels if v.id == "deux-freres")
near = (1e9, 0)
for k in range(300):
    w.run(10); p = v.position; d = math.hypot((p.lat_deg - R[0]) * 111120, (p.lon_deg - R[1]) * 71200)
    out.append((w.clock.tick, round(p.lat_deg, 5), round(p.lon_deg, 5), round(d))); near = min(near, (d, w.clock.tick))
json.dump(out, open(f"/scratch/p147/fal/fine-{tag}-{seed}.json", "w"))
print(tag, seed, "nearest the rock's mark %.0f m at %d" % near, "| still from", next((a[0] for a, b in zip(out, out[1:]) if a[1:] == b[1:]), None), "at", next((a[1:] for a, b in zip(out, out[1:]) if a[1:] == b[1:]), None), flush=True)
