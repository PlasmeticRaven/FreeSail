# ruff: noqa
"""Off the Gull rock, the merchant brig under plain sail in 15 knots, the course given at four and at eight minutes: all that follows."""
import math, sys
sys.path[:0] = [__file__.rsplit("/", 2)[0] + "/last-course-80"]
from play import events
from tests.test_ports import world_at
for wait in (240, 480):
    w = world_at({"lat_deg": 50.1999, "lon_deg": -4.9029}, wind=315.0, wind_kn=15.0, speed=4.0, ship="data/ships/merchant-brig.yaml", heading=23.0); w.submit("set plain sail"); w.run(wait); t0 = w.clock.tick; print("#####", wait, w.submit("shape a course for Falmouth").text[-260:])
    for m in range(50):
        w.run(60)
        if events(w, "ship.aground"): break
    for e in w.log:
        if e.tick > t0 and (e.kind.startswith(("helm.course", "ship.", "lookout.land")) or e.kind in ("evolution.failed",)): print("  ", e.tick - t0, e.kind, e.text[:420])
