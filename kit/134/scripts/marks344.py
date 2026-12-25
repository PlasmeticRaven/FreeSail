"""Every port's way out as a captain goes by it: straight from her berth for each mark, turned when she is within R miles of it.
R as today (2.0; the outer road 0.6) and at figures a file might give. For each: whether a line of hers crosses the land, the least
depth at the datum along her lines, dangers crossed. Read only; no ship sailed (geometry alone)."""
import sys,os,json; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.world.captains import Planner
from freesail.world.geo import Position, bearing_and_distance as bd
from freesail import units
NM=units.NAUTICAL_MILE
w=T._track_world(); ch=w.chart; pl=Planner(w)
def walk(start, legs, R):
    """The straight lines she makes: legs [(pos,reached)]"""
    s=start; segs=[]; passed0=0; moved=False
    for pos,r in legs:
        r = r if R is None else R
        b,d=bd(s,pos)
        if d<=r*NM:
            if not moved: passed0+=1
            continue
        go=d-r*NM; f=go/d
        e=Position(s.lat_deg+(pos.lat_deg-s.lat_deg)*f, s.lon_deg+(pos.lon_deg-s.lon_deg)*f)
        segs.append((s,e)); s=e; moved=True
    return segs,passed0
def tell(segs):
    land=False; least=99.0; rocks=[]
    for a,b in segs:
        L=bd(a,b)[1]
        x=ch.line_shore(a,b,20.0,skip_start_m=0.0,skip_end_m=0.0) if L>1 else None
        if x is not None and x[2]: land=True
        if L>1:
            d=ch.least_depth_along(a,b)
            if d is not None and d[0] is not None: least=min(least,float(d[0]))
        for f,off,c in ch.line_passes(a,b,0.0):
            if c: rocks.append(f.name)
    return dict(land=land,least=round(least,1),rocks=sorted(set(rocks)))
out={}
for pid,p in sorted(w.ports.ports.items()):
    legs=pl._port_track(p,"to_sea")
    if not legs: out[pid]=dict(none=True); continue
    start=p.anchorage.position
    ks=[l.kind for l in legs]
    k=ks.index("out") if "out" in ks else len(legs)
    row=dict(kinds=ks, before=k, n=len(legs), dist=[round(bd(start,l.position)[1]/NM,2) for l in legs], steps=[round(bd(a,b)[1]/NM,2) for a,b in zip([start]+[l.position for l in legs],[l.position for l in legs])], course=getattr(p.pilot,"course_out_deg",None))
    if k==0:
        out[pid]=row; continue
    # she shapes for marks until the outer road, whose leg is passed on her course, shaped for today after the first
    L=[(l.position,l.reached_nm) for l in legs]
    segs,p0=walk(start,L,None); row["today"]=dict(passed_at_once=p0,**tell(segs))
    for R in (0.5,0.4,0.3,0.2,0.15,0.1,0.05):
        LL=[(l.position, R if (i<k and l.kind=="to") else l.reached_nm) for i,l in enumerate(legs)]
        if "out" not in ks: LL=[(l.position,R) for l in legs]
        segs,_=walk(start,LL,None); row[f"r{R}"]=tell(segs)
    tr=[(a,b) for a,b in T._track_legs(p,"to_sea")]; row["track"]=tell(tr)
    out[pid]=row
json.dump(out,open(sys.argv[1],"w"),indent=0)
m=[k for k,v in out.items() if v.get("today")]
print(len(out),"ports;",len([1 for v in out.values() if v.get("none")]),"no to_sea;",len([1 for v in out.values() if v.get("before")==0]),"outer road first;",len(m),"with marks before it or no road in the track")
print("passed at once >=1:",len([k for k in m if out[k]["today"]["passed_at_once"]]))
for k in m:
    v=out[k]; t=v["today"]
    print(f"{k:18s} n{v['n']} before {v['before']} road {'y' if 'out' in v['kinds'] else 'n'} at once {t['passed_at_once']} steps {v['steps']} | track land {v['track']['land']} {v['track']['least']} m {v['track']['rocks']} | today land {t['land']} {t['least']} {t['rocks']}")
    print("      "+"; ".join(f"{R}: {'LAND' if v['r'+R]['land'] else 'ok'} {v['r'+R]['least']}{' '+','.join(v['r'+R]['rocks']) if v['r'+R]['rocks'] else ''}" for R in ("0.5","0.4","0.3","0.2","0.15","0.1","0.05")))
