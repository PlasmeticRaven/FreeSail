"""After the player's order has raised on the old code: is the order in the record, and what is she?"""
from datetime import datetime
from freesail.core.world import Scenario
from freesail.world import prizes as P
from tests.test_brains import FRIGATE, make_world, put
w = make_world(7, FRIGATE, Scenario(start_time=datetime(1805,6,12,10,0), wind_from_deg=270.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0, position={"lat_deg":49.5,"lon_deg":-5.5}, region="channel-west", ports=["brest"], nation="britain"))
w.submit("heave to")
b = put(w, "merchant brig", "france", {"lat_deg":49.5,"lon_deg":-5.49}, "bound for the Start", name="X"); w.run(61)
b.struck=True; b.plan=[("lie_to", float("inf"))]
try: w.submit("take possession of her")
except ValueError as x: print("raised", str(x)[:60])
print("orders in the record:", [o for o in getattr(w,"orders",[])][-2:] if hasattr(w,"orders") else [k for k in vars(w) if "order" in k])
print("her record", {k:(P.record_of(b) or {}).get(k) for k in ("captor","crew","prisoners","manned")}, "nation", b.nation, "struck", b.struck)
for t in ("take the prisoners aboard","burn the prize","take possession of the X"):
    try: e=w.submit(t); print(t,"->",e.kind,e.text)
    except Exception as x: print(t,"RAISED",str(x)[:80])
