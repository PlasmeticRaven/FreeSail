import sys,os,time; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
import yaml, standoff_far as F, freesail.world.captains as C, freesail.world.brains as B, cProfile, pstats
from freesail.world.ships import vessel_from_spec
R=yaml.safe_load(open("data/charts/manifest.yaml")); R=R.get("regions") or R
w=F.world("channel-west",R["channel-west"]["bounds"],270.0,14.0); P={p.name:p for p in w.dealings.ports.values()}
def mk(a):
    at=P[a].outer_road.position; w.vessels.vessels=[]
    v=vessel_from_spec(w,{"description":"merchant brig","name":"Hope","nation":"britain","position":at,"goal":"bound for "+C.plain_position(at),"intent":"bound for "+C.plain_position(at)},1); w.vessels.add(v); return v
for a,z in (("Falmouth","Torbay"),("Dartmouth","Brest"),("Plymouth","Torbay")):
    v=mk(a); v.brain.set_intent(f"bound for {z}"); n=[0]; pr=cProfile.Profile(); t=time.time(); pr.enable(); v.brain._plan(); pr.disable(); print(a,z,"%.2f s"%(time.time()-t),[str(q[2]) if len(q)>2 else q[0] for q in v.plan])
    if a=="Falmouth": pstats.Stats(pr).sort_stats("cumtime").print_stats(16)
