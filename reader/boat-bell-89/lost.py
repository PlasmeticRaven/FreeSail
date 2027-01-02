# ruff: noqa
"""216 by orders alone: another ship, models at her captain's and officer's stations, (ashore) run on to the Manacles by her captain's
orders till she bilges, (deep) sunk in open water. Saves by every road, before and after. argv: ashore|deep"""
import json, os, sys, tempfile
from datetime import datetime
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents.agent import captain, officer
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.geo import Position
from tests.test_boat_command import Bid
from tests.test_ground import FRIGATE, thick_world
import tests.test_boat_command as TB
D = Path(tempfile.mkdtemp())
def L(v): return json.loads(json.dumps({k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in v.hulls.items()}))
def gone(v): return [(x.get("station"), x.get("identity") or x.get("model"), str(x)[:160]) for x in (v.save().get("left_out") or v.save().get("leavings") or [])] if isinstance(v.save().get("left_out") or [], list) else str(v.save().get("left_out"))[:300]
def roads(w, what):
    p = D / "g.json"; replay.save_to_file(w, p); print("      in the save, stations gone:", [k for k in json.loads(p.read_text()) if "left" in k or "leav" in k or "gone" in k])
    for r in ("checkpoint", "another build's", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        try:
            if r == "checkpoint": v = replay.load_report(p, ship_factory)[0]
            elif r.startswith("an"): x = json.loads(p.read_text()); o = {"name": "m8a", "rules": "0" * 16}; x["build"], x["builds"] = o, [o]; (D / "o.json").write_text(json.dumps(x)); v = replay.load_report(D / "o.json", ship_factory)[0]
            else: v = replay.replay(replay.load_file(p), ship_factory, road=r)
        except Exception as e: print("     ", what, r, "RAISED", type(e).__name__, str(e)[:300]); continue
        a, b = L(v), L(w); print("     ", what, r, "logs", a == b, "" if a == b else {k: next(((x, y) for x, y in zip(a.get(k, []), b[k]) if x != y), (len(a.get(k, [])), len(b[k]))) for k in b if a.get(k) != b[k]}, flush=True)
for a in sys.argv[1:]:
    print("#####", a); ash = a == "ashore"
    w = thick_world(FRIGATE, Position(50.01, -4.99), 315.0, datetime(1805, 6, 12, 12, 0), from_deg=180.0, knots=22.0); w.submit("heave to")
    for x in ('ship: a merchant brig "Nancy" of Britain at 50 1.5 N 5 0.9 W, bound for Falmouth', 'ship "Nancy": intent bound for Falmouth'): e = w.world_order(x, "t"); print("   ", e.data.get("result"), e.text[:140])
    w.run(61); v = w.vessels.find("Nancy"); hull = v.crew; TB.EVERY = 60
    s = [Bid(w, hull, captain), Bid(w, hull, officer)]
    for x in (("set plain sail", "steer NW") if ash else ("heave to",)): print("    captain:", x, "->", s[0].order(x)[:160])
    if not ash:
        # her end by the game's own keeper of the water, at a tick, in the play and in each replay alike
        from freesail.core.world import World
        from freesail.world.water import WaterState
        if not hasattr(World, "_was"): World._was = World._second
        def second(self, at=w.clock.tick + 300):
            World._was(self); x = self.vessels.find("Nancy") if self.clock.tick == at and getattr(self, "vessels", None) else None
            if x is not None and x.crew is not None and not x.crew.ship.extra.get("foundered"):
                with self.as_hull(x.crew): x.crew.water._founder(WaterState(), at)
        World._second = second
    roads(w, "before"); n = 0
    while v.crew is not None and n < 1200: w.run(60); n += 1
    print("   she is gone at", w.clock.tick, "| her end:", [(e.tick, e.kind, e.text[:200]) for e in hull.log if e.kind in ("ship.aground", "ship.foundered", "agent.stopped")])
    print("   told:", [(x.h.station.name, x.h.agent.released, x.h.agent.released_reason) for x in s]); print("   ours:", [(e.tick, e.text[:140]) for e in w.log if "gone down" in e.text or "aground" in e.text or "bilged" in e.text][-3:])
    w.run(120); roads(w, "after")
