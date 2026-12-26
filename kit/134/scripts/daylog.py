"""A shipped day sailed with no orders on the tree it is started in, so that two trees can be laid side by side.
daylog.py OUTDIR SCENARIO HOURS: OUTDIR/SCENARIO.json has the log's length and digest at each hour, and at the end
every hull's place, state and own log's digest, her anchorings and groundings; OUTDIR/SCENARIO.log.gz the player's log."""
import gzip, hashlib, json, os, sys, time
sys.path.insert(0, os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
out, scen, hours = sys.argv[1], sys.argv[2], int(sys.argv[3]); t0 = time.time()
sf = load_scenario(f"data/scenarios/{scen}.yaml"); w = make_scenario_world(sf); begin(w, sf)
H, AG, AN, SEEN = [], {}, {}, {}
def lines():
    for hid, h in list(w.hulls.items()):
        log = getattr(h, "log", None)
        if log is None: continue
        ev = list(log); i = SEEN.get(hid, 0)
        for e in ev[i:]:
            if e.kind == "ship.aground": AG.setdefault(str(hid), []).append(e.tick)
            if e.kind == "ship.anchored": AN.setdefault(str(hid), []).append(e.tick)
        SEEN[hid] = len(ev)
for m in range(hours * 6):
    w.run(600); lines()
    if (m + 1) % 6 == 0:
        st = {str(k): [round(h.position.lat_deg, 6), round(h.position.lon_deg, 6)] for k, h in w.hulls.items() if getattr(h, "position", None) is not None}
        H.append([len(w.log), w.log.digest()[:16], hashlib.sha256(json.dumps(st, sort_keys=True).encode()).hexdigest()[:16], len(st)])
end = {}
for k, h in w.hulls.items():
    p = getattr(h, "position", None); c = getattr(h, "captain", None); log = getattr(h, "log", None)
    end[str(k)] = {"name": str(getattr(getattr(h, "ship", None), "name", None) or k), "place": p and [round(p.lat_deg, 6), round(p.lon_deg, 6)],
                   "state": str(getattr(c, "state", None)), "detail": str(getattr(h, "detail", None)), "own": log.digest()[:16] if log is not None else None}
json.dump({"scenario": scen, "hours": hours, "by_hour": H, "aground": AG, "anchored": AN, "end": end, "wall": round(time.time() - t0)}, open(f"{out}/{scen}.json.tmp", "w"))
with gzip.open(f"{out}/{scen}.log.gz", "wt") as f:
    for e in w.log: print(e.tick, e.severity, e.kind, e.text.replace("\n", " "), file=f)
os.rename(f"{out}/{scen}.json.tmp", f"{out}/{scen}.json")
print(scen, len(w.log), w.log.digest()[:16], "aground", sum(map(len, AG.values())), "anchored", sum(map(len, AN.values())), round(time.time() - t0), "s")
