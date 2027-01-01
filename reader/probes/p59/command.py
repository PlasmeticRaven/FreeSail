"""V60: the player takes command of another ship and leaves his first; she is set 1,100 km off: whose place the weather is drawn about. Our first hull followed after. From a tree's root."""
import sys; sys.path[:0]=["tests","."]
import tests.test_ship_changed as C
from freesail.api.session import make_world
import tests.test_boat_hull as BH, inspect
from freesail.world.geo import destination
A=C.at_anchor_in; C.at_anchor_in=lambda *a,**k: A(*a,climatology=True,**k)
w,fly,me,e=C.fly_taken_up(); print(e.text[:110]); S=w.systems
def st(tag): h=w.players; f=w.first_hull; c=getattr(S,"centre_km",None) or S._centre; print(f"{tag:34s} his {h.ship.name} at {h.ship_x_km:.0f},{h.ship_y_km:.0f} km | first {f.ship.name} at {f.ship_x_km:.0f},{f.ship_y_km:.0f} | centre {c[0]:.0f},{c[1]:.0f} | systems {len(S.systems)} | his wind {h.wind.direction_from*57.3:.0f} {h.wind.speed*1.944:.0f} sky {h.conditions.weather}",flush=True)
st("taken up"); v=w.players; p=destination(v.position,250.0,1_100_000.0)
v.__dict__["_position"]=p; 
if getattr(v,"vessel",None) is not None: v.vessel.position=p
w.run(61); st("his new ship 1,100 km off"); w.run(3600); st("an hour on")
w.follow("the Amazon"); w.run(121); st("the first followed"); w.follow("the Fly"); w.run(600); st("his own again")
