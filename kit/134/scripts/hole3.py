import sys,os,traceback; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
from tests.test_crews import hove_to_world, nm_between, put
from freesail.world import crews as K, reckoning as R
OD=K.demote
def dem(world,v):
    h=v.crew; print("sleep at",world.clock.ship_time.time(),"pegged",h.navigation._n,"last step",h.navigation.reckoning.last_step_tick-world.clock.tick,h.shape); OD(world,v)
OT=K._to_full
def full(v): OT(v); print("wake at",v.crew.parent.clock.ship_time.time(),"pegged",v.crew.navigation._n,"last step",v.crew.navigation.reckoning.last_step_tick-v.crew.parent.clock.tick)
OB=R.Navigation.bring_up
def bu(self,speed_kn=None):
    n=self._n; r=OB(self,speed_kn)
    if self.world is H.get("h"): print("   board worked at",self.world.clock.ship_time.time(),"had",n,"by",traceback.extract_stack(limit=3)[0].name,"/",traceback.extract_stack(limit=3)[1].name)
    return r
K.demote,K._to_full,R.Navigation.bring_up=dem,full,bu; H={}
w=hove_to_world(); b=put(w,"merchant brig","britain","49 33 N 5 30 W","bound for Falmouth","bound for Falmouth")
w.run(61); h=b.crew; H["h"]=h; w.run(1800); print("---"); K.demote(w,b)
for _ in range(120): w.clock.tick+=60; b.brain.tick(); b.tick(w,60.0)
K.promote(w,b)
for _ in range(180): w.run(1)
print("shape",h.shape,"pegged",h.navigation._n)
