# ruff: noqa
"""A fog of the weather's own (nothing pinned), a long way from the place the game began: the captain goes into his boat, or a far ship is followed."""
import sys
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from datetime import datetime
from tests.test_crews import world_at
from freesail.world.ships import vessel_from_spec
from freesail.world.geo import destination
c=lambda x:(x.sky,x.weather,x.visibility,round(x.pressure_hpa,1))
def see(w,n): print(f"  {n:22}","the followed:",c(w.conditions),"| the ship:",c(w.first_hull.conditions),"| the glass",round(w.glass.hpa,1) if getattr(w.glass,"hpa",None) else "", "| sails seen from the followed:",[round(s.distance_m) for s in w.lookout.sightings if s.seen_as=="sail"])
w=world_at(49.5,-5.5,climatology=True); S=w.systems; t=w.clock.ship_time
# where, in this weather as it is, is there fog, and is it clear at the start?
spots=[]
for dx in range(-900,901,50):
    for dy in range(-900,901,50):
        k=S.conditions_at(float(dx),float(dy),t)
        if k.weather!=S.conditions_at(0.,0.,t).weather: spots.append((abs(dx)+abs(dy),dx,dy,k.weather,k.visibility))
print("   at the start:",c(S.conditions_at(0.,0.,t)),"| other weather nearest:",sorted(spots)[:4])
if not spots: sys.exit()
want=sorted(spots,key=lambda s:(s[3]!="fog",s[4]=="the horizon",s[0]))[0]; print("   the ship is put",want)
d=w.ship.dyn; d.x,d.y=want[1]*1000.,want[2]*1000.; w._geo_last=(w.ship_x,w.ship_y)  # as if she had run there; her place on the globe left as it is
w.submit("set plain sail"); w.submit("heave to"); w.run(120); see(w,"aboard")
w.vessels.serial+=1; w.vessels.add(vessel_from_spec(w,{"description":"merchant brig","name":"Betsey","nation":"britain","position":destination(w.position,90.0,3*1852.0),"goal":"bound for Falmouth","intent":"bound for Falmouth"},w.vessels.serial)); w.run(60); see(w,"a brig three miles off")
n=len(w.log); print("  ",w.submit("go to the launch").text[:60]); w.run(121); see(w,"in the boat"); print("   boat's place on the plane, km",round(w.ship_x_km,2),round(w.ship_y_km,2))
w.submit("come alongside"); w.run(600); see(w,"aboard again"); w.follow("Betsey"); w.run(121); see(w,"the brig followed")
