"""hulllog.py OUT SCENARIO HOURS HULL...: a shipped day with no orders; those hulls' own logs, whole, and their place, speed and
detail every ten minutes, to OUT."""
import os, sys
sys.path.insert(0, os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
out, scen, hours, want = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4:]
sf = load_scenario(f"data/scenarios/{scen}.yaml"); w = make_scenario_world(sf); begin(w, sf)
rows = []; seen = {}
for m in range(int(hours * 6)):
    w.run(600)
    for k, h in w.hulls.items():
        if str(k) not in want: continue
        p = h.position; c = getattr(h, "captain", None)
        rows.append((w.clock.tick if hasattr(w, "clock") else (m + 1) * 600, str(k), "AT", f"{p.lat_deg:.5f} {p.lon_deg:.5f} {getattr(c, 'state', None)} {getattr(h, 'detail', None)}"))
        ev = list(getattr(h, "log", None) or [])
        for e in ev[seen.get(k, 0):]: rows.append((e.tick, str(k), e.kind, e.text.replace("\n", " ")))
        seen[k] = len(ev)
with open(out, "w") as f:
    for r in sorted(rows, key=lambda r: r[0]): print(*r, file=f)
