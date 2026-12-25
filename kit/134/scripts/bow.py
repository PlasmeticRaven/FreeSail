import json,sys,os,math; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.world.geo import Position as P
w=T._track_world(); ch=w.chart
def ring(p,r,n=24):
    out=[]
    for i in range(n):
        a=2*math.pi*i/n
        d=ch.depth_at(P(p.lat_deg+r*math.cos(a)/111120,p.lon_deg+r*math.sin(a)/111120/math.cos(math.radians(p.lat_deg))))
        out.append(99 if d is None else d)
    return min(out)
bad=[]
for pid,port in sorted(w.dealings.ports.items()):
    p=port.anchorage.position; o=port.outer_road.position
    a=ch.depth_at(p); r1=ring(p,15); r2=ring(p,60); r3=ring(p,185)
    if (a is not None and a<3.6) or r1<3.6 or r2<3.6: bad.append((pid,round(a or -99,1),round(r1,1),round(r2,1),round(r3,1),port.anchorage.name))
print(len(w.dealings.ports),"ports; anchorage under 3.6 m at the mark, 15 m off, or 60 m off:",len(bad))
for b in bad: print(*b)
