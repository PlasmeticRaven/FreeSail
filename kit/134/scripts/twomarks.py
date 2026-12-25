"""At how many ports the chart's place of the anchorage's name is not the port file's place"""
import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.world.geo import bearing_and_distance as bd
w=T._track_world(); ch=w.chart; out=[]; n=0
class Cap: pass
for k,p in sorted(w.dealings.ports.items()):
    for what,s in (("anchorage",p.anchorage),("road",p.outer_road)):
        fid=getattr(s,"feature_id","")
        f=ch.feature(fid) if fid else None
        name=(f.name if f is not None else s.name)
        g=ch.find_feature(name)
        d=round(bd(s.position,g.position)[1]) if g is not None else None
        out.append((d,k,what,name,fid,g.id if g is not None else None))
print("spots",len(out),"no feature by the name",sum(o[0] is None for o in out))
for lim in (50,185,370,926): print("apart over",lim,"m: anchorages",sum(o[0] is not None and o[0]>lim and o[2]=="anchorage" for o in out),"roads",sum(o[0] is not None and o[0]>lim and o[2]=="road" for o in out))
for o in sorted([o for o in out if o[0]],reverse=True)[:25]: print(o)
