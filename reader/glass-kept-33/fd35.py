import sys,os,json; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from tests.test_captain_trials import trial
w=trial('trial-trade-thick'); json.dump([[e.tick,e.kind,str(e.actor),e.text] for e in w.log],open(f'{S}/out35/thick-{t}.json','w'))
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
sf=load_scenario('data/scenarios/merchant-intent.yaml'); w=make_scenario_world(sf); begin(w,sf); w.run(7*3600); json.dump([[e.tick,e.kind,str(e.actor),e.text] for e in w.log],open(f'{S}/out35/sch-{t}.json','w'))
