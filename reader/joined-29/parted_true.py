# ruff: noqa
"""A trunk save in which an officer was told and allowed: by replay it says that it parted. Is the sailing another?
And played on from its checkpoint. python parted_true.py <save.json>"""
import sys, shutil
from freesail.core import replay
from freesail.api.session import ship_factory
p=sys.argv[1]; q=p.replace(".json","-pt.json"); shutil.copy(p,q)
v,r=replay.load_report(q,ship_factory,replay_anyway=True); w,c=replay.load_report(p,ship_factory)
pos=lambda g:[(h.position.lat_deg,h.position.lon_deg,h.ship.heading) for h in g.hulls.values()]
print("replay words:"); [print("  ",x) for x in r.words]; print("checkpoint words:"); [print("  ",x) for x in c.words]
print("places alike:",pos(v)==pos(w),"lines",len(v.log),len(w.log)); a=[(e.tick,e.kind,e.text) for e in w.log]; b=[(e.tick,e.kind,e.text) for e in v.log]
d=[(x,y) for x,y in zip(a,b) if x!=y]; print("lines that differ:",len(d)); [print("   saved ",x[2][:150],"\n   replay",y[2][:190]) for x,y in d[:4]]
for g in (w,v): g.run(1800)
print("half an hour on, places alike:",pos(v)==pos(w)); print("ordered on from the checkpoint:",w.submit("tell the officer to heave to").text[:150]); w.run(60); print("tick",w.clock.tick)
