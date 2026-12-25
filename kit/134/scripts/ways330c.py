import math,sys,os,types,time; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail import units
from freesail.world import captains as K
t0=time.time()
w=T._track_world(); ch=w.chart
rows={}
for pid,port in sorted(w.dealings.ports.items()):
    a=(port.anchorage.name,port.anchorage.position); o=(port.outer_road.name,port.outer_road.position)
    for which,(first,last) in {"in":(o,a),"to_sea":(a,None),"from_sea":(None,o)}.items():
        ms=[K._mark(w,str(m)) for m in (port.tracks or {}).get(which) or []]
        ms=[m for m in [first,*ms,last] if m]
        for (na,pa),(nb,pb) in zip(ms,ms[1:]):
            if pa.distance_to(pb)<1 if hasattr(pa,"distance_to") else math.hypot(*pa.offset_to(pb))<1: continue
            for f,off,crosses in ch.line_passes(pa,pb,0.0):
                head=f.head_above_datum_m()
                if head is None or not f.is_ground if hasattr(f,"is_ground") else head is None: continue
                for dr,b in ((2.6,5.8),(3.35,6.5),(5.5,14.2)):
                    if -head<dr:
                        k=(pid,f.name,dr); c=off-f.strikes_within
                        old=off-f.berth
                        if k not in rows or c<rows[k][0]: rows[k]=(c,old,off,f.extent_m,f.extent_by,f.kind,which)
print("t",round(time.time()-t0))
for dr in (2.6,3.35,5.5):
    s={k:v for k,v in rows.items() if k[2]==dr}
    print("draught",dr,"struck old",sum(v[1]<0 for v in s.values()),"new",sum(v[0]<0 for v in s.values()))
    for k,v in s.items():
        if v[1]<0: print("   ",k[0],"|",k[1],v[5],v[6],"off",round(v[2]),"size",v[3],v[4],"new clear by",round(v[0]))
