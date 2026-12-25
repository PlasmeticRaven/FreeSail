# the mark of an order said twice: held to the play's own at every second, by both roads, and what it could do
import json,sys
sys.path.insert(0,'.')
from tests.test_clock_fault import ROADS,frigate_world,_held
from freesail.agents import Reply
from freesail.agents.fake import Fake,call
from freesail.api.session import ship_factory
from freesail.core import replay
def st(w): return tuple((n,h.agent.repeat_count,h.agent.repeat_text,h.agent.repeat_digest,h.agent.nudged_for) for n,h in w.agents.items() if h.started)
seen={}
def act(last,turns):
    if 'tool_results' in last: return Reply()
    return Reply(calls=(call('submit_order',text='say all is well'),))
w=frigate_world(); 
for s in ('second officer','third officer'): _held(w,s,30).model=Fake([act],loop=True)
for _ in range(330): w.run(1); seen[w.clock.tick]=st(w)
print('nudges in play',[(e.tick,e.text[:70]) for e in w.log.all() if 'nudged' in e.kind])
d=json.loads(json.dumps(w.save()))
for r in ROADS:
    bad=[]
    def look(g):
        if st(g)!=seen[g.clock.tick]: bad.append((g.clock.tick,st(g),seen[g.clock.tick]))
        return False
    g=replay.replay(d,ship_factory,road=r,on_tick=look); print(r,'seconds apart',len(bad),bad[:2],'log same',g.log.digest()==w.log.digest(),'counts',max(x[1] for v in seen.values() for x in v))
# where in the play it was seated: is it read by anything once it is seated? and the next save, by its own road
for to in (100,None):
    a,b=(replay.replay(d,ship_factory,road=r,until_tick=to) for r in ROADS)
    for one,who in ((a,'from transcripts'),(b,'from acts')):
        s=json.loads(json.dumps(one.save()))
        for r in ROADS:
            g=replay.replay(s,ship_factory,road=r); print(to,who,'next save by',r,'log same',g.log.digest()==one.log.digest(),'stations same',st(g)==st(one))
for to in (30,60,90,120,270,300): print('loaded to a giving second',to,[st(replay.replay(d,ship_factory,road=r,until_tick=to))==seen[to] for r in ROADS])
