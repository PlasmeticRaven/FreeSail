import sys; sys.path.insert(0,"."); sys.path.insert(0,"tests")
import test_business as T
w=T.world_with(None); v=T._trader_in_brest(w)
from freesail.world.brains import perceive_vessel
print(perceive_vessel(w,v,v.brain).in_port, v.crew, v.regime)
for i in range(4):
    w.run(60); print(w.clock.tick, v.brain.state, v.brain._state_entered, v.brain.last_judged, v.brain.intent, v.story, v.plan[:2])
w=T.world_with(None, lat=50.18, lon=-4.40)
v=T._put_far(w,"smack","Brothers",{"lat_deg": 50.18, "lon_deg": -4.45},"fish on the oozy ground off the Eddystone for 1 hours from Plymouth")
w.run(120); c=v.crew.captain
print(c.state, c._business, v.brain._business, c.world is w, type(c.world), getattr(c.world,"vessel",None) is v, getattr(getattr(c.world,"vessel",None),"brain",None))
v.brain._business["fishing_s"]=3600.
w.run(180); print(c.state, c._business, v.brain._business, c.intent, v.brain.intent)
print("----")
print(c.commands, c.aside, c.role, c.last_judged if hasattr(c,"last_judged") else None, c.world.clock.tick, v.crew.shape, v.anchor if hasattr(v,'anchor') else None)
print([ (e.tick,e.text) for e in list(c.world.log.events)[-12:]] if hasattr(c.world,"log") and hasattr(c.world.log,"events") else dir(c.world))
