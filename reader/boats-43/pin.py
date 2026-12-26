# ruff: noqa
"""The scene of the builder's pinned figure, on any tree: where the consort's boat lies, and how far from the pin in bands. python pin.py"""
from tests.test_crews import hove_to_world
from tests import test_hails as H
from freesail.world import boats as B
PIN=(49.51093970101372,-5.502651837933627)
w=hove_to_world(); w.world_order(H.CREWED); w.run(125)
for o in('ship "Nancy": order heave to for a watch','ship "Nancy": order standing order "tow": every 5 minutes then tow her with the boat'): w.world_order(o)
w.run(700); v=w.vessels.find("Nancy"); b=B.manned_hull(w,v.crew); p=b.position
print(repr(p.lat_deg),repr(p.lon_deg),"from the pin, in bands of 5e-8: %.3f %.3f"%((p.lat_deg-PIN[0])/5e-8,(p.lon_deg-PIN[1])/5e-8),"manned",[e.tick for e in v.crew.log if e.kind=="boat.manned"],"marked","manned_tick" in b.__dict__)
