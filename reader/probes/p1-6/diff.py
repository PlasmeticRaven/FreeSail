import sys,io,json,pathlib
sys.setrecursionlimit(100000)
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.core import replay as R
from freesail.ui.server import Driver
from freesail.api import viewer_coast as VC, viewer_ships as VS
def play(watch,n,name,only=None):
    sf=load_scenario(pathlib.Path("data/scenarios")/f"{name}.yaml")
    w=make_scenario_world(sf); w.__dict__["sail_salt"]="ab"*16; begin(w,sf); d=Driver(w)
    for i in range(n):
        if watch and i%15==0:
            if only=="ships": VS.ships(w)
            else: d.snapshot()
        w.tick()
    if watch: VC.coast_view(w)
    return R._Unpickler(io.BytesIO(R.checkpoint_bytes(w))).load()
out={}
def cmp(a,b,path,seen):
    if (id(a),id(b)) in seen: return
    seen[(id(a),id(b))]=(a,b)
    if type(a) is not type(b): out[path]=(type(a).__name__+":"+repr(a)[:60],type(b).__name__+":"+repr(b)[:60]); return
    if a is None or isinstance(a,(int,float,str,bool,bytes)):
        if a!=b and not(a!=a and b!=b): out[path]=(repr(a)[:70],repr(b)[:70])
        return
    if isinstance(a,dict):
        for k in list(a)+[k for k in b if k not in a]:
            if k in("chart","_subscribers"): continue
            if (k in a)!=(k in b): out[path+f"[{str(k)[:40]}]"]=("absent" if k not in a else "present: "+repr(a[k])[:60],"absent" if k not in b else "present: "+repr(b[k])[:60])
            else: cmp(a[k],b[k],path+f".{str(k)[:30]}",seen)
        if list(a)!=list(b) and set(a)==set(b): out[path+"<order>"]=("","")
    elif isinstance(a,(list,tuple)) or type(a).__name__=="deque":
        if len(a)!=len(b): out[path+"#len"]=(len(a),len(b))
        for i,(x,y) in enumerate(zip(a,b)): cmp(x,y,path+f"[{i}]",seen)
    elif type(a).__name__=="Random":
        if a.getstate()!=b.getstate(): out[path]=("rng","rng")
    elif hasattr(a,"__dict__"): cmp(vars(a),vars(b),path,seen)
    if hasattr(a,"__slots__") and not isinstance(a,(dict,list,tuple)):
        for s in a.__slots__: cmp(getattr(a,s,None),getattr(b,s,None),path+"."+s,seen)
name,n=sys.argv[1],int(sys.argv[2])
cmp(play(False,n,name),play(True,n,name),"w",{})
import re,collections
c=collections.OrderedDict()
for k,v in out.items():
    kk=re.sub(r"\[\d+\]","[*]",k); c.setdefault(kk,[0,v,k]); c[kk][0]+=1
print(name,n,len(out),"differences")
for k,(m,v,ex) in list(c.items())[:45]: print(m,k,v)
