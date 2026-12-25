"""The same Nancy kept awake three hours with the player's ship by her, then her captain takes his station back / gives it up."""
import sys
sys.path[:0]=["tests","."]
import test_crews as T
from test_crews import *
from freesail.agents import Fake, Harness, SamplingPolicy, reply
from freesail.agents.agent import captain as captain_station
from freesail.world.geo import Position
w = T.hove_to_world(); brest = w.ports.ports["brest"]; at = brest.anchorage.position
v = T.put(w,"merchant brig","britain",at,"bound for Brest","bound for Brest",name="Nancy")
vessel, crew = K.station_world(w,"Nancy")
h = Harness(crew, captain_station(SamplingPolicy.in_lockstep(600,"notable","urgent"),10**6,world=crew), Fake([reply("")],loop=True)); h.start(); h.pause("a test")
w.run(180); v.brain._state_entered=-(10**6); w.run(1800)
w._position = __import__("freesail.world.geo",fromlist=["x"]).destination(at,180.0,1200.0)
K.promote(w,v)
def say(tag):
    live = v in w.vessels.vessels
    print(tag,"shape",crew.shape,"in the world",live,"done(ship)",v.done,"| voyage done",crew.captain.intent.done,"state",crew.captain.state,"| off the road %.2f nm"%(K.bearing_and_distance(at,v.position)[1]/1852),"stand_in",crew.captain.stand_in, flush=True)
say("woken")
for m in (5,20):
    while (w.clock.tick - getattr(say,'t0',w.clock.tick)) < 0: break
    say.t0 = getattr(say,'t0',w.clock.tick)
    w.run(say.t0+m*60-w.clock.tick); say(f"+{m} min")
print([ (x.kind,x.text[:90]) for x in list(crew.log)[-12:]])
crew.captain.seated = crew.captain.stand_in = crew.captain.station_paused = False; crew.agents.pop("captain", None)
for m in (2,10,30):
    w.run(m*60); say(f"his station let go, +{m} min")
print([x.text[:80] for x in list(crew.log)[-6:]])
