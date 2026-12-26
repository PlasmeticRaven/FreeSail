# the first action at a seed: who is hurt when, when she strikes, and how it ends if run on. first.py <seed> <hours>
import sys,os; sys.path.insert(0,os.getcwd())
from collections import Counter
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.combat import hits as H
seed,hrs=int(sys.argv[1]),float(sys.argv[2]); L=[]
real=H.hit_man
def hm(ship,s,killed,rng,tick,how=''): L.append((tick,ship.name,s.name,s.post or str(s.station).split('.')[-1],'killed' if killed else 'wounded')); return real(ship,s,killed,rng,tick,how)
H.hit_man=hm
from freesail.combat import small_arms as SA
sf=load_scenario('data/scenarios/first-action.yaml' if os.path.exists('data/scenarios/first-action.yaml') else 'first-action'); w=make_scenario_world(sf,seed=seed); begin(w,sf); v=w.vessels.find('Renard'); st=None; t0=w.clock.tick; first=None
import math
for k in range(int(hrs*60)):
    w.run(60)
    if first is None and L: first=L[0][0]
    if st is None and (v.struck or getattr(w.ship,'extra',{}).get('struck')): st=w.clock.tick; break
    if v.done: break
b=w.ship.extra['battery']; eb=v.crew and v.crew.ship.extra['battery']
fire=[e for e in w.log if e.kind in('guns.fired','guns.fire')]; 
print(os.path.basename(os.getcwd()),'seed',seed,'struck',st,'at',w.clock.ship_time.strftime('%d %H:%M'),'our rounds',b.rounds_fired,'theirs',eb and eb.rounds_fired,'hurt',Counter((x[1],x[4]) for x in L),'done',v.done,'state',v.brain and v.brain.state, 'dist nm',round(__import__('freesail.world.geo',fromlist=['x']).bearing_and_distance(w.position,v.position)[1]/1852,2))
for x in L[:12]: print('   ',x)
print('  last lines:',[(e.tick,e.kind,e.text[:110]) for e in w.log if e.severity!='routine'][-5:])
import json
def rnd(log,who): 
    c={}
    for e in log:
        if e.kind.startswith('guns.') and 'rounds' in (e.data or {}): pass
        if e.kind in('guns.fired','guns.minute','guns.volley'): c[e.tick//1800]=c.get(e.tick//1800,0)+int((e.data or {}).get('fired',(e.data or {}).get('guns',1)))
    return c
from collections import Counter as C
print('  kinds',C(e.kind for e in w.log if e.kind.split('.')[0] in('guns','action')))
print('  our fire by half hours',rnd(w.log,0),'theirs',rnd(v.crew.log,1) if v.crew else None)
for e in w.log:
    if e.kind in('captain.state','action.enemy_struck','guns.magazine_empty','guns.powder_out','action.over') or 'break' in e.text[:90]: print('   s',e.tick,e.text[:130])
print('   mag',{str(k):n for k,n in __import__('freesail.ship.parts',fromlist=['m']).magazine(w.ship).level.items()},dict(__import__('freesail.ship.parts',fromlist=['m']).magazine(w.ship).fired))
