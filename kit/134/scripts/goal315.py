from tests.test_brains import make_world, FRIGATE
from freesail.core.world import Scenario
from datetime import datetime
from freesail.world.ships import _goal_plan, port_course
from freesail.world.geo import Position
from types import SimpleNamespace
w = make_world(7, FRIGATE, Scenario(start_time=datetime(1805,6,12,10,0), wind_from_deg=270.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0, position={"lat_deg":49.5,"lon_deg":-5.5}, region="channel-west", nation="britain"))
print(len(w.ports.ports)); bad=[]
for p in w.ports.ports.values():
    for g in (f"bound for {p.name}", f"running home to {p.name}"):
        try: _goal_plan(w, g, Position(49.5,-5.5))
        except ValueError as e: bad.append((g, str(e)[:80]))
print("goals not read", bad)
