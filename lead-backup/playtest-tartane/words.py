"""Replies to a list of orders, each on a fresh world after plain sail. argv: tree, file."""
import os
import sys

tree, path = sys.argv[1], sys.argv[2]
sys.path.insert(0, tree)
os.chdir(tree)
from freesail.api.session import make_world  # noqa: E402
from freesail.core.world import Scenario  # noqa: E402

sc = Scenario(wind_from_deg=0.0, wind_speed_kn=12.0, gustiness=0.0, variability=0.0,
              ship_heading_deg=90.0, ship_speed_kn=0.0)
w = make_world(7, path, sc)
w.submit("set plain sail")
w.run(900)
n = len(w.log.all())
for order in sys.argv[3:]:
    r = w.submit(order)
    print(f">> {order}  ({r.kind}) {r.text[:330]}")
    w.run(420)
    for e in w.log.all()[n:]:
        if e.kind not in ("clock.bell", "order.accepted", "ship.leeway", "order.rejected"):
            print(f"      {e.tick:5d} {e.kind}: {e.text[:230]}")
    n = len(w.log.all())
