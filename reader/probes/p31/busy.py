"""V33: a sea with ships in it (the convoy of six): what each start plays, by each road of a load, and
the loader's words where a save was opened under other settings and played on. `python busy.py ticks`"""
import hashlib, sys, tempfile
from pathlib import Path
sys.path[:0] = ["tests", "."]
import test_harbour as T
from own_page import PageClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews as K
N = int(sys.argv[1])
def dig(w):
    h = hashlib.sha256(w.log.digest().encode())
    for v in w.vessels.vessels:
        log = getattr(v.crew, "log", None)
        if log is not None: h.update(log.digest().encode())
    return f"{h.hexdigest()[:10]} awake {len(K.crewed(w))} {(*K.settings(w)[:2], K.stationed_always(w))} rec {w.scenario.to_dict().get('crewed')}"
port = T.Port(Path(tempfile.mkdtemp(prefix="v33b-")))
with PageClient(port.app) as c:
    def begin(**s):
        r = c.post("/api/harbour/start", json={**s, "lose_unsaved": True}); assert r.status_code == 200, r.text
        return r.json()["lines"]
    def save(n):
        p = Path(port.driver.save(n).data["path"]); d = replay.load_file(p)
        print("  checkpoint", dig(replay.load_report(p, ship_factory)[0]), flush=True)
        for r in (replay.BY_TRANSCRIPT, replay.BY_ACTS): print(" ", r, dig(replay.replay(d, ship_factory, road=r)), flush=True)
        return p
    SC = {"scenario": "data/scenarios/convoy-six.yaml", "seed": 7}
    for n, s in (("nothing", {}), ("six", {"crewed_cap": 6, "crewed_range": 5})):
        begin(**SC, **s); port.driver.tick(N); print(n, flush=True); p = save(n)
        if n == "nothing": plain = p
    begin(load=plain.name, crewed_cap=6, crewed_range=5, crewed_stationed="always"); port.driver.tick(N); print("opened under others"); p = save("on")
    (p.parent / "on.checkpoint").unlink()
    for l in begin(load="on.json")[1:]: print("   |", l)
