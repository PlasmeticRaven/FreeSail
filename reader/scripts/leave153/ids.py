import sys,os; sys.path.insert(0,os.getcwd())
from tests.test_between_hulls import hove_to_world
w=hove_to_world()
for i,(d,n) in enumerate((('merchant brig','X'),('brig-sloop','Y'),('frigate','Z'),('cutter','C'))):
    w.world_order(f'ship: a {d} "{n}" of Britain at 49 {30+i*0.2:.1f} N 5 29 W, bound for Falmouth'); w.world_order(f'ship "{n}": intent bound for Falmouth')
w.crewed_settings={'stationed':'always','cap':6}; w.run(61)
print('ours',[(p.id,p.name,p.role) for p in w.people.people][:4])
for v in w.vessels.vessels:
    if v.crew: print(v.name,v.crew.shape,[(p.id,p.name,p.role) for p in v.crew.people.people][:4])
