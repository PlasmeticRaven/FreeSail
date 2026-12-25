"""dispatches-falmouth, three hours, no sea, at a seed: who takes the ground. python3 seeds.py ROOT TAG SCEN HOURS SEED"""
import sys,os; root,tag,name,H,seed=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5]); sys.path.insert(0,root); os.chdir(root)
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.world.geo import bearing_and_distance as bd
sf=load_scenario(f"data/scenarios/{name}.yaml"); w=make_scenario_world(sf,seed=seed); begin(w,sf)
R=w.chart.features["black-rock-falmouth"].position; near=9e9; g=None; others={}
for k in range(int(H*60)):
    w.run(60); near=min(near,bd(w.position,R)[1])
    if g is None:
        e=[e for e in list(w.log)[-80:] if e.kind=="ship.aground"]
        if e: g=e[-1]
    for v in w.vessels.vessels:
        a=getattr(v,"aground",None) or (getattr(v,"ship",None) is not None and getattr(v.ship,"aground",None))
        if a and v.id not in others: others[v.id]=(w.clock.tick,getattr(v,"name",""),round(v.position.lat_deg,4),round(v.position.lon_deg,4))
print(tag,name,"seed",seed,"|",("ASHORE at %d: %s"%(g.tick,g.text[:75]) if g else "safe"),"| %.4f %.4f"%(w.position.lat_deg,w.position.lon_deg),"rock %d m"%near,"| others",others,"|",w.log.digest()[:16],flush=True)
