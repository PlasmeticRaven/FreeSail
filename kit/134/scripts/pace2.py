import sys,os,cProfile,pstats,json; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.getcwd()+"/tests")
import test_known_truths as T
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf=load_scenario(T.GATE_5A_DAY); sf.scenario.position=dict(T.OFF_FALMOUTH); sf.scenario.latitude_deg=T.OFF_FALMOUTH["lat_deg"]; sf.scenario.region=T.CHART_REGION
w=make_scenario_world(sf); begin(w,sf); T.run(w,1000)
p=cProfile.Profile(); p.enable(); w.run(3000); p.disable(); s=pstats.Stats(p)
d={f"{k[0].split('/freesail/')[-1]}:{k[2]}":0 for k in s.stats}
for k,v in s.stats.items(): d[f"{k[0].split('/freesail/')[-1]}:{k[2]}"]+=v[1]
json.dump(d,open(sys.argv[1],"w")); print(os.path.basename(os.getcwd()),s.total_calls)
