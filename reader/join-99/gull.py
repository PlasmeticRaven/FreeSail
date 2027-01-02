# ruff: noqa
"""Seed 31's game 147 (a merchant brig off the Gull rock, NW 30 knots) for other ships, sails and times: what she is given, and where that takes her."""
import math, random, sys
sys.path[:0] = [__file__.rsplit("/", 2)[0] + "/last-course-80"]
from play import events
from freesail.world.geo import Position, destination
from tests.test_ports import world_at
src = open(__file__.rsplit("/", 2)[0] + "/last-course-80/shores.py").read(); exec(src[src.index("NEAR ="):src.index("got, tried")])
r = random.Random(31 * 100000 + 146); lat, lon = r.choice(NEAR); pos = destination(Position(lat, lon), r.random() * 360, r.random() * 2500); wind, kn = 22.5 * r.randrange(16), r.choice([10.0, 15.0, 22.0, 30.0]); r.choice(["frigate-36", "frigate-36", "brig", "merchant-brig"]); side = r.choice([-1, 1]); dest = r.choice(["Ushant", "Plymouth", "Falmouth"]); wait0 = r.choice([240, 480])
print("place", round(pos.lat_deg, 4), round(pos.lon_deg, 4), "wind", wind, kn, "side", side, dest, wait0)
for ship, sail, k in (("merchant-brig", "set the topsails", 30.0), ("merchant-brig", "set plain sail", 15.0), ("merchant-brig", "set the jib", 22.0), ("cutter", "set plain sail", 22.0), ("lugger", "set plain sail", 22.0), ("tartane", "set plain sail", 22.0), ("smack", "set plain sail", 22.0), ("xebec", "set plain sail", 22.0), ("privateer-schooner", "set plain sail", 22.0)):
    for wait in (120, 240, 480):
        w = world_at({"lat_deg": pos.lat_deg, "lon_deg": pos.lon_deg}, wind=wind, wind_kn=k, speed=4.0, ship=f"data/ships/{ship}.yaml", heading=(wind + side * 68) % 360); w.submit(sail); w.run(wait)
        if events(w, "ship.aground"): print(ship, wait, "ashore before"); continue
        t0 = w.clock.tick; sq = [s.id if hasattr(s, "id") else n for n, s in w.ship.sails.items() if s.is_set]; x = w.submit(f"shape a course for {dest}").text
        for _ in range(60):
            w.run(60)
            if events(w, "ship.aground"): break
        print("##", ship, sail, k, wait, "set", sq[:5], "|", x[-330:], "| ashore", next((e.tick - t0 for e in events(w, "ship.aground")), None), flush=True)
