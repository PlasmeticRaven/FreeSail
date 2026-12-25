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
    def lay(R):
        ls=[]
        ch0=set(range(k)) if 0<k<len(legs) else set(range(1 if k==0 else 0,len(legs)-1))
        for n,l in enumerate(legs): ls.append((l.position, R if (R is not None and n in ch0) else l.reached_nm))
        return ls
    # marks passed over as she turns: reached from where the one before was reached
    def over(LL):
        s=start; n=0; first=True
        for (pos,r),l in zip(LL,legs):
            b,d=bd(s,pos)
            if d<=r*NM:
                if l.kind!="out" and (pos is not LL[-1][0]) and d>0.02*NM: n+=1
                continue
            f=(d-r*NM)/d; s=Position(s.lat_deg+(pos.lat_deg-s.lat_deg)*f, s.lon_deg+(pos.lon_deg-s.lon_deg)*f)
        return n
    L=lay(None); segs,p0=walk(start,L,None); row["today"]=dict(passed_at_once=p0,over=over(L),**tell(segs))
    for R in (0.5,0.4,0.3,0.2,0.15,0.1,0.05):
        segs,_=walk(start,lay(R),None); row[f"r{R}"]=dict(over=over(lay(R)),**tell(segs))
    tr=[(a,b) for a,b in T._track_legs(p,"to_sea")]; row["track"]=tell(tr); row["anch0"]=ks[0]=="anchorage"; row["road_is_berth"]=k==0 and bd(start,legs[0].position)[1]<0.3*NM
    out[pid]=row
json.dump(out,open(sys.argv[1],"w"),indent=0)
m=[k for k,v in out.items() if v.get("today")]
ov=[k for k in m if out[k]["today"]["over"]]
land=[k for k in m if out[k]["today"]["land"]]
print(len(out),"ports;",len(m),"with a way out; a mark passed over at",len(ov),ov)
print("line crosses land today at",len(land),land)
print("of them where a mark is passed over",len([k for k in land if k in ov]))
F=("0.5","0.4","0.3","0.2","0.15","0.1","0.05")
cure={}
for k in land:
    ok=[R for R in F if not out[k]["r"+R]["land"]]; cure[k]=ok[0] if ok else None
print("cured by a figure:",{k:v for k,v in cure.items() if v}); print("not by any:",[k for k,v in cure.items() if not v])
print("marks still passed over at the figure 0.2:",[k for k in ov if out[k]["r0.2"]["over"]]," at 0.1:",[k for k in ov if out[k]["r0.1"]["over"]]," at 0.05:",[k for k in ov if out[k]["r0.05"]["over"]])
print("land made worse by a figure (clear today, land at it):",{R:[k for k in m if k not in land and out[k]["r"+R]["land"]] for R in F})
print("least water today < 3 m and better/worse at 0.1:",{k:(out[k]["today"]["least"],out[k]["r0.1"]["least"]) for k in ov if out[k]["today"]["least"]<4})
print("track itself crosses land:",[k for k in m if out[k]["track"]["land"]]); print("anchorage first:",[k for k in m if out[k]["anch0"]]); print("road is berth:",[k for k in m if out[k]["road_is_berth"]])
