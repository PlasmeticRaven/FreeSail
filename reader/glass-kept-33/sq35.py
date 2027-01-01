# sq35.py TREE SEEDS : truth 7-155's crewed half at each seed, every ten minutes to three hours: cables off station, state
import sys,os,json; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from tests.test_known_truths import _off_station_m,SQUADRON
from freesail import units
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
for seed in map(int,sys.argv[2].split(',')):
    sf=load_scenario(SQUADRON); w=make_scenario_world(sf,seed=seed); begin(w,sf); sq=w.squadrons.find('the Channel squadron'); row=[]
    for k in range(1,19):
        w.run(600); o=_off_station_m(w,sq); row.append({m:round(d/units.CABLE,2) for m,d in o.items()})
        if k==12:
            st={m:(w.vessels.get(m).crew.captain.state if w.vessels.get(m).crew else 'far') for m in sq.others()}
    print(json.dumps(dict(tree=t,seed=seed,at7200=row[11],states=st,worst=max(row[11].values()),hist=[max(r.values()) for r in row])),flush=True)
