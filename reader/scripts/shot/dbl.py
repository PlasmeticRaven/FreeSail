# double shot by typed orders: a frigate and an enemy frigate held abeam at a range, ten minutes, her guns silent. dbl.py <metres> <charge words> <seed>
import sys,os,re; sys.path.insert(0,os.getcwd())
import math
from collections import Counter
from freesail.api.session import make_world
from freesail.core.world import Scenario
from datetime import datetime
from tests.test_brains import FRIGATE
from freesail.world import crews
from freesail.world.geo import destination
from freesail.world.ships import vessel_from_spec
R,words,seed=float(sys.argv[1]),sys.argv[2],int(sys.argv[3])
w=make_world(seed,FRIGATE,Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=8.0,gustiness=0.0,variability=0.0,position={'lat_deg':49.5,'lon_deg':-5.5},region='channel-west',ports=['falmouth'],nation='britain'))
w.submit('beat to quarters'); w.run(120)
def at(): return destination(w.position,math.degrees(float(w.ship.heading))+90.0,R)
w.vessels.serial+=1; v=vessel_from_spec(w,{'description':'frigate','name':'Medusa','nation':'france','position':at(),'goal':'bound for 48 15 N 4 50 W','intent':'bound for 48 15 N 4 50 W'},w.vessels.serial); v.plan=[('lie_to',math.inf)]; v.sail_state='lying to'; w.vessels.add(v); e=crews.promote(w,v); e.captain.seated=True
w.submit(words); w.submit('cast loose the guns')
for k in range(150):
    v.position=at(); e._position=v.position; e.ship.dyn.heading=float(w.ship.heading); w.run(1)
q=[w.submit(t) for t in(words,'engage her to starboard','aim at the hull','fire as they bear')]
if seed==1: print([' '.join(x.text.split())[:90] for x in q])
D=lambda: e.ship.extra.get('damage')
for k in range(600):
    v.position=at(); 
    try: e._position=v.position; e.ship.dyn.heading=float(w.ship.heading)
    except Exception: pass
    if v.struck: break
    w.run(1)
b=w.ship.extra['battery']; d=D(); hurt=[s for s in e.ship.extra['crew'].sailors if s.hurt]
mn=[x for x in w.log if x.kind=='action.fired']
print(os.path.basename(os.getcwd()),int(R),words,'seed',seed,'rounds',b.rounds_fired,'struck her',sum((x.data or {}).get('struck',0) for x in mn),'hits',d and d.hits,'holes',d and len(d.holes),'hurt',d and d.killed+d.wounded,'guns out',sum(g.dismounted for g in e.ship.guns.values()),'spars',sum(s.wrecked for s in e.ship.spars.values()),'ended',k,'|',Counter(kk for x in mn for kk in('short','over','wide') for _ in range((x.data or {}).get(kk,0))))
if seed==1: print('   ',[x.text[:170] for x in mn[:2]]); print('   ',[x.text for x in w.log if 'double' in x.text.lower() or 'two round' in x.text][:3])
