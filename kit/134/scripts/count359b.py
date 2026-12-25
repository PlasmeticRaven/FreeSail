"""Fault 359, the second count: along the last 1.8 miles of each port's way in, over how much of the way beyond half a mile
(and beyond a quarter) the captain's sentence is true by the chart's water; a cast must find it there."""
import sys, os, json; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail import units
from freesail.world import captains as K
from freesail.world.geo import bearing_and_distance as bd, destination
NM=units.NAUTICAL_MILE; w=T._track_world(); ch=w.chart; out=[]
for pid,port in sorted(w.dealings.ports.items()):
    a=port.anchorage; dm=getattr(a,"depth_m",None)
    N=float(f"{units.m_to_fathoms(float(dm))+2.0:.0f}") if dm else float(K.ANCHORAGE_FATHOMS)
    sea=[m[1] for m in (K._mark(w,str(m)) for m in (port.tracks or {}).get("from_sea") or []) if m]
    ms=sea+[port.outer_road.position]+[m[1] for m in (K._mark(w,str(m)) for m in (port.tracks or {}).get("in") or []) if m]+[a.position]
    far=[]; run=0.0
    for pa,pb in zip(ms,ms[1:]):
        b,d=bd(pa,pb); n=max(1,int(d//20))
        for i in range(n+1):
            p=destination(pa,b,d*i/n); off=bd(p,a.position)[1]
            if not 0.5*NM<off<=1.8*NM: continue
            e=ch.depth_at(p)
            if e is not None: far.append((off,units.m_to_fathoms(e)<N))
    t=sum(x for _,x in far); out.append((pid,N,len(far)*20,round(t/len(far),2) if far else None,max((o for o,x in far if x),default=None)))
json.dump(out,open(os.environ["OUT"],"w"))
F=[r for r in out if r[3]]
print("ports",len(out),"true somewhere beyond half a mile",len(F),"over a quarter of that way",sum(r[3]>=.25 for r in F),"half",sum(r[3]>=.5 for r in F),"nine tenths",sum(r[3]>=.9 for r in F))
for r in out:
    if r[0] in ("st-malo","falmouth","dartmouth","brest","plymouth","lisbon","portsmouth"): print(r)
