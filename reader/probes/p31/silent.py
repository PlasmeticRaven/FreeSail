"""V33 (e): a save begun with nothing said, opened under other settings, played on, its checkpoint gone:
what the loader says and where the ships are. `python silent.py scenario cap range ticks`"""
import sys, tempfile
from pathlib import Path
sys.path[:0] = ["tests", "."]
import test_harbour as T
from own_page import PageClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews as K
name, cap, rng, N = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
port = T.Port(Path(tempfile.mkdtemp(prefix="v33e-")))
def ships(w): return {str(v.id): (v.name, tuple(round(x, 5) for x in (v.position.lat, v.position.lon)) if hasattr(v.position, "lat") else repr((round(float(getattr(v.position,"lat_deg",getattr(v.position,"latitude",0))),5), round(float(getattr(v.position,"lon_deg",getattr(v.position,"longitude",0))),5), str(v.position))), v in K.crewed(w)) for v in w.vessels.vessels if v.position is not None}
with PageClient(port.app) as c:
    def begin(**s):
        r = c.post("/api/harbour/start", json={**s, "lose_unsaved": True}); assert r.status_code == 200, r.text
        return r.json()["lines"]
    begin(scenario=f"data/scenarios/{name}.yaml", seed=7); port.driver.tick(N); print("begun: awake", len(K.crewed(port.driver.world)), "ships", len(port.driver.world.vessels.vessels), flush=True)
    p = Path(port.driver.save("a").data["path"])
    begin(load=p.name, crewed_cap=cap, crewed_range=rng); port.driver.tick(N); q = Path(port.driver.save("b").data["path"])
    a = ships(port.driver.world); print("played on under", cap, rng, "awake", len(K.crewed(port.driver.world)))
    (q.parent / "b.checkpoint").unlink()
    lines = begin(load=q.name)[1:]; b = ships(port.driver.world); print("replayed: awake", len(K.crewed(port.driver.world)))
    for i in sorted(set(a) | set(b)):
        if a.get(i) != b.get(i): print("   differs", i, a.get(i), b.get(i))
    for l in lines: print("   |", l)
