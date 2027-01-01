# ruff: noqa
"""save.py's saves opened by each road, and the next save of each, opened again: is anyone another
person, is the log the play's, what does the loader say, what is the mark. argv: dir [parts]"""
import json, os, sys, traceback
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.api.session import ship_factory
from freesail.core import replay
d = Path(sys.argv[1]); facts = json.loads((d / "facts.json").read_text())
def who(v): return sorted((p.id, p.name, str(p.role), str(p.home), str(p.hull)) for p in v.registry.persons())
def crews(v): return {k: [s.name for s in h.ship.extra["crew"].sailors] for k, h in v.hulls.items() if h.ship.extra.get("crew")}
def j(x): return json.loads(json.dumps(x, default=str))
def see(v, f):
    log = j([(e.tick, e.kind, e.text) for e in v.log]); a, b = j(who(v)), f["who"]; bad = []
    if a != b: bad.append(("PEOPLE", [x for x in b if x not in a][:3], [x for x in a if x not in b][:3]))
    if j(crews(v)) != f["crews"]: bad.append(("CREWS", [k for k in f["crews"] if j(crews(v)).get(k) != f["crews"][k]]))
    if log != f["log"]: k = next((i for i, (x, y) in enumerate(zip(log, f["log"])) if x != y), min(len(log), len(f["log"]))); bad.append(("LOG parts", f["log"][k:k + 1], log[k:k + 1]))
    for h in f["hers"]:
        l = j([(e.tick, e.kind, e.text) for e in v.hulls[h].log]) if h in v.hulls else None
        if l != f["hers"][h]: bad.append(("HER LOG", h))
    return bad or "AS PLAYED"
def another(p):
    x = json.loads(p.read_text()); o = {"name": "m8a", "rules": "0000000000000000"}; x["build"], x["builds"] = o, [o]; q = p.with_name(p.stem + "-other.json"); q.write_text(json.dumps(x)); return q
for name, f in facts.items():
    p = d / f"{name}.json"
    for road in ("checkpoint", "as the loader opens it", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        try:
            said = ""
            if road == "checkpoint": v, r = replay.load_report(p, ship_factory); said = (r.how, r.words)
            elif road.startswith("as the"): v, r = replay.load_report(another(p), ship_factory); said = (r.road, r.words)
            else: v = replay.replay(json.loads(p.read_text()), ship_factory, road=road)
        except Exception as e: print("##", name, road, "RAISED", type(e).__name__, str(e)[:300]); continue
        print("##", name, "|", road, "|", str(said)[:520], "| mark", getattr(v, "nations_names_from", None), v.clock.tick, "|", str(see(v, f))[:700], flush=True)
        # gone on with: a ship met now, and its own save by each road
        if name == "half an hour":
            from freesail.world.geo import destination
            q = destination(v.position, 20.0, 900.0); la, lo = q.lat_deg, -q.lon_deg
            v.world_order(f'ship: a corvette "Zed" of Britain at {int(la)} {(la % 1) * 60:.2f} N {int(lo)} {(lo % 1) * 60:.2f} W, bound for Falmouth', "t"); v.world_order('ship "Zed": intent bound for Falmouth', "t"); v.run(120)
            z = v.vessels.find("Zed"); g = dict(who=j(who(v)), crews=j(crews(v)), log=j([(e.tick, e.kind, e.text) for e in v.log]), hers={k: j([(e.tick, e.kind, e.text) for e in h.log]) for k, h in v.hulls.items()})
            s = j(v.save()); print("      gone on: Zed is", z.crew.people.captain.name, "| mark in its save", s.get("nations_names_from"))
            for r2 in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
                u = replay.replay(j(s), ship_factory, road=r2); print("      its save by", r2, str(see(u, g))[:400], flush=True)
