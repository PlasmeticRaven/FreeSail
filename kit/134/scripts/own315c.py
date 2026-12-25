"""The same order given through the console, as the page gives it: what the player is told."""
from datetime import datetime
from freesail.core.world import Scenario
from freesail.world import prizes as P
from tests.test_brains import FRIGATE, make_world, put
from freesail.ui import console as C
import inspect
w = make_world(7, FRIGATE, Scenario(start_time=datetime(1805,6,12,10,0), wind_from_deg=270.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0, position={"lat_deg":49.5,"lon_deg":-5.5}, region="channel-west", ports=["brest"], nation="britain"))
w.submit("heave to")
b = put(w, "merchant brig", "france", {"lat_deg":49.5,"lon_deg":-5.49}, "bound for the Start", name="X"); w.run(61)
b.struck=True; b.plan=[("lie_to", float("inf"))]
c = C.Console(w)
for t in ("take possession of her","take possession of her"):
    try: print(t, "->", c.handle_line(t))
    except Exception as x: print("RAISED", type(x).__name__, x)
print("prize", P.is_prize(b), b.nation, b.role, "colours", getattr(b,"colours",None), "struck", b.struck, "men", len(w.ship.extra["crew"].sailors), "fault", w.fault)
