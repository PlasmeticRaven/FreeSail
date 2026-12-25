# by checkpoint: loaded early through the door, saved with its checkpoint, taken up from it and by replay, run on.  ck.py TMP make|load
import json,sys,pathlib,argparse
sys.path.insert(0,'.')
from types import SimpleNamespace
try:
    from tests.test_leaving_for_good_holds import *
    from tests.test_leaving_for_good_holds import _held,_leaves,_barred
except ImportError:  # the trunk has not that file
    from tests.test_clock_fault import frigate_world
    from freesail.agents import Harness,SamplingPolicy,Reply
    from freesail.agents.fake import Fake
    from freesail.agents.remote import make_station
    from freesail.core import replay
    from freesail.agents.harness import seating
    WATCH,GONE='officer of the watch','the model that left'
    def _held(w,s,m):
        h=Harness(w,make_station(w,s,SamplingPolicy.in_lockstep(30,'urgent')),Fake([Reply()],loop=True)); h.model_name,h.door,h.save_fn=m,'runner',lambda *_:None; h.start(); return h
    def _leaves(w,h): h.door_act('leave','Enough','the opt_out tool',True); return w.clock.tick
    def _barred(w): return not seating(w,'captain',GONE).ok
from freesail.ui.console import start_world, loaded_words
tmp=pathlib.Path(sys.argv[1]); 
from freesail.core.replay import build_stamp
print('build',build_stamp())
def go(p,to): 
    g,_=start_world(argparse.Namespace(load=str(p),until=to,replay_anyway=False)); return g,loaded_words(g,p.name)
def st(g): return [(n,x.model_name,'started' if x.started else 'NOT STARTED',x.agent.state) for hu in g.hulls.values() for n,x in (hu.__dict__.get('agents') or {}).items()]
if sys.argv[2]=='make':
    w=frigate_world(); w.run(30); a=_held(w,'second officer','the first'); w.run(10); a.door_act('stand_down','the driver stopped','the door'); w.run(20)
    h=_held(w,WATCH,GONE); w.run(20); a.reseat(Fake([Reply()],loop=True),identity='another',door='runner'); w.run(30); L=_leaves(w,h); w.run(20); replay.save_to_file(w,tmp/'game.json'); print('seated 60 left',L,'end',w.clock.tick)
    for to in (20,45,70):
        g,_=go(tmp/'game.json',to); replay.save_to_file(g,tmp/f'early{to}.json'); print('early',to,st(g))
print(sorted(x.name for x in tmp.iterdir()))
for to in (20,45,70):
    p=tmp/f'early{to}.json'
    for how in ('checkpoint beside','no checkpoint'):
        c=p.with_suffix('.checkpoint'); q=tmp/'plain'/p.name; q.parent.mkdir(exist_ok=True); q.write_text(p.read_text())
        g,words=go(p if how[0]=='c' else q,None); t=g.clock.tick; s0=st(g); g.run(150)
        print('##',to,how,'|',' '.join(words)[-260:],'| at once',s0,'| 150 s on',st(g),'barred',_barred(g),'| lines',[(e.tick,e.text[:80]) for e in g.log.all() if e.tick>t and e.kind.startswith('agent')])
