# at the moment the answer is made, has the work already asked for its hands?  what hands_for says against what the manning itself left on the work.  already.py SHIP COND SEED N
import sys,random,collections; sys.path.insert(0,'.')
from freesail.api.session import make_world
from freesail.agents import tools
from freesail.evolutions.runner import Runner
from tests.test_knowledge import _officer_seated
ship,cond,seed,N=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); rnd=random.Random(seed); tab=collections.Counter(); odd=[]
w=make_world(7,f'data/ships/{ship}.yaml'); h=_officer_seated(w); w.run(300); w.submit('you have the deck')
if cond=='quarters': w.submit('beat to quarters'); w.run(1200)
O=['set the topgallants','take in the topgallants','set the royals','set the mainsail','take in the mainsail','set the foresail','reef the topsails','shake out the reefs','brace the yards square','brace the yards sharp up','take in the jib','set the jib','furl the mainsail','trim the sails','take in the topsails','set the topsails','set the spanker','take in the spanker']
asked=[0]; real=Runner._take_hands
def th(self,ship,inst,crew):
    ok=real(self,ship,inst,crew); inst.__dict__['asked_at']=getattr(w.clock,'tick',0); return ok
Runner._take_hands=th
rh=Runner.hands_for
def hf(self,ship,since,station=''):
    r=rh(self,ship,since,station)
    if not station:
        new=[i for i in self.instances if i.order>since and i.want is not None]; st=[('manned' if i.assignment is not None else 'WAITS for hands, asked' if i.waiting_for=='hands' and 'asked_at' in i.__dict__ else 'not asked' if 'asked_at' not in i.__dict__ else 'other') for i in new]
        k='few' if 'Not hands enough' in r else 'slow' if r else 'nothing'; tab[(k,tuple(sorted(set(st))))]+=1
    return r
Runner.hands_for=hf
for n in range(N): tools.call(w,h.station.name,'submit_order',{'text':rnd.choice(O)}); w.run(rnd.choice((1,2,5,60,200)))
print(ship,cond); [print('   told',k[0],'| the new work:',k[1],v) for k,v in sorted(tab.items())]
