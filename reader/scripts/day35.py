"""A shipped day: every ship's place each minute and every hull's log, digested; and how often a captain's port track was asked for"""
import sys,json,hashlib,time
from pathlib import Path
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world import captains as C
name,hours=sys.argv[1],float(sys.argv[2]); t=time.time(); sf=load_scenario(f"data/scenarios/{name}.yaml"); w=make_scenario_world(sf); begin(w,sf)
asked={}; real=C.Planner._port_track
def pt(self,port,which): asked[(port.id,which)]=asked.get((port.id,which),0)+1; return real(self,port,which)
C.Planner._port_track=pt
out=[]; done=0
for m in range(int(hours*60)):
    if time.time()-t>float(sys.argv[3]): break
    w.run(60); done=m+1
    v=[(s.id,s.name,round(s.position.lat_deg,9),round(s.position.lon_deg,9),repr(getattr(s,"heading_deg",None)),repr(getattr(s,"speed_kn",None))) for s in w.vessels.vessels if s.position is not None]
    out.append((w.clock.tick,v))
Path(sys.argv[4]).write_text("\n".join(json.dumps(x) for x in out))
logs={h:hu.log.digest() for h,hu in w.hulls.items()}
marks={k:sum(e.kind==k for hu in w.hulls.values() for e in hu.log.all()) for k in ("ship.under_way","anchor.let_go","ship.aground","captain.plan")}
print(json.dumps({"day":name,"minutes":done,"track":hashlib.sha256(json.dumps(out).encode()).hexdigest()[:16],"logs":hashlib.sha256(json.dumps(logs,sort_keys=True).encode()).hexdigest()[:16],"hulls":len(logs),"ships":len(out[-1][1]),"asked":{f"{a}/{b}":n for (a,b),n in asked.items()},"marks":marks,"s":round(time.time()-t)}))
