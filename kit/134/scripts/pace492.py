"""What the set's rules see and do, by the 2 minutes: pace492.py SCEN WHO HOURS (run in a tree)."""
import os, sys
sys.path.insert(0, os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world import squadrons as Q
scen, who, hours = sys.argv[1], sys.argv[2], float(sys.argv[3])
sf = load_scenario("data/scenarios/%s.yaml" % scen); w = make_scenario_world(sf); begin(w, sf); w.run(240)
sq = next(s for s in w.squadrons.sets if s.commander == who or who in s.members and s.prizes)
old_p, old_do = sq._set_perception, sq._perform
last = {}
def see(world, cap, p):
    r = old_p(world, cap, p); last.clear(); last.update({k: r.get(k) for k in ("astern", "in_station", "outsails", "keeps_up")}); last["way"] = round(float(p.speed_kn), 1); last["man"] = p.manoeuvre; last["gale"] = bool((getattr(cap, "_business", None) or {}).get("gale_met")); return r
def do(world, rule, cap, kind, percept):
    out = old_do(world, rule, cap, kind, percept); print(world.clock.tick, "RULE", rule.get("key"), rule.get("order"), "->", str(out)[:160], flush=True); return out
sq._set_perception, sq._perform = see, do
t0 = w.clock.tick
while w.clock.tick - t0 < hours * 3600:
    w.run(120)
    for e in list(w.log if w.vessels.get(who) is w.players.vessel else (w.vessels.get(who).crew.log if w.vessels.get(who).crew else []))[-60:]:
        if e.tick > w.clock.tick - 120 and ("reef" in e.text or "horten" in e.text or "plain sail" in e.text) and "crew." not in e.kind: print("   LOG", e.tick, e.kind, e.text[:170], flush=True)
    print(w.clock.tick, {k: round(v / 185.2, 1) for k, v in sq.off_station_m.items()}, last, "rule on" if "rule:pace" in sq.made else "", flush=True)
