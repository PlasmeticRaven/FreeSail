# ruff: noqa
"""What differs in leaves_after.py's save opened by its acts. argv: out dir."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402

p = Path(sys.argv[1]) / "left.json"
a = replay.load(p, ship_factory)[0]
b = replay.replay(replay.load_file(p), ship_factory, road=replay.BY_ACTS)
ra, rb = (next(h for h in w.hulls.values() if getattr(h.ship, "name", "") == "Renard") for w in (a, b))
la, lb = ([(e.tick, e.kind, e.text) for e in r.log] for r in (ra, rb))
print("only in the play:", [x for x in la if x not in lb])
print("only by its acts:", [x for x in lb if x not in la])
sa, sb = ra.state(), rb.state()
print("state:", {k: (str(sa[k])[:200], str(sb.get(k))[:200]) for k in sa if sa[k] != sb.get(k)})
for n in ra.agents:
    print(n, [str(x.agent.released_reason) for x in (ra.agents[n], rb.agents[n])])
    for w, x in (("play", ra), ("acts", rb)):
        j = [(e.get("tick"), str(e.get("text") or e)[:150]) if isinstance(e, dict) else str(e)[:150]
             for e in list(getattr(x.agents[n].journal, "entries", []) or [])[-3:]]
        print("   journal", w, j)
d = json.loads(p.read_text())
print("acts of the captain's station at the end:", *[json.dumps(x)[:260] for x in d["station_acts"]
      if x.get("station", "").startswith("captain")][-9:], sep="\n   ")
