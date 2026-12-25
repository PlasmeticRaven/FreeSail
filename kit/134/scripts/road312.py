import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.world.captains import Planner, Intent
from freesail.world.geo import bearing_and_distance as bd
w=T._track_world(); pl=Planner(w); rows=[]
for pid,p in sorted(w.ports.ports.items()):
    a=bd(p.outer_road.position,p.anchorage.position)[1]/1852; m=bd(p.outer_road.position,p.mooring.position)[1]/1852; s=bd(p.outer_road.position,p.shore.position)[1]/1852
    fs=pl._port_track(p,"from_sea"); inn=pl._port_track(p,"in")
    rows.append((a,m,s,p.reach_nm,pid,[l.kind for l in fs],len(inn)))
print(len(rows))
near=[r for r in rows if r[0]<0.02]; print("outer road IS the anchorage",len(near))
f=[r for r in rows if r[0]>=0.02]; print("apart",len(f))
w1=[r for r in f if min(r[0],r[1])<=r[3]]; print("apart, anchorage or mooring within the reach of the outer road",len(w1)); b=[r for r in f if min(r[0],r[1])>r[3]]
print("beyond the reach",len(b)); 
for r in sorted(b,reverse=True): print(f"  {r[4]:26s} road to anchorage {r[0]:.1f} mooring {r[1]:.1f} landing {r[2]:.1f}")
print("anchorage beyond half a mile",len([r for r in f if r[0]>0.5]))
print("within:"); print("  "+"; ".join(f"{r[4]} {r[0]:.1f}" for r in sorted(w1,reverse=True)))
