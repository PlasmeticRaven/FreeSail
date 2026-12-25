"""Fault 359, the count: along each port's way in (outer road, the track's marks, anchorage), where the captain's sentence
"the anchorage" would first let go: within 1.8 miles of the anchorage and the chart's water under (its depth_m in fathoms + 2)."""
import sys, os, math, json; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail import units
from freesail.world import captains as K
from freesail.world.geo import bearing_and_distance, destination
NM=units.NAUTICAL_MILE; w=T._track_world(); ch=w.chart
out=[]
for pid,port in sorted(w.dealings.ports.items()):
    a=port.anchorage; dm=getattr(a,"depth_m",None)
    N=float(f"{units.m_to_fathoms(float(dm))+2.0:.0f}") if dm else float(K.ANCHORAGE_FATHOMS)
    sea=[m[1] for m in (K._mark(w,str(m)) for m in (port.tracks or {}).get("from_sea") or []) if m]
    ms=sea+[port.outer_road.position]+[m[1] for m in (K._mark(w,str(m)) for m in (port.tracks or {}).get("in") or []) if m]+[a.position]
    pts=[]
    # a cast out to 1.8 miles even where the way in is shorter: begin 1.8 miles out on the line from the road's side
    for pa,pb in zip(ms,ms[1:]):
        b,d=bearing_and_distance(pa,pb); n=max(1,int(d//20))
        for i in range(n+1): pts.append(destination(pa,b,d*i/n))
    row={"port":pid,"N":N,"depth_m":dm}
    for tide in (0.0,"hw"):
        t=0.0
        first=None; least=None; back=None
        for p in pts:
            off=bearing_and_distance(p,a.position)[1]
            if off>1.8*NM: continue
            e=ch.depth_at(p)
            if e is None: continue
            f=units.m_to_fathoms(e)
            if least is None or f<least[0]: least=(round(f,1),round(off))
            if f<N and first is None: first=(round(off),round(f,1))
        row["first"]=first; row["least"]=least; break
    row["sea"]=len(sea); row["dry"]=min((units.m_to_fathoms(ch.depth_at(p)) for p in pts if ch.depth_at(p) is not None),default=None); row["way_nm"]=round(sum(bearing_and_distance(x,y)[1] for x,y in zip(ms,ms[1:]))/NM,2); row["at"]=round(units.m_to_fathoms(ch.depth_at(a.position) or 0),1)
    out.append(row)
json.dump(out,open(os.environ.get("OUT","/tmp/c359.json"),"w"))
F=[r for r in out if r["first"]]
print("ports",len(out),"without depth_m",sum(r["depth_m"] is None for r in out),"sentence true somewhere",len(F))
for lim in (0.25,0.5,1.0,1.5): print("first true farther than",lim,"mile:",sum(r["first"][0]>lim*NM for r in F))
for r in sorted(F,key=lambda r:-r["first"][0])[:int(os.environ.get("TOP","60"))]: print(r["port"],"N",r["N"],"first at",r["first"][0],"m in",r["first"][1],"fm; least",r["least"],"at the anchorage",r["at"],"way",r["way_nm"])
