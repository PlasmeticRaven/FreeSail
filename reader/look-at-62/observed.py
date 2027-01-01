# ruff: noqa
"""An observed world (no ship of the player's) under the systems' weather: the view moved by `look at`, and the weather and wind of a ship that has not moved."""
import sys
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from tests.test_crews import world_at
from freesail.world.orders import hull_named
c=lambda x:x and (x.sky,x.weather,x.visibility,round(x.pressure_hpa,1))
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
sf=load_scenario(str(Path(__file__).with_name("observed-systems.yaml"))); w=make_scenario_world(sf); begin(w,sf); w.run(60)
v=min(w.vessels.vessels,key=lambda v:v.position.distance_to(w.position) if hasattr(v.position,"distance_to") else 0); w.follow(v.name); w.run(120); w.follow("nobody"); w.run(60)
def line(n):
    h=v.crew; r=v._wind_at(w); pl=(w.weather_plane if hasattr(w,"weather_plane") else w.plane_of)(v.position); print(f"  {n:24} view {w.position.lat_deg:.2f} {w.position.lon_deg:.2f} {c(w.conditions)} | {v.name} {v.position.lat_deg:.2f} {v.position.lon_deg:.2f}: wind from {r[0]:.0f} at {r[1]:.2f}; her sky {c(h.conditions) if h else None}; on the plane {[round(a/1000) for a in pl]}; gusts of {h.wind.air_mass if h else None} air")
line("at the start")
for p in ("49 30 N 12 30 W","46 00 N 6 00 W","the Lizard"):
    w.look_at(p); w.run(60); line("look at "+p)
w.follow(v.name); w.run(60); line("she is followed")
