# br35.py TREE : 32 frigates bound in to Brest under their own captain
import sys,os,json; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.world.scenarios import *
from freesail.core.world import Scenario
from freesail.world.geo import bearing_and_distance
import inspect
from freesail.api.session import make_world
R={}
for h in (0,3,6,9,12,15,18,21):
    for nm,wd in (('S',180),('SW',225),('W',270),('NW',315)):
        sc=Scenario(start_time=datetime(1805,6,14,h,0),wind_from_deg=float(wd),wind_speed_kn=15.0,gustiness=0.0,variability=0.0,ship_heading_deg=60.0,ship_speed_kn=5.0,position={'lat_deg':48+15.8/60,'lon_deg':-(4+51/60)},chart='atlantic-east',ports=['brest'])
        w=make_world(7,'data/ships/frigate-36.yaml',sc); w.submit('set plain sail'); 
        w.captain.set_intent('bound for Brest')
        end='at sea'; fx=0
        for k in range(210):
            w.run(60)
            a=[e for e in w.log if e.kind in('ship.aground','ship.anchored')]
            if a: end=a[0].kind[5:]; break
        fx=sum(e.kind in('reckoning.fix','fix.taken') or 'fix' in e.kind for e in w.log); R[f'{h:02d}{nm}']=(end,w.clock.tick,fx); print(t,h,nm,end,w.clock.tick,fx,flush=True)
import collections; print(t,collections.Counter(v[0] for v in R.values())); json.dump(R,open(f'{S}/out38/br-{t}.json','w'))
