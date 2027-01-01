# ruff: noqa
"""argv: save IN OUTDIR: an older copy opens this build's save, goes on ten minutes, meets a ship, and saves;
or facts: written for opened.py to read."""
import json, os, sys
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.api.session import ship_factory
from freesail.core import replay
w, r = replay.load_report(sys.argv[1], ship_factory); print("opened by", r.how, str(r.words)[:200], "mark", getattr(w, "nations_names_from", None))
from freesail.world.geo import destination
q = destination(w.position, 20.0, 900.0); la, lo = q.lat_deg, -q.lon_deg
w.world_order(f'ship: a corvette "Zed" of Britain at {int(la)} {(la % 1) * 60:.2f} N {int(lo)} {(lo % 1) * 60:.2f} W, bound for Falmouth', "t"); w.world_order('ship "Zed": intent bound for Falmouth', "t"); w.run(120)
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); replay.save_to_file(w, out / "copy.json", checkpoint=True)
print({k: h.people.captain.name for k, h in w.hulls.items()}, "mark in the save:", json.loads((out / "copy.json").read_text()).get("nations_names_from"))
facts = {"copy": dict(who=sorted((p.id, p.name, str(p.role), str(p.home), str(p.hull)) for p in w.registry.persons()), crews={k: [s.name for s in h.ship.extra["crew"].sailors] for k, h in w.hulls.items() if h.ship.extra.get("crew")}, log=[(e.tick, e.kind, e.text) for e in w.log], hers={k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in w.hulls.items()})}
(out / "facts.json").write_text(json.dumps(facts, default=str))
