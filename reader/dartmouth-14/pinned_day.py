import sys,json,importlib,os,time
which=sys.argv[1]; out=sys.argv[2]
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
import freesail; assert freesail.__file__.startswith(os.getcwd()),freesail.__file__
t0=time.time()
mod,f=which.split(":")
m=importlib.import_module(mod)
fx=getattr(m,f); fn=getattr(fx,"__wrapped__",None) or getattr(fx,"__pytest_wrapped__",None) or fx
fn=getattr(fn,"obj",fn)
r=fn()
world=r if hasattr(r,"log") else next(x for x in (r if isinstance(r,tuple) else r.values()) if hasattr(x,"log"))
log=world.log
rows=[(e.tick,e.kind,str(e.actor),e.text,json.dumps(e.data,default=str,sort_keys=True)) for e in log]
p=world.position
json.dump(dict(digest=log.digest()[:16],lines=len(log),end=[p.lat_deg,p.lon_deg],heading=None,
 aground=[(a,d) for a,b,c,d,_ in rows if "ground" in b],rows=rows),open(out,"w"),default=str)
print(which,log.digest()[:16],len(log),p,round(time.time()-t0),flush=True)
