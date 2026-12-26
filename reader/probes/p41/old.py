"""V40: an older save opened as a player opens it, in the harbour: her lookout's height, what is said, an hour on; with its checkpoint, and by a replay."""
import sys, shutil, tempfile; sys.path[:0] = ["tests", "."]
from pathlib import Path
import test_harbour as T
from own_page import PageClient
from freesail.world import lookout as L
src = Path("tests/fixtures/saves") / sys.argv[1]
for ck in (True, False):
    tmp = Path(tempfile.mkdtemp()); port = T.Port(tmp); (tmp / "saves").mkdir(exist_ok=True); shutil.copy(str(src) + ".json", tmp / "saves/old.json")
    if ck: shutil.copy(str(src) + ".checkpoint", tmp / "saves/old.checkpoint")
    with PageClient(port.app) as c:
        r = c.post("/api/harbour/start", json={"load": "old.json", "lose_unsaved": True}); print("checkpoint" if ck else "no checkpoint", r.status_code)
        if r.status_code != 200: print("   ", r.json()["detail"][:500]); continue
        for l in r.json()["lines"][1:]: print("   |", l[:260])
        w = port.driver.world; print("   ship", w.ship.name, w.ship.spec.source, "tick", w.clock.tick, "masthead now", L.masthead(w.ship), "of her file", __import__("freesail.world.ships", fromlist=["x"]).rig_height_m(w.ship.spec.source))
        for q in ("the lookout", "what is in sight", "the land", "the strangers"): print("   >", q, "|", w.submit(q).text[:260])
        n = len(w.log); port.driver.tick(int(sys.argv[2]))
        for e in list(w.log)[n:]:
            if "height_of_eye_m" in (e.data or {}): print("    ", e.tick, e.data["height_of_eye_m"], e.text[:140])
        print("   fault", w.fault, "eye", w.lookout.height_of_eye_m, "stand", __import__("freesail.world.stands", fromlist=["x"]).served(w, __import__("freesail.world.stands", fromlist=["x"]).where(w, None, "lookout")))
