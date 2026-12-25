import yaml,glob,os,sys,math
root=sys.argv[1]; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail.world.geo import bearing_and_distance as bd
from freesail.core.world import Position
c=load_chart("atlantic-east"); FM=1.8288
print("St Malo 4 1/2:",round(c.depth_at(Position(48.6459,-2.0402)),1),"m,",[round(x) for x in bd(Position(48.64532,-2.04358),Position(48.6459,-2.0402))])
from freesail.world.ports import *
import freesail.world.ports as P
n=named=byname=0; far=[]; dep=[]; none=[]
for p in sorted(glob.glob("data/ports/*.yaml")):
    k=os.path.basename(p)[:-5]; d=yaml.safe_load(open(p,encoding="utf-8"))
    for w in ("anchorage","mooring"):
        a=d.get(w)
        if not isinstance(a,dict): 
            if w=="mooring": none.append(k)
            continue
        f=c.features.get(a.get("feature")) if a.get("feature") else None
        pos=Position(a["lat_deg"],a["lon_deg"]) if "lat_deg" in a else f.position
        m=c.find_feature(f.name if f else a["name"])
        if w=="mooring":
            n+=1; named+=bool(f); byname+=bool(m)
        if m:
            r=bd(pos,m.position)[1]
            if r>=185.2: far.append((k,w,a["name"],m.id,round(r)))
        fig=a.get("depth_fathoms") or (f.depth_fathoms if f else None); wat=c.depth_at(pos)/FM
        if w=="anchorage":
            dep.append((k,fig,round(wat,1)))
print("moorings",n,"name a mark",named,"the chart has the name",byname,"none",none); print("over a cable:",far)
nf=[x for x in dep if x[1] is None]; print("no figure:",[x[0] for x in nf])
o=[x for x in dep if x[1] and abs(x[2]-x[1])>max(1.0,.25*x[1])]; print(len(dep),"anchorages; water parts from the figure by more than a fathom and a quarter of it:",len(o)); print(" less water:",[x for x in o if x[2]<x[1]]); print(" more water:",[x for x in o if x[2]>x[1]])
