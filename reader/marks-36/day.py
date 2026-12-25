# ruff: noqa
"""An older save opened, and the X kept near for a day by following her: who commands her, and where is she? python day.py <save> <hours>"""
import sys
from freesail.core import replay
from freesail.api.session import ship_factory
w,r=replay.load_report(sys.argv[1],ship_factory,replay_anyway=True); x=next(h for h in w.hulls.values() if h.ship.name=="X")
print("SAID",[t for t in r.words if "s captain's station" in t]); c=x.captain; n=len(x.log); w.follow(x.id if x.id in w.hulls else "X")
for i in range(int(float(sys.argv[2]))):
    w.run(3600); ag=[e.tick for e in x.log if e.kind=="ship.aground"]
    if i%4==3 or ag: print(i+1,"h: seated",c.seated,"stand-in",c.stand_in,"commands",c.commands,c.state,"at %.3f %.3f"%(x.position.lat_deg,x.position.lon_deg),"orders by the rules' captain",sum(e.actor.startswith("captain's rule") for e in list(x.log)[n:]),"AGROUND" if ag else "",flush=True)
    if ag: break
