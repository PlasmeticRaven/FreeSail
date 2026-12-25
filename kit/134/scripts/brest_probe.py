"""Nancy asleep at Brest under a paused model, woken: where her captain thinks she is, and who marks the voyage done."""
import sys, traceback
sys.path[:0]=["tests","."]
import test_crews as T
from test_crews import *
from freesail.agents import Fake, Harness, SamplingPolicy, reply
from freesail.agents.agent import captain as captain_station
from freesail.world import captains
w = T.hove_to_world(); brest = w.ports.ports["brest"]; at = brest.anchorage.position
v = T.put(w,"merchant brig","britain",at,"bound for Brest","bound for Brest",name="Nancy")
vessel, crew = K.station_world(w,"Nancy")
h = Harness(crew, captain_station(SamplingPolicy.in_lockstep(600,"notable","urgent"),10**6,world=crew), Fake([reply("")],loop=True)); h.start(); h.pause("a test")
w.run(180); v.brain._state_entered=-(10**6); w.run(1800); v.plan=[]; w.run(120)
def say(tag):
    r = crew.navigation.reckoning if crew.navigation else None
    acc = getattr(r,"position",None)
    print(tag, "shape",crew.shape,"| far intent done",v.brain.intent.done,"| near captain's intent done",getattr(getattr(crew.captain,'intent',None),'done',None),"state",getattr(crew.captain,'state',None),"| off the road %.2f nm"%(K.bearing_and_distance(at,v.position)[1]/1852),"| her account off her place", "%.2f nm"%(K.bearing_and_distance(acc,v.position)[1]/1852) if acc is not None else None, "stand_in", crew.captain.stand_in)
say("asleep")
import freesail.world.captains as C
cls=C.Intent
def sa(self,k,val):
    if k=="done" and val and getattr(self,"done",False) is not True:
        fr=[f for f in traceback.extract_stack(limit=8)][:-1]
        print("   MARKED by", " <- ".join(f"{f.filename.split('/')[-1]}:{f.lineno} {f.name}" for f in reversed(fr)))
    object.__setattr__(self,k,val)
cls.__setattr__=sa
K.promote(w,v); say("woken ")
for i in range(12):
    w.run(10); 
    if i in (0,5,6,11): say(f"+{(i+1)*10:3d} s")
