exec(open(__import__('os').environ['S']+'/qy/q.py').read())
from tests.test_knowledge import Fake,call,reply
from freesail.agents.agent import SamplingPolicy,captain as cs; from freesail.agents.harness import Harness
so=lambda t: reply('',call('submit_order',text=t))
w=at_anchor_in(CARRICK_ROAD); s=w.own; him=w.people.captain
f=Fake([so('go to the barge'),so('pull for the quay'),reply('Pulling in.'),reply('Still pulling.'),so('go ashore'),so('go to the market'),reply('Ashore.'),so('come aboard'),reply('Going off.'),reply('.'),reply('.'),reply('.'),reply('.')])
h=Harness(w,cs(SamplingPolicy.in_lockstep(2400,'urgent'),36000,world=w),f); h.model_name,h.door='the fake','runner'; h.start(); last=None; bb=None
for i in range(260):
    w.run(60); bb=w.hulls.get('the ship:barge') or bb; hh=(him.where,him.hull,getattr(getattr(h,'world',None),'id',None),h.agent.released)
    if hh!=last: print(w.clock.tick,hh,'asked',len(getattr(f,'seen',getattr(f,'calls',[])) or [])); last=hh
for g,n in ((bb,'barge'),(s,'ship')):
    log(g,0,'order|ashore|aboard|quay|boat.(oars|along|hoist|comm)|agent',n=170,who=n)
