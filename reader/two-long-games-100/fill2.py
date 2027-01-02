# ruff: noqa
"""The older game (argv[1]) opened, played on with a course given as she fills, saved again and opened by each road; and ships with sweeps filling in a calm."""
import os, sys
p = sys.argv[1]; sys.argv = ["x", "none"]; sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests", __file__.rsplit("/", 1)[0]]
src = open(__file__.rsplit("/", 1)[0] + "/fill.py").read(); exec(src[:src.index("if A and A[0]")])
v = replay.load_report(p, ship_factory)[0]; v.submit("heave to"); v.run(400); v.submit("fill away"); v.run(10); print(v.submit("steer SE").text[:120]); v.run(5); print(v.submit("steer W").text[:200]); v.run(400); q = p + ".two"; replay.save_to_file(v, q)
for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
    x = replay.load_report(q, ship_factory)[0] if r == "checkpoint" else replay.replay(replay.load_file(q), ship_factory, road=r)
    print("##", r, "log same", L(x) == L(v), len(L(v)), "place", (x.position, x.ship.dyn.heading) == (v.position, v.ship.dyn.heading), "mark", x.nations_names_from)
for ship in ("polacre", "polacre-of-war", "brig", "corvette-20"):
    for kn in (1.0, 4.0):
        for o in ("steer W", "steer NE by E", "steer SE"):
            w = world_at({"lat_deg": 49.3, "lon_deg": -5.5}, wind=0.0, wind_kn=kn, speed=1.0, ship=f"data/ships/{ship}.yaml", heading=70.0); w.submit("set plain sail"); w.run(300); h = w.submit("heave to").text[:90]; w.run(600); f = w.submit("fill away").text[:90]; w.run(2); s = w.submit("sweep her").text[:110]; w.run(60); t = w.clock.tick; a = w.submit(o).text[:260]; w.run(900)
            print("##", ship, kn, "|", h, "|", f, "|", s, "|", o, "->", a, "| heads", hd(w), [(e.tick - t, e.text[:170]) for e in w.log if e.tick > t and ("Filled" in e.text or "weeps" in e.text)][:3], flush=True)
