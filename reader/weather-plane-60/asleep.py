# ruff: noqa
"""(5) The captain takes command of a brig; his first ship sails on asleep for an hour, a day, and is waked and put to sleep again: does the plane slide? A fixed place on the sphere is asked where it lies on the weather's plane."""
import sys,time
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import tests.test_pinned_sky as P
from freesail.world.geo import destination,Position
from freesail.world import crews
from tests.test_crews import world_at
from freesail.world.ships import vessel_from_spec
w=world_at(49.3,-6.5,climatology=True); w.submit("set plain sail"); w.run(600)
w.vessels.serial+=1; w.vessels.add(vessel_from_spec(w,{"description":"merchant brig","name":"Betsey","nation":"britain","position":destination(w.position,200.0,3*1852.0),"goal":"bound for Falmouth","intent":"bound for Falmouth"},w.vessels.serial))
fixed=destination(w.position,225.0,40*1852.0); first=w.first_hull
def line(n):
    x,y=w.weather_plane(fixed); d=first._position.distance_to(fixed) if hasattr(first._position,"distance_to") else 0
    print(f"  {n:34} a fixed place lies at {x/1000:9.3f} {y/1000:9.3f} km | the first ship awake {first.awake} at {first.position.lat_deg:.3f} {first.position.lon_deg:.3f}, easting {first.ship_x/1000:.2f} {first.ship_y/1000:.2f}, sky {first.conditions.sky},{first.conditions.visibility} | vessel apart {first.vessel.position.distance_to(first._position) if hasattr(first.vessel.position,'distance_to') else ''}")
line("aboard the first"); brig=P._he_takes_the_brig(w); w.run(60); line("in command of the brig")
v=first.vessel
if first.awake: crews.demote(w,v)
print("   plan",v.plan[:2],"speed",v.speed_kn)
v.plan=[("point",destination(v.position,240.0,400*1852.0))]; v.cycle=False; v.speed_kn=7.0; t=time.time()
for k in (1,6,12,24)[:int(sys.argv[1]) if len(sys.argv)>1 else 2]:
    while w.clock.tick<600+120+3600*k: w.run(1800)
    line(f"{k} h on, asleep"); 
    if time.time()-t>80: break
for k in range(6): crews.promote(w,v); w.run(67); crews.demote(w,v); w.run(127)
line("waked and asleep six times")
