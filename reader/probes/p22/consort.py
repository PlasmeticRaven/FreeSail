# an officer aboard ANOTHER ship; and one who goes aboard another in a boat while his order waits, and comes home
import sys,json; sys.path.insert(0,'.')
from freesail.agents import tools
from freesail.agents.fake import Fake,call,reply
from freesail.agents import Harness,SamplingPolicy
from freesail.agents.agent import officer
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_between_hulls import _brig_alongside
def show(hu,t): return [(e.tick,e.kind.split('.')[1],e.text.split('] ')[-1][:80],(e.data or {}).get('told')) for e in hu.log.all() if e.tick>=t and (e.kind=='evolution.manned' or (e.data or {}).get('told') or e.kind=='agent.resumed' and 'hands' in e.text)]
def marks(hu): return [(i.evo.id,i.params.get('asked_by')) for i in hu.ship.extra['evolutions'].instances if i.params.get('asked_by')]
st0=reply('',call('stand_by',until='eight bells')); OR=('set the topgallants','take in the topsails','brace the yards square','reef the topsails')
def seat(hu,st=None):
    h=Harness(hu,st or officer(SamplingPolicy.in_lockstep(600,'urgent'),world=hu),Fake([st0,reply('',*[call('submit_order',text=o) for o in OR[:2]]),reply('',*[call('submit_order',text=o) for o in OR[2:]]),st0],when_done=st0)); h.model_name,h.door,h.save_fn='a stand-in','runner',lambda *_:None; h.start(); return h
w,b,x=_brig_alongside(); him=x.people; h=seat(x); 
with w.as_hull(x): print(w.submit('you have the deck').text[:80])
w.run(5); t=w.clock.tick
w.run(40)
print('X marks',marks(x),'| ours',marks(w.first_hull)); s=json.loads(json.dumps(w.save())); w.run(900); print('X',show(x,t)); print('ours',show(w.first_hull,t)); 
for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
    g=replay.replay(s,ship_factory,road=r); X=g.hulls[str(x.id)]; m=marks(X); g.run(900); print(r,'marks',len(m),'lines',[a[:2] for a in show(X,t)],'log to the save same',[(e.tick,e.text) for e in X.log.all() if e.tick<=s['end_tick']]==[(e.tick,e.text) for e in x.log.all() if e.tick<=s['end_tick']])
