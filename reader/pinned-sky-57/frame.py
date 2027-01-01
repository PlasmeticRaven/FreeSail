# ruff: noqa
"""The weather's plane: how far from the start is the boat (and a far ship, followed) read, after the ship has run from her start? By the systems' own weather, nothing pinned."""
import sys,time
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from tests.test_crews import world_at
def c(x): return None if x is None else (x.sky,x.weather,x.visibility,round(x.pressure_hpa,1),x.air_mass)
def line(w,n):
    h=w.own; print(f"  {n:34} followed {w.followed!s:14} x,y km {w.ship_x_km:8.2f} {w.ship_y_km:8.2f} pos {w.position.lat_deg:.3f} {w.position.lon_deg:.3f} | {c(w.conditions)} wind {w.wind.base_speed:.2f} from {w.wind.base_direction*57.3:.0f}")
import math
def truth(w,pos):
    f=w.first_hull; dx,dy=f._position.offset_to(pos); return (f._geo_last[0]+dx)/1000,(f._geo_last[1]+dy)/1000
def show(w,n):
    line(w,n); x,y=truth(w,w.position); cc=w.systems.conditions_at(x,y,w.clock.ship_time); ws=w.systems.surface_wind_at(x,y); print("        at her true place on the systems' plane",round(x,2),round(y,2),c(cc),"wind",round(ws[1],2),"from",round(ws[0]*57.3)%360)
    for hid,h in w.hulls.items():
        if h is not w.own: print("        not followed:",hid,c(h.conditions),"wind",round(h.wind.base_speed,2),"from",round(h.wind.base_direction*57.3)%360,h.wind.air_mass)
w=world_at(49.5,-5.5,climatology=True); w.submit("set plain sail"); w.run(3600*int(sys.argv[1])); w.submit("heave to"); w.run(900); show(w,"aboard")
from freesail.world.ships import vessel_from_spec
from freesail.world.geo import destination
w.vessels.serial+=1; w.vessels.add(vessel_from_spec(w,{"description":"merchant brig","name":"Betsey","nation":"britain","position":destination(w.position,90.0,20*1852.0),"goal":"bound for Falmouth","intent":"bound for Falmouth"},w.vessels.serial))
print("  ",w.submit("go to the launch").text[:120]); w.run(121); show(w,"in the boat")
w.submit("come alongside"); w.run(600); show(w,"aboard again"); w.follow("Betsey"); w.run(121); show(w,"the brig twenty miles east followed"); w.follow("the ship"); w.run(61); show(w,"the ship followed again")
