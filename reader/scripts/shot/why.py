# 7-634 and 7-905 f: the worlds those tests make, what was hurt first and when the enemy struck
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.combat import hits as H
r=H.hit_man; L=[]
def hm(ship,s,k,rng,t,how=''): L.append((t,ship.name,s.post or str(s.station).split('.')[-1],bool(k))); return r(ship,s,k,rng,t,how)
H.hit_man=hm
import tests.test_known_truths as K, freesail.core.world as W
seen=[]; o=W.World.run
def run(self,*a,**k):
    if self not in seen: seen.append(self)
    return o(self,*a,**k)
W.World.run=run
n=next(x for x in dir(K) if x.startswith('test_truth_7_634'))
try: getattr(K,n)(); print('passed')
except AssertionError as e: print('failed',str(e)[:80])
w=seen[-1]; print(os.path.basename(os.getcwd()),'hurt',L[:6],len(L)); print([(e.tick,e.text[:80]) for e in w.log if e.kind in('action.enemy_struck','action.struck') or 'spare tiller' in e.text or 'tackles' in e.text and 'rove' in e.text][:6])
