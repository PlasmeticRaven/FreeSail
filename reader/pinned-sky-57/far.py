# ruff: noqa
"""(2) a ship far from the followed one: her weather, and the weather where she is. (3) the first hull gone. (1) the wind, air mass, blockade day and port day by the followed hull."""
import sys
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from tests.test_crews import world_at
from freesail.world.ships import vessel_from_spec
from freesail.world.geo import destination
c=lambda x:(x.sky,x.weather,x.visibility)
w=world_at(49.5,-5.5,climatology=True); w.submit("heave to")
def put(n,nm):
    w.vessels.serial+=1; w.vessels.add(vessel_from_spec(w,{"description":"merchant brig","name":n,"nation":"britain","position":destination(w.position,90.0,nm*1852.0),"goal":"bound for Falmouth","intent":"bound for Falmouth"},w.vessels.serial))
d=w.ship.dyn; d.x=290e3; w._geo_last=(w.ship_x,w.ship_y)
put("Near",3); put("Far",20); w.run(60)
from freesail.world.orders import hull_named
for n in ("Near","Far"):
    h=hull_named(w,n); w.run(120); f=w.first_hull; dx,dy=f._position.offset_to(h.vessel.position); x,y=(f._geo_last[0]+dx)/1e3,(f._geo_last[1]+dy)/1e3
    print(n,"awake",h.awake,"| she has",c(h.conditions),"| where she is",c(w.systems.conditions_at(x,y,w.clock.ship_time)),"| the followed has",c(w.conditions),"wind her",round(h.wind.base_speed,2),"at her place",round(w.systems.surface_wind_at(x,y)[1],2))
# scenario's day for a hull made later
w.run(60); h=hull_named(w,"Far"); print("start_time of the game",w.first_hull.scenario.start_time,"of a followed other",h.scenario.start_time)
w.follow("Far"); print("World.scenario is the followed hull's:",w.scenario is h.scenario, "nation",w.scenario.nation,"ports",w.scenario.ports,"business world",type(getattr(w,'business',None)))
