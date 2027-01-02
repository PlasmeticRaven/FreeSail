# ruff: noqa
"""Games of shores.py followed: what she was told, what came after, where and why ashore. argv: seed g.."""
import json, math, random, sys
sys.path[:0] = [__file__.rsplit("/", 2)[0] + "/last-course-80"]
from play import events
from freesail.world.geo import Position, destination
from tests.test_ports import world_at
src = open(__file__.rsplit("/", 2)[0] + "/last-course-80/shores.py").read(); exec(src[src.index("NEAR ="):src.index("got, tried")])
for g in map(int, sys.argv[2:]):
    r = random.Random(int(sys.argv[1]) * 100000 + g - 1); lat, lon = r.choice(NEAR); pos = destination(Position(lat, lon), r.random() * 360, r.random() * 2500); wind, kn = 22.5 * r.randrange(16), r.choice([10.0, 15.0, 22.0, 30.0]); ship = r.choice(["frigate-36", "frigate-36", "brig", "merchant-brig"]); side = r.choice([-1, 1]); dest = r.choice(["Ushant", "Plymouth", "Falmouth"])
    w = world_at({"lat_deg": pos.lat_deg, "lon_deg": pos.lon_deg}, wind=wind, wind_kn=kn, speed=4.0, ship=f"data/ships/{ship}.yaml", heading=(wind + side * 68) % 360); w.submit("set plain sail" if kn < 20 else "set the topsails"); w.run(r.choice([240, 480])); t0 = w.clock.tick
    print(f"##### {g} {ship} wind {wind} {kn} side {side} for {dest}"); print("   TOLD", w.submit(f"shape a course for {dest}").text[:900])
    for m in range(60):
        w.run(60)
        if m % 6 == 5 or events(w, "ship.aground"): print("   ", m + 1, "min heads", round(math.degrees(w.ship.dyn.heading)) % 360, f"{w.ship.dyn.u * 1.944:.1f} kn", "depth", round(float(w.chart.depth_at(w.position) or -1), 1))
        if events(w, "ship.aground"): break
    for e in w.log:
        if e.tick > t0 and (e.kind in ("helm.course_given", "helm.course_held", "ship.tacked", "ship.wore", "ship.missed_stays", "ship.aground", "evolution.failed", "helm.set") or e.kind.startswith("lookout.") and e.severity.value != "routine"): print("      ", e.tick - t0, e.kind, e.text[:420])
