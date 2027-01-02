# ruff: noqa
"""A course given as she fills, under canvas and at her sweeps in a calm: the answer, and what she then does. And an older game (argv[1]
save OUT | open IN): orders refused while she filled, saved by the trunk, opened here by each road."""
import json, math, os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_ports import world_at
A = sys.argv[1:]
def hd(w): return round(math.degrees(w.ship.dyn.heading)) % 360
def L(w): return [(e.tick, e.kind, e.text) for e in w.log]
def scene(ship, kn, sweeps, orders, gap=10):
    w = world_at({"lat_deg": 49.3, "lon_deg": -5.5}, wind=0.0, wind_kn=kn, speed=1.0, ship=f"data/ships/{ship}.yaml", heading=70.0); w.submit("set plain sail"); w.run(300); w.submit("heave to"); w.run(400)
    if sweeps: print("   sweeps:", w.submit("sweep her").text[:140]); w.run(sweeps)
    said = [("fill away", w.submit("fill away").text[:160])]
    for o in orders: w.run(gap); said.append((o, w.submit(o).text[:230]))
    return w, said
if A and A[0] == "save":
    w, said = scene("frigate-36", 12.0, 0, ["steer SE", "full and by", "steer W", "steer E"]); w.run(900); w.submit("heave to"); w.run(300); w.submit("fill away"); w.run(20); said.append(("steer SE", w.submit("steer SE").text[:200])); w.run(600); [print("  ", s) for s in said]; print("heads", hd(w), "at", w.clock.tick); replay.save_to_file(w, A[1]); json.dump(dict(log=L(w), pos=[w.position.lat_deg, w.position.lon_deg, w.ship.dyn.heading]), open(A[1] + ".log", "w"))
elif A and A[0] == "open":
    was = json.load(open(A[1] + ".log"))
    for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        v = replay.load_report(A[1], ship_factory)[0] if r == "checkpoint" else replay.replay(replay.load_file(A[1]), ship_factory, road=r)
        now = [list(x) for x in L(v)]; d = [(a, b) for a, b in zip(was["log"], now) if a != b]
        print("##", r, "log same", now == was["log"], len(now), len(was["log"]), "place", [v.position.lat_deg, v.position.lon_deg, v.ship.dyn.heading] == was["pos"], [str(x)[:500] for x in d[:2]], "mark", getattr(v, "nations_names_from", None), "tick", v.clock.tick)
        v.submit("heave to"); v.run(400); v.submit("fill away"); v.run(10); print("   and played on: steer SE ->", v.submit("steer SE").text[:160]); v.run(500); print("   heads", hd(v))
else:
    for ship, kn, sw in (("frigate-36", 12.0, 0), ("topsail-schooner", 12.0, 0), ("xebec", 8.0, 0), ("xebec", 1.0, 600), ("xebec", 1.0, 5), ("xebec", 0.0, 600)):
        for o in ("steer SE", "steer W", "steer N", "steer NE by E", "full and by"):
            try: w, said = scene(ship, kn, sw, [o])
            except Exception as x: print(ship, kn, sw, o, "RAISED", type(x).__name__, str(x)[:150]); continue
            t = w.clock.tick; w.run(600); print("##", ship, kn, "sweeps", sw, said[-1], "-> heads", hd(w), [(e.tick - t, e.text[:170]) for e in w.log if e.tick > t and ("full" in e.text or "other tack" in e.text or "near the wind" in e.text)][:2], flush=True)
