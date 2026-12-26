"""Every ship of a shipped day, those asleep far off too, and every company let go because its leader is gone.
far404.py OUTDIR SCENARIO HOURS, from the root of the tree tried. OUTDIR/SCENARIO.json: at each hour the digest of every
ship's place; the sets at each hour; each letting go (tick, set, leader's end, members with place, goal, plan); at the end, for
each ship let go, her place, goal, plan, whether she is done and why, and the minutes she was over dry land after it, and before."""
import hashlib, json, os, sys, time
sys.path.insert(0, os.getcwd())
from freesail.world import squadrons as Q
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
out, scen, hours = sys.argv[1], sys.argv[2], int(sys.argv[3]); t0 = time.time()
sf = load_scenario(f"data/scenarios/{scen}.yaml"); w = make_scenario_world(sf); begin(w, sf)
def vs(): return list(w.vessels.vessels)
def row(v):
    p = v.position; b = v.brain
    return {"id": v.id, "name": v.name, "at": [round(p.lat_deg, 5), round(p.lon_deg, 5)], "goal": str(v.goal), "intent": str(getattr(v, "intent", ""))[:60], "plan": str(v.plan)[:160], "detail": v.detail, "state": b and str(b.state), "done": bool(v.done), "kn": round(v.speed_kn, 1)}
def dry(p):
    try: d = w.chart.depth_at(p)
    except Exception: return None
    return d is not None and d <= 0.0
LET, H, DRY, SETS, watch, LAST = [], [], {}, [], {}, {}
if hasattr(Q.Squadron, "let_all_go"):
    orig = Q.Squadron.let_all_go
    def let(self, world):
        boss = Q._body(world, self.commander)
        before = [row(Q._body(world, m)) for m in self.others() if Q._body(world, m) is not None]
        r = orig(self, world)
        after = [row(v) for v in vs() if v.id in {b["id"] for b in before}]
        LET.append({"tick": w.clock.tick, "set": self.name, "leader": boss and row(boss), "leader_last": LAST.get(str(self.commander)), "before": before, "after": after})
        for b in before: watch[b["id"]] = 0
        return r
    Q.Squadron.let_all_go = let
for m in range(hours * 60):
    w.run(60)
    for v in vs():
        LAST[str(v.id)] = row(v) if (m % 10 == 0 or str(v.id) not in LAST) else LAST[str(v.id)]
        if v.id in watch and not v.done and dry(v.position): watch[v.id] += 1
        if not v.done and m % 5 == 0 and dry(v.position): DRY[v.id] = DRY.get(v.id, 0) + 1
    if (m + 1) % 60 == 0:
        st = {v.id: [round(v.position.lat_deg, 6), round(v.position.lon_deg, 6), bool(v.done)] for v in vs()}
        H.append([len(st), hashlib.sha256(json.dumps(st, sort_keys=True).encode()).hexdigest()[:16], st])
        SETS.append([[s.name, str(s.commander), len(s.members)] for s in w.squadrons.sets])
end = [row(v) for v in vs()]
json.dump({"scenario": scen, "hours": hours, "let": LET, "sets": SETS, "by_hour": H, "end": end, "dry_after": watch, "dry": DRY, "last": {k: LAST.get(k) for k in watch}}, open(f"{out}/{scen}.json", "w"))
print(scen, "let go", [(x["tick"], x["set"], len(x["before"])) for x in LET], "sets at the start", SETS[0], "ships at the end", H[-1][0], round(time.time() - t0), "s", flush=True)
