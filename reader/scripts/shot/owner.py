import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.world.geo import bearing_and_distance
from freesail.combat import hits as H
# the first action, its own seed, a player at the captain's station. owner.py <how> <hours>
how,hrs=sys.argv[1],float(sys.argv[2]); L=[]; real=H.hit_man
def hm(ship,s,killed,rng,tick,how=''): L.append((ship.name,bool(killed))); return real(ship,s,killed,rng,tick,how)
H.hit_man=hm
sf=load_scenario('data/scenarios/first-action.yaml'); w=make_scenario_world(sf,seed=sf.seed if hasattr(sf,'seed') else 7); begin(w,sf); v=w.vessels.find('Renard'); log=[]
def q(o,show=True):
    e=w.submit(o); 
    if show: print(f'   [{w.clock.tick}] > {o} -> {e.text[:170]}')
    return e
w.run(420); d=lambda: bearing_and_distance(w.position,v.position)[1]
for o in ('beat to quarters','clear for action','cast loose the guns','load with double shot' if how=='double' else 'load with round shot','aim at the hull','fire as they bear','give chase to the cutter'): q(o)
end=None; boarded=False
for k in range(int(hrs*30)):
    w.run(120)
    if v.struck or w.ship.extra.get('struck') or v.done: end=w.clock.tick; break
    r=d()
    if how=='board':
        if r<900 and k%4==0: e=q('lay her aboard: the cutter',k<30)
        elif k%3==0: q('give chase to the cutter',k<6)
    else:
        if r>150 and k%2==0: q('give chase to the cutter',k<8)
        if k%3==0: q('engage the cutter',k<8)
b=w.ship.extra['battery']; eb=v.crew and v.crew.ship.extra['battery']
from collections import Counter
print(os.path.basename(os.getcwd()),how,'END',end,w.clock.ship_time.strftime('%H:%M'),'she struck',v.struck,'we',bool(w.ship.extra.get('struck')),'hurt',Counter(L),'rounds',b.rounds_fired,eb and eb.rounds_fired,'range m',round(d()))
for e in w.log:
    if e.kind.startswith(('board','action.enemy','prize','action.strike','person.killed')) or 'shrouds' in e.text or 'double' in e.text: print('     ',e.tick,e.kind,e.text[:190])
if v.struck: [q(x) for x in ('take possession of her',)]
