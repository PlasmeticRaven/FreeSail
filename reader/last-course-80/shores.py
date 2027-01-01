# ruff: noqa
"""shores.py SEED N OUT: a ship by the wind near a shore under her lee, places, winds, weights of wind
and ships by lot; one course shaped; kept if the answer says there is no room to wear (or what is
given instead). Where is she an hour on? The same seed draws the same games on every tree."""
import json
import math
import random
import sys

from play import events

from freesail.world.geo import Position, destination
from tests.test_ports import world_at

seed, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
NEAR = [(50.135, -5.03), (50.10, -5.06), (50.02, -5.08), (49.97, -5.19), (50.32, -4.14),
        (50.33, -4.20), (50.20, -4.90), (50.30, -4.75), (50.21, -3.80), (50.17, -5.04)]
got, tried = [], 0
g = 0
while len(got) < n and g < 40 * n:
    r = random.Random(seed * 100000 + g)
    g += 1
    lat, lon = r.choice(NEAR)
    pos = destination(Position(lat, lon),
                      r.random() * 360, r.random() * 2500)
    wind, kn = 22.5 * r.randrange(16), r.choice([10.0, 15.0, 22.0, 30.0])
    ship = r.choice(["frigate-36", "frigate-36", "brig", "merchant-brig"])
    side = r.choice([-1, 1])
    dest = r.choice(["Ushant", "Plymouth", "Falmouth"])
    try:
        w = world_at({"lat_deg": pos.lat_deg, "lon_deg": pos.lon_deg}, wind=wind, wind_kn=kn, speed=4.0,
                     ship=f"data/ships/{ship}.yaml", heading=(wind + side * 68) % 360)
        depth = w.chart.depth_at(w.position)
        if depth is None or float(depth) < 7.5:
            continue
        w.submit("set plain sail" if kn < 20 else "set the topsails")
        w.run(r.choice([240, 480]))
        if events(w, "ship.aground"):
            continue
        t0 = w.clock.tick
        u = w.ship.dyn.u * 1.944
        e = w.submit(f"shape a course for {dest}")
    except Exception as x:
        print(g, type(x).__name__, str(x)[:150], file=sys.stderr)
        continue
    tried += 1
    if "no room to wear" not in e.text and "by the chart" not in e.text:
        continue
    if "room to wear" not in e.text and "she is given" not in e.text:
        continue
    for _ in range(60):
        w.run(60)
        if events(w, "ship.aground"):
            break
    d = w.ship.dyn
    got.append(dict(g=g, ship=ship, lat=round(pos.lat_deg, 4), lon=round(pos.lon_deg, 4), wind=wind, kn=kn,
                    side="larboard" if side > 0 else "starboard", dest=dest, u=round(u, 1), said=e.text[-430:],
                    ground=next((x.tick - t0 for x in events(w, "ship.aground")), None),
                    head=round(math.degrees(d.heading) % 360), end_kn=round(d.u * 1.944, 1)))
    json.dump(got, open(out, "w"))
print(seed, "looked at", g, "shaped", tried, "kept", len(got), "ashore", sum(x["ground"] is not None for x in got))
