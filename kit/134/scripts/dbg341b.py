import sys; sys.path.insert(0,"."); sys.path.insert(0,"tests")
import test_business as T
from freesail.world import fishing as F, captains as C
w=T.world_with(None, lat=50.18, lon=-4.40)
v=T._put_far(w,"smack","Brothers",{"lat_deg": 50.18, "lon_deg": -4.45},"fish on the oozy ground off the Eddystone for 1 hours from Plymouth")
w.run(120); c=v.crew.captain
o=C.Captain.tick
def t(self):
    r=o(self); 
    if self is c and w.clock.tick%60==0: print("tick", w.clock.tick, self.state, self.commands)
    return r
C.Captain.tick=t
of=F.captain_work
def g(cap,p):
    print("work", p.tick, cap.intent.kind); return of(cap,p)
F.captain_work=g
w.run(900)
print(v.brain._business, c.intent.kind, c.state)
print(c.world.log)
print([m for m in dir(c.world.log) if not m.startswith("_")])
