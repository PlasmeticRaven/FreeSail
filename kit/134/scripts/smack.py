import sys; sys.path.insert(0,"."); sys.path.insert(0,"tests")
import test_known_truths as T
from freesail.world.ships import vessel_from_spec
from freesail.world.geo import bearing_and_distance
import freesail.world.captains as C
far=T._gerrans_world(ship="data/ships/frigate-36.yaml",lat=49.85,lon=-5.2); far.vessels.serial+=1
v=vessel_from_spec(far,{"description":"smack","name":"Brothers","nation":"britain","position":{"lat_deg":50.195,"lon_deg":-4.945},"goal":"bound for Falmouth","intent":"fish on the seine ground in Gerrans Bay for 2 hours from Falmouth"},far.vessels.serial)
far.vessels.add(v)
p=far.dealings.ports["falmouth"] if hasattr(far,"dealings") and far.dealings else far.ports.ports["falmouth"]
import os
H=float(os.environ.get("H","12")); last=None
for k in range(int(H*60)):
    far.run(60); b=v.brain
    now=(b.intent.kind,b.state,v.state,len(v.plan),str(v.plan[0])[:60] if v.plan else None,{q:str(x)[:200] for q,x in b._business.items() if "way" in q or "stand" in q})
    if str(now)!=last: print(far.clock.tick,C.plain_position(v.position),"off anch nm %.1f"%(bearing_and_distance(v.position,p.anchorage.position)[1]/1852),"coast %.1f"%(far.chart.coast_distance(v.position)[0]/1852),"depth",far.chart.depth_at(v.position),*now,flush=True); last=str(now)
    if v.done: break
print("done",v.done,v.fishing.catch.landed); print([str(q)[:90] for q in v.plan]); print(*v.story[-12:],sep="\n")
