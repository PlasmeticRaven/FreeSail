"""Her settled speed on each heading, both tacks. argv: tree, file, wind kn."""
import math
import os
import sys

tree, path, wind_kn = sys.argv[1], sys.argv[2], float(sys.argv[3])
sys.path.insert(0, tree)
os.chdir(tree)
from freesail.api.session import make_world  # noqa: E402
from freesail.core.world import Scenario  # noqa: E402

KN = 1.9438
print(f"{path} wind N {wind_kn:.0f} kn: head | from rest: way at 1500 s after plain sail+steer+trim | lines aback/lifting")
for head in (68, 90, 135, 180, 225, 270, 292):
    sc = Scenario(wind_from_deg=0.0, wind_speed_kn=wind_kn, gustiness=0.0, variability=0.0,
                  ship_heading_deg=float(head), ship_speed_kn=0.0)
    w = make_world(7, path, sc)
    w.submit("set plain sail")
    w.run(700)
    w.submit(f"steer {head}")
    w.run(200)
    w.submit("trim sails")
    w.run(600)
    kinds = [e.kind for e in w.log.all()]
    hd = math.degrees(w.ship.heading) % 360
    print(f"  {head:3d} | head now {hd:5.1f} way {w.ship.dyn.speed * KN:5.2f} kn | aback {kinds.count('ship.aback')} lifting {kinds.count('ship.lifting')} rejected {kinds.count('order.rejected')}")
