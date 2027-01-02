# hails.py TREE: truth 7-621's day out of Falmouth, the captain below: every line of the lookout's of a sail, where she is, and the sails that are in truth within seven miles each half hour
import sys,os; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import tests.test_known_truths as T
from freesail.world.geo import bearing_and_distance as bd
w=T._harbour_game("data/scenarios/dispatches-falmouth.yaml"); T._said(w,"go below"); T0=w.clock.tick
for k in range(10):
    w.run(1800); V=[(v.name,round(bd(w.position,v.position)[1]/1852,1)) for v in w.vessels.vessels if v.position is not None] if hasattr(w.vessels,'vessels') else []
    print('  ',w.clock.tick,'%.3f %.3f kn %.1f'%(w.position.lat_deg,w.position.lon_deg,w.ship.dyn.u*1.944),'within 12:',sorted([x for x in V if x[1]<12],key=lambda x:x[1]))
K=[e for e in w.log if e.kind in('lookout.sighting','lookout.sail_lost','lookout.made_out') ]
for e in K: print('  L',e.tick,e.kind[8:],e.data.get('id'),e.text[:140])
for lim in(9000,10800,18000): print(t,lim,'minutes of hails',len({e.tick for e in K if e.kind=='lookout.sighting' and str(e.data.get('id','')).startswith('sail:') and e.tick-T0<=lim}))
