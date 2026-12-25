import json,math
from freesail.ship.loader import load_ship
from freesail.api import viewer_ships as V
from freesail.physics.motion import Particulars
def diff(a,b,p=""):
    if type(a)!=type(b): return [(p,str(a)[:50],str(b)[:50])]
    if isinstance(a,dict): return sum((diff(a.get(k),b.get(k),p+"."+k) for k in sorted(set(a)|set(b))),[])
    if isinstance(a,list):
        if len(a)!=len(b): return [(p+"#",len(a),len(b))]
        return sum((diff(x,y,p+"[*]") for x,y in zip(a,b)),[])
    return [] if a==b else [(p,a,b)]
import collections
for x,y in (("brig","merchant-brig"),("coastguard-tartane","tartane"),("privateer-schooner","topsail-schooner"),("polacre-of-war","polacre")):
    A,B=(V.drawing(load_ship(f"data/ships/{n}.yaml")) for n in (x,y)); d=diff(A,B); c=collections.OrderedDict()
    for p,a,b in d: c.setdefault(p,[0,a,b]); c[p][0]+=1
    print(x,"/",y,{k:v for k,v in list(c.items())[:12]})
# draught and displacement from the served stations
for n in ("brig","frigate-36","corvette-20","cutter"):
    s=load_ship(f"data/ships/{n}.yaml"); st=V.drawing(s)["hull"].get("stations"); sp=s.hull.spec
    if not st: print(n,"no stations"); continue
    pts=[p for q in st for p in q]; zmin=min(p[1] for p in pts)
    secs=[]
    for q in st:
        q=[p for p in q if len(p)==3]; xs=sum(p[0] for p in q)/len(q); w=sorted((p[1],p[2]) for p in q if p[1]<=0.05); ar=sum((w[i+1][0]-w[i][0])*(w[i+1][1]+w[i][1]) for i in range(len(w)-1)); secs.append((xs,ar))
    secs.sort(); vol=sum((secs[i+1][0]-secs[i][0])*(secs[i+1][1]+secs[i][1])/2 for i in range(len(secs)-1))
    print(n,"lowest point served %.2f m under the water; her draught in the books %.2f"%(-zmin,sp.draught_m),"; volume x 1.025 = %.0f t, in the books %.0f"%(vol*1.025,sp.displacement_kg/1000))
# her period with water in her
import copy
for n in("cutter","frigate-36","brig"):
    p=Particulars.of(load_ship(f"data/ships/{n}.yaml"))
    f=lambda g: round(Particulars(p.beam_m,g,p.length_m).roll_period_s/.5)*.5
    b=[g/100 for g in range(5,300) if f(g/100)==f(p.gm_m)]
    print(n,"GM",p.gm_m,"served period",f(p.gm_m),"holds for GM",b[0],"to",b[-1])
