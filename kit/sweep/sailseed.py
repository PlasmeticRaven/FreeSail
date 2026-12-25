"""A shipped scenario sailed twelve hours at its seed 7: its log, digest, and every vessel's place each ten minutes.
python3 sail.py ROOT TAG SCENARIO"""
import sys, os, json, time
root, tag, name, seed = sys.argv[1:5]; seed=int(seed); sys.path.insert(0, root); os.chdir(root); t0 = time.time()
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf = load_scenario(f"data/scenarios/{name}.yaml")
try: w = make_scenario_world(sf, seed=seed)
except TypeError: w = make_scenario_world(sf)
begin(w, sf); track = []
for k in range(72):
    w.run(600); track.append([w.clock.tick, [round(w.position.lat_deg, 6), round(w.position.lon_deg, 6)], {v.id: [round(v.position.lat_deg, 6), round(v.position.lon_deg, 6)] for v in w.vessels.vessels if getattr(v, "position", None) is not None}])
json.dump({"seed": w.seed if hasattr(w, "seed") else None, "lines": len(w.log), "digest": w.log.digest()[:16], "end": [w.position.lat_deg, w.position.lon_deg], "events": [[e.tick, str(e.actor), e.kind, e.text] for e in w.log], "track": track}, open(f"/scratch/p147/sweep/{tag}-{name}-s{seed}.json", "w"))
print(tag, name, seed, len(w.log), w.log.digest()[:16], round(time.time() - t0), "s", flush=True)
