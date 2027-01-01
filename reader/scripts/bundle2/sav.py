import os,sys; exec(open(os.environ['S']+'/b2s/lib.py').read())
from tests.test_captain import scenario_world
from freesail.core import replay as P; from freesail.api.session import ship_factory; from pathlib import Path
w=scenario_world('data/scenarios/leak.yaml'); w.run(2400); t=w.clock.tick
q(w,'aboard') if False else None
e=w.world_order('ship: a merchant brig "Nancy" of Britain at 49 40 N 5 10 W, bound for Falmouth','t'); print([x.text[:100] for x in w.log if 'leak' in x.text][-1:])
from freesail.evolutions.repair_scripts import caulking_in_hand
print('caulking',len(caulking_in_hand(w.ship))); f=Path(os.environ['S'])/'b2s/sv.json'; P.save_to_file(w,f)
def on(g,x):
    g.run(1200); g.submit('belay stopping the leak'); g.run(60); g.submit('stop the leak'); g.run(600); print(x,len(caulking_in_hand(g.ship)),[e.text[:60] for e in g.log if e.tick>t and ('leak' in e.text and 'rest are' not in e.text)][:5],g.log.digest()[:12])
on(w,'on')
for how in('checkpoint','replay'):
    if how=='replay': P.checkpoint_path(f).unlink()
    g,r=P.load_report(f,ship_factory); on(g,how+' '+str(r.how))
