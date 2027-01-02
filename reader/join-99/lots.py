# ruff: noqa
"""The join of the three captains' lines: games by lot near a shore, the same on every tree for one seed. lots.py MODE SEED N OUT
tide: by the wind near a lee shore, one course shaped, at any hour of a day and a half; stays: the course given 5 to 100 s after `tack ship`; sweeps: a xebec or
a polacre at her sweeps in light airs, a course shaped; rules: a rules' captain given the intent there, and left to it (three hours); fore: as tide, a fore-and-after."""
import json, math, random, sys
from datetime import datetime, timedelta
sys.path[:0] = [__file__.rsplit("/", 2)[0] + "/last-course-80"]
from play import events
from freesail.world.geo import Position, destination
from tests.test_ports import world_at
import inspect
mode, seed, n, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
NEAR = [(50.135, -5.03), (50.10, -5.06), (50.02, -5.08), (49.97, -5.19), (50.32, -4.14), (50.33, -4.20), (50.20, -4.90), (50.30, -4.75), (50.21, -3.80), (50.17, -5.04)]
got = []
for g in range(n):
    r = random.Random(f"{mode} {seed} {g}"); lat, lon = r.choice(NEAR); pos = destination(Position(lat, lon), r.random() * 360, r.random() * 2500); wind = 22.5 * r.randrange(16)
    kn = r.choice([1.0, 2.0, 4.0]) if mode == "sweeps" else r.choice([10.0, 15.0, 22.0, 30.0]); ship = "xebec" if mode == "sweeps" else r.choice(["cutter", "lugger", "tartane", "smack", "privateer-schooner", "xebec"]) if mode == "fore" else r.choice(["frigate-36", "brig", "merchant-brig", "topsail-schooner"]); side = r.choice([-1, 1]); dest = r.choice(["Ushant", "Plymouth", "Falmouth"]); start = datetime(1805, 6, 14, 4) + timedelta(minutes=20 * r.randrange(108)); wait = r.choice([5, 20, 45, 70, 100])
    try:
        kw = dict(start=start) if "start" in inspect.signature(world_at).parameters else {}
        w = world_at({"lat_deg": pos.lat_deg, "lon_deg": pos.lon_deg}, wind=wind, wind_kn=kn, speed=1.0 if mode == "sweeps" else 4.0, ship=f"data/ships/{ship}.yaml", heading=(wind + side * 68) % 360, **kw)
        depth = w.chart.depth_at(w.position)
        if depth is None or float(depth) < 7.5: continue
        if mode == "sweeps": w.submit("set plain sail"); w.run(300); w.submit("sweep her"); w.run(r.choice([10, 120, 600]))
        elif mode == "rules": pass
        else: w.submit("set plain sail" if kn < 20 else "set the topsails"); w.run(r.choice([240, 480]))
        if mode == "stays": w.submit("tack ship"); w.run(wait)
        if events(w, "ship.aground"): continue
        t0 = w.clock.tick; u = w.ship.dyn.u * 1.944; e = w.world_order(f"captain: intent bound for {dest}", "t") if mode == "rules" else w.submit(f"shape a course for {dest}"); i0 = len(w.log)
    except Exception as x: print(g, type(x).__name__, str(x)[:200], file=sys.stderr); continue
    for _ in range(180 if mode == "rules" else 60):
        w.run(60)
        if events(w, "ship.aground"): break
    later = [(x.tick - t0, x.kind, x.text[-420:]) for x in list(w.log)[i0:] if x.kind in ("helm.course_given", "helm.course_held") or ("room to wear" in x.text or "by the chart" in x.text or "on the shoal in" in x.text)]
    got.append(dict(g=g, ship=ship, lat=round(pos.lat_deg, 4), lon=round(pos.lon_deg, 4), wind=wind, kn=kn, side=side, dest=dest, start=start.isoformat(), u=round(u, 1), kind=e.kind, said=e.text[-600:], later=later[:6], ground=next((x.tick - t0 for x in events(w, "ship.aground")), None), where=next((x.text[:140] for x in events(w, "ship.aground")), None), end=(round(w.position.lat_deg, 4), round(w.position.lon_deg, 4))))
    json.dump(got, open(out, "w"))
print(mode, seed, len(got), "ashore", sum(x["ground"] is not None for x in got))
