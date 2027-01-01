# ruff: noqa
"""One game of shores.py followed: her log's warnings and her depth every five minutes. argv: seed g"""
import json, math, random, sys
from play import events
from freesail.world.geo import Position, destination
from tests.test_ports import world_at
src = open(__file__.replace("follow.py", "shores.py")).read()
exec(src[src.index("NEAR ="):src.index("got, tried")])
seed, g = int(sys.argv[1]), int(sys.argv[2])
r = random.Random(seed * 100000 + g - 1)
lat, lon = r.choice(NEAR)
pos = destination(Position(lat, lon), r.random() * 360, r.random() * 2500)
wind, kn = 22.5 * r.randrange(16), r.choice([10.0, 15.0, 22.0, 30.0])
ship = r.choice(["frigate-36", "frigate-36", "brig", "merchant-brig"]); side = r.choice([-1, 1])
dest = r.choice(["Ushant", "Plymouth", "Falmouth"])
w = world_at({"lat_deg": pos.lat_deg, "lon_deg": pos.lon_deg}, wind=wind, wind_kn=kn, speed=4.0,
             ship=f"data/ships/{ship}.yaml", heading=(wind + side * 68) % 360)
w.submit("set plain sail" if kn < 20 else "set the topsails"); w.run(r.choice([240, 480]))
t0 = w.clock.tick
print(w.submit(f"shape a course for {dest}").text)
for m in range(60):
    w.run(60)
    if m % 5 == 4:
        print("  ", m + 1, "min head", round(math.degrees(w.ship.dyn.heading)), "depth", round(float(w.chart.depth_at(w.position) or -1), 1), w.position)
    if events(w, "ship.aground"): break
for e in w.log:
    if e.tick >= t0 and e.kind.startswith(("lookout.", "ship.ag", "helm.", "navigation", "pilot", "ship.w", "evolution.f")):
        print("   ", e.tick - t0, e.kind, e.text[:230])
