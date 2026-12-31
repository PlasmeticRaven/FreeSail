import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,'tools')
from checkpoint_names import scenario_world
from pathlib import Path
from freesail.world import orders as WO
for sc in ('captive','first-action'):
    w=scenario_world(Path(f'data/scenarios/{sc}.yaml'),60)
    if sc=='first-action':
        for o in('beat to quarters','cast loose the guns','fire as they bear'): w.submit(o)
        w.run(660); w.submit('strike the colours'); w.run(1500)
    print(sc,'| players hull',getattr(w.players,'id',None),'| held:',WO.held_stations_everywhere(w)); print('   ',w.submit('where am I').text[:150])
    for h in w.hulls.values():
        c=h.people.captain; r=w.world_order(f'say as {c.name}: Good day.','the test'); print('   say as',c.name,'of',h.id,'->',r.text[:170])
