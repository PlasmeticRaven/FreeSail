import sys,os,time; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.getcwd()+"/tests")
import freesail; assert freesail.__file__.startswith(os.getcwd())
import test_known_truths as T
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf=load_scenario(T.GATE_5A_DAY); sf.scenario.position=dict(T.OFF_FALMOUTH); sf.scenario.latitude_deg=T.OFF_FALMOUTH["lat_deg"]; sf.scenario.region=T.CHART_REGION
w=make_scenario_world(sf); begin(w,sf); T.run(w,1000); out=[]
for _ in range(3):
    t=time.perf_counter(); c=time.process_time(); w.run(1000); out.append((round(1000/(time.perf_counter()-t)),round(1000/(time.process_time()-c))))
print(os.path.basename(os.getcwd()),max(o[0] for o in out),out,w.log.digest()[:12],flush=True)
