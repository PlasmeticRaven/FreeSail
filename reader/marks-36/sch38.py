import sys,os,json; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
sf=load_scenario('data/scenarios/merchant-intent.yaml'); w=make_scenario_world(sf); begin(w,sf); w.run(110000); tr=[]
while w.clock.tick<114000:
    w.run(60); p=w.position; tr.append((w.clock.tick,round(p.lat_deg,5),round(p.lon_deg,5),round((w.chart.depth_at(p) or -9),1)))
json.dump([[[e.tick,e.kind,str(e.actor),e.text] for e in w.log if e.tick>100000],tr,len(w.log)],open(f'{S}/out38/sch-{t}.json','w'))
