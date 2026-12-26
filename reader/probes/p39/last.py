"""V38: where each ship of a set was last seen before she left the sea. `last.py SAVE HOURS`"""
import sys; sys.path.insert(0, ".")
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.geo import bearing_and_distance
w, rep = replay.load_report(Path(sys.argv[1]), ship_factory, replay_anyway=True); q = next(s for s in w.squadrons.sets if "Plymouth" in s.name); ids = list(q.members); f = w.ports.ports["falmouth"]; last = {}
for _ in range(int(float(sys.argv[2]) * 60)):
    for m in ids:
        v = w.vessels.get(m)
        if v is not None: last[m] = (w.clock.tick, v.name, str(v.position), round(f.nearest_spot(v.position)[1], 2), v.state, v.done)
    w.run(60)
for m in ids: print(m, last[m], "now", "off the sea" if w.vessels.get(m) is None else "at sea")
for e in list(getattr(w.log, "entries", w.log)):
    if e.tick > 88000 and ("sail" in e.text.lower() or "convoy" in e.text): print("  LOG", e.tick, e.text[:140])
