"""The ports whose outer road is the berth and which have a mark a figure can fall on (carried fault 344, part (i)):
what the way to sea is today and with a figure, by geometry alone. Run from the root of part (i)'s tree."""
import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.world.captains import Planner
from freesail.world.geo import Position, bearing_and_distance as bd
from freesail import units
NM=units.NAUTICAL_MILE
w=T._track_world(); ch=w.chart; pl=Planner(w)
def walk(start, legs):
    s=start; segs=[]; over=[]
    for name,pos,r in legs:
        b,d=bd(s,pos)
        if d<=r*NM:
            over.append(name); continue
        f=(d-r*NM)/d
        e=Position(s.lat_deg+(pos.lat_deg-s.lat_deg)*f, s.lon_deg+(pos.lon_deg-s.lon_deg)*f)
        segs.append((s,e)); s=e
    return segs,over
def tell(segs):
    land=False; least=999.0; rocks=set()
    for a,b in segs:
        if bd(a,b)[1]<=1: continue
        x=ch.line_shore(a,b,20.0,skip_start_m=0.0,skip_end_m=0.0)
        if x is not None and x[2]: land=True
        d=ch.least_depth_along(a,b)
        if d is not None and d[0] is not None: least=min(least,float(d[0]))
        for f,off,c in ch.line_passes(a,b,0.0):
            if c: rocks.add(f.name)
    return land, round(least,1), sorted(rocks)
n55=0; rows=[]
for pid,p in sorted(w.ports.ports.items()):
    legs=pl._port_track(p,"to_sea")
    if not legs: continue
    berth=p.anchorage.position
    if bd(berth,p.outer_road.position)[1]>1.0: continue
    n55+=1
    raw=[(str(s),*w_) for s,w_ in zip(p.track["to_sea"], [ (l.words,l.position) for l in legs])] if False else None
    legs=[l for l in legs if bd(berth,l.position)[1]>1.0]
    k=[i for i,l in enumerate(legs[:-1]) if bd(berth,l.position)[1]<=3*NM]
    if not k: continue
    today=[(l.words,l.position,l.reached_nm) for l in legs]
    segs,over=walk(berth,today); a=tell(segs)
    got=None; res={}
    for R in (0.5,0.4,0.3,0.2,0.15,0.1):
        s2,o2=walk(berth,[(l.words,l.position,R if i in k else l.reached_nm) for i,l in enumerate(legs)]); res[R]=(tell(s2),o2)
        if got is None and not res[R][0][0]: got=R
    rows.append((p.name,k,legs,over,a,got,res))
    print(f"{p.name} | channel marks {[ (legs[i].words, round(bd(berth,legs[i].position)[1]/NM,2)) for i in k]} | today over: {over} land {a[0]} least {a[1]} rocks {a[2]} | first figure off the land {got}: "+ (f"over {res[got][1]} least {res[got][0][1]} rocks {res[got][0][2]}" if got else "-")+ f" | at 0.1 {res[0.1][0]}")
print(n55,"ports whose outer road is the berth;",len(rows),"with a mark for a figure")
