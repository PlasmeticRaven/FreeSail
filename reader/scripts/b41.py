from s31 import *
from tests import test_ship_not_there as T
w=hove_to_world(); mA=None; w.run(30); w.submit("go to the launch"); b=w.own; w.run(30); h=seat(b,"mL",officer); w.run(61)
for o in ("tell the officer: keep her bailed","say in the launch","set the jib"): e=w.submit(o); print(o,"->",w.followed,e.kind,e.text[:120]); w.run(31)
w.run(120); d=saved(w); a=books(w); print({k:len(v) for k,v in a.items()})
for road in ROADS:
    d2=T._without(d,"x","go to the launch"); g,r=load(d2,road,quiet=True); print("==",road,place(g),[x[:400] for x in r.words if "launch" in x]); print("   books",{k:v for k,v in books(g).items()}); print("   Amazon's log",[(e.tick,e.kind,e.text[:110]) for e in g.first_hull.log.all() if e.tick>90 and e.kind.startswith(("agent","order","person"))][:8])
