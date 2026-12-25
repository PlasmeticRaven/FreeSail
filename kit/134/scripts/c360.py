import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.world import captains as K
from freesail.world.geo import bearing_and_distance as bd
w=T._track_world(); rows=[]
for k,p in sorted(w.dealings.ports.items()):
    a=p.anchorage.position
    ms=[p.outer_road.position]+[m[1] for m in (K._mark(w,str(m)) for m in (p.tracks or {}).get("in") or []) if m]
    rows.append((round(bd(a,ms[0])[1]/1852,1),round(max(bd(a,m)[1] for m in ms)/1852,1),k))
print("road over 6:",[r for r in rows if r[0]>6]); print("some mark over 6:",[r for r in rows if r[1]>6]); print("mark+1.5 over 6:",[r for r in sorted(rows,reverse=True) if r[1]+1.5>6])
