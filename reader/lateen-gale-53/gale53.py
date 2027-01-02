# gale53.py TREE SHIP ACTOR(player|captain) OFF [SEED]: a gale rising from 15 to 45 knots in two and a half hours, held one, down again in two
import sys,os,math,json; S='SCRATCH'; t,ship,actor,off=sys.argv[1:5]; seed=int(sys.argv[5]) if len(sys.argv)>5 else 7; off=int(off); os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail import units
from freesail.api.session import make_world; from freesail.core.world import Scenario
pos={"lat_deg":40.5,"lon_deg":4.5}
kw=dict(start_time=datetime(1805,6,12,6,0),wind_from_deg=0.0,wind_speed_kn=15.0,gustiness=0.3,variability=0.3,position=pos)
if actor=='captain': kw.update(nation='spain',intent='bound for 38 00 N 4 30 E' if off>100 else 'bound for 40 30 N 9 00 E')
w=make_world(seed,f'data/ships/{ship}.yaml',Scenario(**kw)); V=print
n0=0
if actor=='player': w.submit('set plain sail'); w.submit(f'steer {off:03d}'); w.run(900); w.submit('trim sails'); w.run(600)
else: w.run(1500)
at=w.clock.tick
def kn(s):
    s-=at
    if s<9000: return 15+30*s/9000
    if s<12600: return 45
    if s<19800: return 45-30*(s-12600)/7200
    return 15
plan=[(22,'shorten sail'),(28,'shorten sail'),(33,'shorten sail'),(37,'shorten sail'),(41,'shorten sail'),(44,'shorten sail')]; down=[(24,'set plain sail'),(18,'set plain sail')]
ast=bare=0; lo=99; mx=0; rep=[]; orders=[]
def sails(): return ','.join(s.id.replace('_lateen','').replace('lateen','L') + (f'r{s.reefs}' if s.reefs else '') for s in w.ship.sails.values() if s.is_set)
seg={}
for s in range(21600):
    k=kn(w.clock.tick); w.wind.follow(0.0,units.knots_to_ms(k)); w.run(1); d=w.ship.dyn; u=units.ms_to_knots(d.u)
    ph='rise' if s<9000 else 'top' if s<12600 else 'fall' if s<19800 else 'end'; g=seg.setdefault(ph,dict(ast=0,bare=0,lo=99,hi=-9,sum=0,n=0,heel=0)); g['ast']+=u<-0.1; g['bare']+=not any(x.is_set for x in w.ship.sails.values()); g['lo']=min(g['lo'],u); g['hi']=max(g['hi'],u); g['sum']+=u; g['n']+=1; g['heel']=max(g['heel'],abs(math.degrees(d.heel)))
    if actor=='player':
        if s<9000 and plan and k>=plan[0][0]: o=plan.pop(0)[1]; r=w.submit(o); orders.append(f'{s//60}m {k:.0f}kn {o}: {r.text[:230]}')
        if s>12600 and down and k<=down[0][0]: o=down.pop(0)[1]; r=w.submit(o); orders.append(f'{s//60}m {k:.0f}kn {o}: {r.text[:230]}')
    if s%1200==0: rep.append(f'{s//60}m {k:.0f}kn u{u:.1f} heel{math.degrees(d.heel):.0f} hd{math.degrees(d.heading)%360:.0f} [{sails()}]')
K=('ship.aback','ship.missed_stays','sail.split','spar','evolution.failed','ship.capsized','order.rejected','sail.blown')
from collections import Counter
c=Counter(e.kind for e in w.log if e.tick>=at)
print('##',t,ship,actor,off,seed,w.log.digest()[:12],{p:dict(ast=g['ast'],bare=g['bare'],lo=round(g['lo'],1),mean=round(g['sum']/g['n'],1),heel=round(g['heel'])) for p,g in seg.items()},{x:n for x,n in c.items() if any(q in x for q in('aback','split','blown','carried','failed','rejected','stays','hove','scud','damage','strain'))})
if '-v' in sys.argv:
    print('\n'.join(rep)); print('\n'.join(orders))
    if actor=='captain': print('\n'.join(f'  {(e.tick-at)//60}m {e.text[:170]}' for e in w.log if e.tick>=at and ('By the captain' in e.text or 'standing order' in e.text or e.kind=='captain.state') and any(q in e.text for q in('sail','lateen','reef','scud','heav','state','a-try','taking in','shorten'))))
