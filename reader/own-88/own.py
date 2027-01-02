# ruff: noqa
"""The player's own ship under another flag than her file's (or the same), with strangers put on the sea: saved by one tree, opened by
another by each road, played on with a ship newly met, saved and opened again. Everybody's name and skill, and every log, compared.
argv: save|open DIR scenario.."""
import json, os, sys
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
EXTRA = int(os.environ.get("EXTRA", "1500"))
J = lambda x: json.loads(json.dumps(x, default=str))
def facts(w):
    return J(dict(people=sorted((p.id, p.name, str(p.role), str(p.home), str(p.hull)) for p in w.registry.persons()),
        crews={k: [(s.id, s.name, str(s.rating), s.skill_deck, s.skill_aloft, str(s.hurt)) for s in h.ship.extra["crew"].sailors] for k, h in w.hulls.items() if h.ship.extra.get("crew")},
        logs={k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in w.hulls.items()}, state=w.state()))
def see(w, f):
    g = facts(w); out = []
    for k in f:
        if g[k] != f[k]:
            d = ""
            if k == "logs":
                for h in f[k]:
                    a, b = f[k][h], g[k].get(h, [])
                    if a != b: i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b))); d += f" {h}@{i}: {a[i:i+1]} / {b[i:i+1]}"
            elif k == "crews": d = {h: [(x, y) for x, y in zip(f[k][h], g[k].get(h, [])) if x != y][:1] for h in f[k] if f[k][h] != g[k].get(h)}
            elif k == "people": d = [x for x in f[k] if x not in g[k]][:2], [x for x in g[k] if x not in f[k]][:2]
            out.append(f"{k} {str(d)[:420]}")
    return out or "AS PLAYED"
def near(w, name, nation, what="corvette"):
    from freesail.world.geo import destination
    q = destination(w.own.position if hasattr(w.own, "position") else w.position, 20.0, 1500.0); la, lo = q.lat_deg, -q.lon_deg
    e = w.world_order(f'ship: a {what} "{name}" of {nation} at {int(la)} {(la % 1) * 60:.2f} N {int(abs(lo))} {(abs(lo) % 1) * 60:.2f} {"W" if lo > 0 else "E"}, bound for Falmouth', "t"); f = w.world_order(f'ship "{name}": intent bound for Falmouth', "t"); print("    ", e.text[:110], "|", f.data.get("result"))
def caps(w): return {h.ship.name: (h.people.captain.name if h.people and h.people.captain else None) for h in w.hulls.values()}
def another(p):
    x = json.loads(p.read_text()); o = {"name": "m8a", "rules": "0" * 16}; x["build"], x["builds"] = o, [o]; q = p.with_name("another.json"); q.write_text(json.dumps(x)); return q
ROADS = ("checkpoint", "another build's", replay.BY_TRANSCRIPT, replay.BY_ACTS)
def opened(p, road):
    if road == "checkpoint": v, r = replay.load_report(p, ship_factory); return v, r.how
    if road.startswith("another"): v, r = replay.load_report(another(p), ship_factory); return v, f"{r.how} {r.road} {[x[:200] for x in ([r.words] if isinstance(r.words, str) else r.words)]}"
    return replay.replay(replay.load_file(p), ship_factory, road=road), ""
def play(w, name):
    me = w.people.captain.name; w.run(60)
    near(w, "X", "France"); near(w, "Nancy", "Britain", "merchant brig"); w.run(120)
    for t in (*(() if os.environ.get("NOHAIL") else ("hail her: what ship is that?",)), f"say to {w.people.people[1].name}: how does she go?", "heave to"): e = w.submit(t); print("    ", t, "->", e.kind, e.text[:120])
    w.run(1200)
    for t in ("fill away", "steer SE", "where is " + w.people.people[1].name): e = w.submit(t); print("    ", t, "->", e.kind, e.text[:160])
    w.run(EXTRA)
if __name__ == "__main__":
    mode, D = sys.argv[1], Path(sys.argv[2]); D.mkdir(parents=True, exist_ok=True)
    for f in sys.argv[3:]:
        n = Path(f).stem; d = D / n; d.mkdir(exist_ok=True)
        if mode == "save":
            w = make_scenario_world(sf := load_scenario(f)); begin(w, sf); print("#####", n, w.ship.name, w.vessel.nation, "file", w.ship.spec.crew.names); play(w, n)
            replay.save_to_file(w, d / "g.json"); (d / "f.json").write_text(json.dumps(facts(w))); print("   saved", w.clock.tick, caps(w), flush=True); continue
        F = json.loads((d / "f.json").read_text()); print("#####", n, "opened")
        for road in ROADS:
            v, how = opened(d / "g.json", road); print("  ", road, how, "| mark", getattr(v, "nations_names_from", None), caps(v), "|", see(v, F), flush=True)
            if os.environ.get("FIRST"): continue
            v.run(60); near(v, "Zed", "France"); v.run(900); k = facts(v); p = d / "second.json"; replay.save_to_file(v, p); print("      played on:", caps(v), "first forty of ours:", v.ship.extra["crew"].sailors[0].name)
            for r2 in ROADS: u, how = opened(p, r2); print("      second save by", r2, how, "|", see(u, k), flush=True)
