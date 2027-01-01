import os,sys; exec(open(os.environ['S']+'/b2s/lib.py').read())
from tests.test_captain import scenario_world
w=scenario_world('data/scenarios/first-action.yaml'); w.run(61); c=w.vessels.find('Renard').crew
while c.captain.state!='engaging': w.run(60)
t=w.clock.tick; c.water.start_seam(40.0,'a seam started below the wale'); seen=None; w.run(900)
for i in range(300):
    w.run(10); r=c.ship.extra['evolutions']; x=[(k.evo.id,'waits' if k.waiting else 'on',getattr(k,'why','') or '') for k in r.instances]; p=[k for k in x if k[0]=='plug_shot_hole']
    if p!=seen: print(w.clock.tick-t,p,[k[:2] for k in x if k[0]!='plug_shot_hole'][:8]); seen=p
for e in c.log:
    if e.tick>=t+1000 and e.tick<t+3700 and re.search('carpent|leak|caulk|plug|not hands|belay',e.text+e.kind,re.I): print('  ',e.tick-t,e.kind,e.text[:210])
