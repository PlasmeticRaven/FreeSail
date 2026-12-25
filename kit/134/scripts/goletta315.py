"""A far trader bound to the Goletta by its id: she comes to the port, sells, and her next voyage is written by the game."""
from datetime import datetime
from freesail.core.world import Scenario
from tests.test_brains import FRIGATE, make_world, put
w = make_world(7, FRIGATE, Scenario(start_time=datetime(1805,6,12,6,0), wind_from_deg=20.0, wind_speed_kn=12.0, gustiness=0.0, variability=0.0,
    position={"lat_deg":37.6,"lon_deg":10.9}, region="tunis-coast", nation="britain", ports=["la-goletta","bona","cagliari","trapani","palermo"]))
w.crewed_settings={"cap":0}
g = w.ports.ports["la-goletta"]; print(g.name, g.outer_road.position, "find:", w.ports.find(g.name))
at = g.outer_road.position
v = put(w, "merchant brig", "sweden" if "sweden" in str(w.nations.__dict__).lower() else "britain", {"lat_deg":at.lat_deg+0.05,"lon_deg":at.lon_deg+0.05}, "bound for the Goletta", intent="trade 40 tons of corn from Bona to la-goletta", name="Anna")
print(v.brain.intent)
last=None
try:
    for h in range(90*60):
        w.run(60)
        s=(v.brain.state, v.done, v.brain.intent.words)
        if s!=last: print(w.clock.tick, s); last=s
        if v.done: break
except Exception as e: print("RAISED at", w.clock.tick, repr(e)[:200]); print(w.fault and w.fault.error[:200]); print("\n".join(w.fault.trace.splitlines()[-9:]))
