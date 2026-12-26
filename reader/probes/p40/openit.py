"""V39: what each save says as it is opened, what the marks are, and once more from here. `openit.py DIR`"""
import sys, tempfile; sys.path.insert(0, ".")
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
d = Path(sys.argv[1]); tmp = Path(tempfile.mkdtemp())
for p in sorted(d.glob("*.json")):
    g, r = replay.load_report(p, ship_factory); hull = lambda g: (v.crew if (v := g.vessels.find("X")) is not None else g)
    c = hull(g).captain; print(p.stem, "|", r.how, "| marks", (c.seated, c.stand_in, c.station_paused), "active", c.active); [print("     SAYS:", w) for w in r.words]
    q = tmp / p.name; replay.save_to_file(g, q); g2, r2 = replay.load_report(q, ship_factory); print("     again:", [w for w in r2.words if "captain" in w], "log same", g2.log.digest() == g.log.digest())
    g.run(300); print("     run on:", g.fault, (hull(g).captain.seated, hull(g).captain.stand_in))
