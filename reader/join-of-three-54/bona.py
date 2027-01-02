# bona.py TREE SEED CALL(1|0): Bona as the truth has her, and twelve hours on her anchor after
import sys,os,math; S='SCRATCH'; t,seed,call=sys.argv[1],int(sys.argv[2]),sys.argv[3]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import inspect,re,tests.test_known_truths as T
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.world.geo import bearing_and_distance; from freesail import units
src=inspect.getsource(T)
sf=load_scenario('data/scenarios/bona.yaml')
w=make_scenario_world(sf,seed=seed); begin(w,sf); road=w.chart.feature('fort-genois-anchorage').position
w.run(170000)
while bearing_and_distance(w.position,road)[1]>1.28*1852 and w.clock.tick<240000: w.run(60)
c=w.clock.tick
if call=='1': w.submit('call all hands')
for _ in range(20):
    w.run(600)
    if any(e.kind in('ship.anchored','ship.aground') and e.tick>c for e in w.log): break
a=[(e.tick-c,e.kind,e.text[:120]) for e in w.log if e.kind in('ship.anchored','ship.aground','ship.brought_up') and e.tick>c]
print(t,seed,call,'called',c,a,'off road %.2f nm'%(bearing_and_distance(w.position,road)[1]/1852),flush=True)
w.run(12*3600); print('   twelve hours on:',[(e.tick-c,e.kind,e.text[:110]) for e in w.log if e.kind in('ship.aground','ship.brought_up','ship.dragging','anchor.dragging','ground.master') and e.tick>c],'at anchor',w.at_anchor,w.position,flush=True)
