import sys,os,json; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from tests.test_known_truths import _off_station_m,SQUADRON
from freesail import units
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
sf=load_scenario(SQUADRON); w=make_scenario_world(sf,seed=3); begin(w,sf); sq=w.squadrons.find('the Channel squadron'); w.run(7800)
for k in range(12):
    w.run(300); print(w.clock.tick,{m:round(d/units.CABLE,2) for m,d in _off_station_m(w,sq).items()},{m:(round(w.vessels.get(m).heading_deg) if hasattr(w.vessels.get(m),'heading_deg') else '',) for m in sq.members})
for m in sq.members:
    print('##',m); [print(e.tick,e.kind,str(e.actor)[:30],e.text[:150]) for e in w.vessels.get(m).crew.log if 8400<e.tick<10200 and not e.kind.startswith(('lookout','evolution'))][:1]
    print('\n'.join(f'{e.tick} {e.kind} {e.text[:150]}' for e in list(w.vessels.get(m).crew.log) if 8400<e.tick<10200 and e.kind in('helm.set','order.accepted','signal.hoisted','signal.seen','captain.plan','captain.state','sail.set','sail.furled'))[:1800])
