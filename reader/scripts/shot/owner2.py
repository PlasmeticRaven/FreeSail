import sys,os,math; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.world.geo import bearing_and_distance
from freesail.combat import hits as H
from collections import Counter
# the first action, its own seed: a player who closes by `chase`, lies broadside to her inside his range, and fights both sides. owner2.py <charge> <metres> <hours>
ch,R,hrs=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); L=[]; real=H.hit_man
def hm(ship,s,killed,rng,tick,how=''): L.append((ship.name,bool(killed))); return real(ship,s,killed,rng,tick,how)
H.hit_man=hm
sf=load_scenario('data/scenarios/first-action.yaml'); w=make_scenario_world(sf,seed=7); begin(w,sf); v=w.vessels.find('Renard'); w.run(420)
for o in ('beat to quarters','clear for action','cast loose the guns',f'load with {ch} shot','aim at the hull','fire as they bear','give chase to the cutter'): w.submit(o)
w.run(240); print(w.submit('engage the cutter on both sides').text[:150]); print('   ',w.submit(f'load with {ch} shot').text[:120]); end=None; near=0
for k in range(int(hrs*60)):
    w.run(60)
    if v.struck or w.ship.extra.get('struck') or v.done: end=w.clock.tick; break
    b,d=bearing_and_distance(w.position,v.position); near+=d<R
    if d>R: 
        if k%2==0: w.submit('give chase to the cutter')
    else:
        h=math.degrees(w.ship.dyn.heading); a=min(((b+90)%360,(b-90)%360),key=lambda c:abs((c-v.heading_deg+180)%360-180)); w.submit(f'steer {a:.0f}')
    if k%10==9: w.submit('engage the cutter on both sides')
bb=w.ship.extra['battery']; eb=v.crew and v.crew.ship.extra['battery']
print('OWN',os.path.basename(os.getcwd()),ch,R,'end',end,w.clock.ship_time.strftime('%H:%M'),'she struck',v.struck,'we struck',bool(w.ship.extra.get('struck')),'hurt',dict(Counter(L)),'rounds',bb.rounds_fired,eb and eb.rounds_fired,'minutes inside',near)
print('   double lines:',[e.text[:130] for e in w.log if 'double' in e.text][1:5]); print('   shrouds:',[e.text[:160] for e in w.log if 'lower shrouds went' in e.text][:3],'braces',sum('brace' in e.text and 'shot away' in e.text for e in w.log)); 
if v.struck: print('   ',w.submit('take possession of her').text[:160])
print('   last:',[e.text[:110] for e in w.log][-4:])
