# ruff: noqa
"""Let go off her port in winds of the reader's choosing, sailed on for hours: does she get in?"""
import sys
from company import start, prize
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
n,hours=sys.argv[1],float(sys.argv[2])
W={"as_begun":None,"north":(0.0,14.0),"onshore":(170.0,24.0),"west_fresh":(270.0,26.0)}
w=start(50.06,-4.97,wind=W[n],when="1805-06-12T04:00"); h=prize(w); road=w.dealings.ports["falmouth"].outer_road.position; track=[]
while w.clock.tick<hours*3600:
    w.run(1800); track.append(round(bd(h.position,road)[1]/units.NAUTICAL_MILE,1))
    if h.at_anchor: break
print(n,"wind",w.wind.from_deg if hasattr(w,"wind") and hasattr(w.wind,"from_deg") else "","| tick",w.clock.tick,"state",h.captain.state,"anchor",h.at_anchor,"shape",h.shape,"| struck",[e.tick for e in h.log if e.kind=="ship.aground"],"| nm off the road each half hour",track,"| told",[(e.tick,e.text) for e in w.log if e.kind.startswith(("squadron","prize."))],flush=True)
