from datetime import datetime
from freesail.core.world import Scenario
from freesail.world import prizes as P
from tests.test_brains import FRIGATE, make_world, put
import traceback
for cap in (0, None):
  for ports in (["falmouth"], ["falmouth","brest"]):
    w = make_world(7, FRIGATE, Scenario(start_time=datetime(1805,6,12,10,0), wind_from_deg=270.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0,
        position={"lat_deg":49.5,"lon_deg":-5.5}, region="channel-west", ports=ports, nation="britain"))
    if cap is not None: w.crewed_settings={"cap":cap}
    print(w.world_order('ship: a merchant brig "X" of Britain at 49 20 N 5 29 W, bound for the Start').text)
    print(w.world_order('ship: a schooner "Hasard" of France at 49 20 N 5 30 W, cruising off the Lizard within 20 miles').text)
    print(w.world_order('ship "Hasard": intent cruise for prizes off the Lizard within 20 miles').text)
    b = w.vessels.find("X")
    try:
        e = w.world_order('ship "X": a prize of the Hasard'); print("  ORDER:", e.kind, e.text, e.data.get("result"))
    except Exception as x: print("  ORDER RAISED", type(x).__name__, str(x)[:90])
    print("  half:", b.nation, b.role, P.is_prize(b), b.struck, "fault", w.fault, "journal", [e for e in w.world_orders][-1:])
    try: w.run(120); print("  ran", w.clock.tick, b.plan, P.is_prize(b))
    except Exception as x: print("  RUN RAISED", x)
