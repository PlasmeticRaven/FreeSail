"""V63: a boat pulled out of a port's water into a very heavy sea and back. from a tree's root."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); from caught import *
from freesail.world.geo import destination, bearing_and_distance
w=make("frigate-36",43.0,position={"lat_deg":50.15,"lon_deg":-5.04}); w.run(3700); own=w.own; p,d=w.ports.nearest_to(w.position); print(p.id,round(d,2),"nm; reach",p.reach_nm,"sea",sea_of(w).state, "in",w.ports.in_port_at(w.position) is not None)
w2=w
for lat in (50.15,50.12,50.10,50.08,50.05,50.0): 
    q=destination(w.position,180.0,(50.15-lat)*111120); print("  ",lat,w.ports.nearest_to(q)[1],w.ports.in_port_at(q) is not None)
t=say(w,"go to the launch"); b=w.own
if b is not own:
    home=b.position; out=destination(home,180.0,12*1852)
    for name,q in (("out",out),("in",home),("out again",out)):
        if b.id not in w.hulls: break
        b.vessel.position=q; b.__dict__["_position"]=q; w.run(300); print(name,w.clock.tick,[x for x in sea(b.log)][-2:])
    w.run(400); print(sea(b.log)[-2:])
