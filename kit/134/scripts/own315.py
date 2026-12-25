"""The player, no port open to him, orders possession of a far ship with no captain who has struck to another, a boat's pull off."""
from datetime import datetime
from freesail.core.world import Scenario
from freesail.world import prizes as P
from tests.test_brains import FRIGATE, make_world, put
for ports in (["brest"], ["falmouth"]):
    w = make_world(7, FRIGATE, Scenario(start_time=datetime(1805,6,12,10,0), wind_from_deg=270.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0, position={"lat_deg":49.5,"lon_deg":-5.5}, region="channel-west", ports=ports, nation="britain"))
    w.submit("heave to")
    b = put(w, "merchant brig", "france", {"lat_deg":49.5,"lon_deg":-5.49}, "bound for the Start", name="X"); w.run(61)
    print(ports, "hull", b.crew, "brain", b.brain); b.struck = True; b.plan=[("lie_to", float("inf"))]
    try: e = w.submit("take possession of her"); print("  ", e.kind, e.text[:300], e.data.get("result"))
    except Exception as x: print("   ORDER RAISED", type(x).__name__, str(x)[:100])
    print("   prize", P.is_prize(b), b.nation, b.role, "fault", w.fault, "men", len(w.ship.extra["crew"].sailors))
    try: w.run(60); print("   ran on", w.clock.tick)
    except Exception as x: print("   RUN RAISED", x)
