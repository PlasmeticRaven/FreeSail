# 7-908 g's scene: who is hurt by shot before the boarding, tick by tick
import sys,os,json; sys.path.insert(0,os.getcwd())
from freesail.combat import hits as H, small_arms, boarding as B
r=H.hit_man; L=[]
def hm(ship,s,k,rng,t,how=''): L.append((t,ship.name,s.id,bool(k),how)); return r(ship,s,k,rng,t,how)
H.hit_man=hm
import tests.test_boarding_checkpoint as TB
w,m,s=TB._scene(far=True); f=B.fight_of(m.ship); n0=[x for x in L]
print(os.path.basename(os.getcwd()),'hurt before the boarding',len(n0),'by',{a:sum(x[1]==a for x in n0) for a in{x[1] for x in n0}},'killed',sum(x[3] for x in n0)); json.dump(n0,open(os.environ['S']+'/ga/bo.'+os.path.basename(os.getcwd()),'w'))
