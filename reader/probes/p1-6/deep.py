"""deep.py SCENARIO TICKS MODE [ck N] [start ISO]; modes none|page|gl. Digest of whole state."""
import sys, json, hashlib, pathlib, time, re, types
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.core import replay as R
from freesail.ui.server import Driver
name,n,mode=sys.argv[1],int(sys.argv[2]),sys.argv[3]
ck=int(sys.argv[4]) if len(sys.argv)>4 else 0
start=sys.argv[5] if len(sys.argv)>5 else ""
p=pathlib.Path("data/scenarios")/f"{name}.yaml"
if start:
    t=re.sub(r"(?m)^start:.*$",f"start: {start}",p.read_text(),count=1)
    p=pathlib.Path(sys.argv[0]).parent/f"{name}-{start.replace(':','')}-{mode}-{ck}.yaml"; p.write_text(t)
sf=load_scenario(p)
w=make_scenario_world(sf); w.__dict__["sail_salt"]="ab"*16; begin(w,sf)
d=Driver(w)
from freesail.api import viewer_ships as VS, viewer_coast as VC
class Canvas:
    n=0
    def wants_chart(self,k): return False
    def draw(self,req,wait):
        json.dumps({k:v for k,v in req.items()},default=str); Canvas.n+=1; return "no picture"
    def close(self): pass
from freesail.ui.painter import Painter
pt=Painter(Canvas(),gl=True)
def look(i):
    if mode=="none": return
    if i%15==0:
        s=d.snapshot(); json.dumps(s)
        for x in s["ships"]: json.dumps(VS.graph_of(w,x["key"]))
        look.most=max(look.most,len(s["ships"]))
        if i%300==0: VC.coast_view(w)
    if mode=="gl" and i%60==0:
        for h in list((w.__dict__.get("hulls") or {}).values())[:4]:
            seat=types.SimpleNamespace(hull=h,station="captain",hull_id=str(getattr(h,"id","")),afloat=False)
            r=pt.paint_for(w,seat,"ship","","x","")
look.most=0
def walk(o,seen,h,depth=0):
    if o is None or isinstance(o,(int,float,str,bytes,bool)): h.update(repr(o).encode()); return
    if id(o) in seen: h.update(b"@"); return
    seen[id(o)]=o
    t=type(o).__name__; h.update(t.encode())
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(k,str) and k in SKIP: continue
            h.update(repr(k)[:80].encode() if isinstance(k,(str,int,tuple)) else b"k"); walk(v,seen,h)
    elif isinstance(o,(list,tuple)) or t=="deque":
        for v in o: walk(v,seen,h)
    elif isinstance(o,(set,frozenset)):
        for v in sorted(map(repr,o)): h.update(re.sub(r"0x[0-9a-f]+","",v).encode())
    elif callable(o) or isinstance(o,types.ModuleType): h.update(b"fn")
    elif t=="Random": h.update(repr(o.getstate()).encode())
    elif t=="Generator": h.update(repr(o.bit_generator.state).encode())
    elif t=="ndarray": h.update(o.tobytes())
    elif hasattr(o,"__dict__"): walk(vars(o),seen,h)
    elif hasattr(o,"__slots__"):
        for s in o.__slots__: walk(getattr(o,s,None),seen,h)
    else: h.update(re.sub(r"0x[0-9a-f]+","",repr(o)).encode())
SKIP={"chart","_painter","_subscribers","_listeners"}
sys.setrecursionlimit(200000)
t0=time.time()
for i in range(n):
    look(i); w.tick()
    if ck and w.clock.tick==ck:
        if mode!="none": VC.coast_view(w)
        f=str(pathlib.Path(sys.argv[0]).parent/f"{name}-{mode}-{ck}-{start.replace(':','')}.ck")
        R.write_checkpoint(w,f); _,w=R.read_checkpoint(f); d=Driver(w)
sv=w.save()
b=hashlib.sha256(json.dumps(sv,sort_keys=True,default=str).encode()).hexdigest()[:12]
# deep state of the pickled-and-read world, attribute by attribute
import io
c=R._Unpickler(io.BytesIO(R.checkpoint_bytes(w))).load()
parts={}
for k,v in sorted(c.__dict__.items()):
    if k in SKIP: continue
    h=hashlib.sha256(); walk(v,{},h); parts[k]=h.hexdigest()[:10]
json.dump(parts,open(str(pathlib.Path(sys.argv[0]).parent/f"{name}-{mode}-{ck}-{start.replace(':','')}.parts"),"w"))
allh=hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:12]
print(name,start,mode,"ck",ck,"tick",w.clock.tick,"lines",len(w.log),"log",w.log.digest()[:12],"save",b,"deep",allh,"most ships",look.most,"pics",Canvas.n,repr(pt.last_fault),"%.0fs"%(time.time()-t0),flush=True)
