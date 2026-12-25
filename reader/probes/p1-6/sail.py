"""usage: sail.py SCENARIO TICKS MODE OUT ; modes none|page|gl ; optional CK tick"""
import sys, json, hashlib, pathlib, time, pickle
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.core import replay as R
name,n,mode,out=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]
ck=int(sys.argv[5]) if len(sys.argv)>5 else 0
sf=load_scenario(pathlib.Path("data/scenarios")/f"{name}.yaml")
w=make_scenario_world(sf); w.__dict__["sail_salt"]="ab"*16; begin(w,sf)
from freesail.ui.server import Driver
d=Driver(w)
def look(i):
    if mode=="none": return
    if mode in("page","gl") and i%20==0:
        s=d.snapshot(); json.dumps(s)
        try:
            from freesail.api import viewer_ships as VS, viewer_coast as VC
        except ImportError: return
        for x in s["ships"]:
            g=VS.graph_of(w,x["key"]); json.dumps(g)
        if i%200==0:
            c=VC.coast_view(w); json.dumps(c)
seen=0;t0=time.time()
for i in range(n):
    look(i); w.tick()
    if ck and w.clock.tick==ck:
        from freesail.api import viewer_coast as VC
        if mode!="none": VC.coast_view(w)
        R.write_checkpoint(w,out+".ck"); h,w=R.read_checkpoint(out+".ck"); d=Driver(w)
look(0)
sv=w.save(); 
if mode!="none": seen=len(d.snapshot().get("ships",[]))
json.dump(sv,open(out,"w"),sort_keys=True,default=str)
b=json.dumps(sv,sort_keys=True,default=str)
print(name,mode,"ck" if ck else "",w.clock.tick,len(w.log),"log",w.log.digest()[:16],"save",hashlib.sha256(b.encode()).hexdigest()[:16],"ships",seen,"pos",w.position and (round(w.position.lat_deg,9),round(w.position.lon_deg,9)),"%.0fs"%(time.time()-t0),flush=True)
