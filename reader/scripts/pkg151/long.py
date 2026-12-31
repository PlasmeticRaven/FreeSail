import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,'tools')
from checkpoint_names import scenario_world
from pathlib import Path
for sc,h in [x.split(':') for x in sys.argv[1:]]:
    w=scenario_world(Path(f'data/scenarios/{sc}.yaml'),1)
    for k in range(int(h)): w.run(3600)
    P=w.registry.persons(); dead=[(p.name,p.role,p.hull,p.where,p.port) for k,x in w.registry.by_home.items() if k not in w.hulls for p in x]
    print(sc,h,'h | digest',w.log.digest()[:12],'| persons',len(P),'| of ships gone',len(dead),dead[:4],flush=True)
