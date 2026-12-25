"""One refused passage timed: wall and processor, and the calls under it (cwd = tree). t17.py [prof]"""
import sys,os,time; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
import yaml, standoff_far as F, freesail.world.captains as C, cProfile, pstats
from freesail.world.ships import vessel_from_spec
from freesail.world.geo import Position
R=yaml.safe_load(open("data/charts/manifest.yaml")); R=R.get("regions") or R
w=F.world("channel-west",R["channel-west"]["bounds"],270.0,14.0)
def ask(la,lo,z):
    at=Position(la,lo); w.vessels.vessels=[]; w.clock.tick=0
    v=vessel_from_spec(w,{"description":"merchant brig","name":"Hope","nation":"britain","position":at,"goal":"bound for "+C.plain_position(at),"intent":"bound for "+C.plain_position(at)},1); w.vessels.add(v)
    v.brain.set_intent(f"bound for {z}"); t,c=time.time(),time.process_time(); r=v.brain._plan(); return round(time.time()-t,2),round(time.process_time()-c,2),bool(r)
for k in range(2):
    for q in ((50.4,-5.6,"Plymouth"),(50.4,-5.6,"Dartmouth"),(48.15,-4.9,"Morlaix"),(50.4,-5.6,"Falmouth")): print(k,q,ask(*q),flush=True)
if len(sys.argv)>1:
    pr=cProfile.Profile(); pr.enable(); ask(50.4,-5.6,"Plymouth"); pr.disable(); pstats.Stats(pr).sort_stats("tottime").print_stats(12)
