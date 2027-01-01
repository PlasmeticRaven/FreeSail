# ruff: noqa
"""leaves_after.py's save as the next build meets it: no checkpoint of its own build. Which road does
the loader take of itself, what does it say, and who sails the prize? argv: out dir."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402

p = Path(sys.argv[1]) / "left.json"
d = json.loads(p.read_text())
print("the save's build:", {k: str(v)[:80] for k, v in d.items() if "build" in k or "code" in k or "version" in k})
q = Path(sys.argv[1]) / "next_build.json"
old = {"name": "m8a", "rules": "0000000000000000"}
d["build"], d["builds"] = old, [old]
q.write_text(json.dumps(d))
for name, f in (("as played", p), ("as another build's", q)):
    w, rep = replay.load_report(f, ship_factory)
    r = next(h for h in w.hulls.values() if getattr(h.ship, "name", "") == "Renard")
    print("##", name, "|", rep.how, rep.road, "|", str(rep.words)[:600])
    print("   her rules' captain thinks a model has her:", r.captain.seated, r.captain.stand_in)
    w.run(1800)
    print("   30 min on:", [(e.tick, e.kind, e.actor, e.text[:110]) for e in r.log if e.tick > 1955][:9],
          r.position)
