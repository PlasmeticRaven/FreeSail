# ruff: noqa
"""We lie off a port where the business has a trader lying at anchor; does she go to sea, near (full detail) and far? python lying.py near|far <hours> [seed] (cwd a tree)"""
import sys
from freesail.world import crews as K
from freesail.ship.parts import ground_tackle
from freesail.world.geo import bearing_and_distance as bd
from tests.test_crews import world_at
near=sys.argv[1]=="near"; H=float(sys.argv[2]); lat,lon=[float(x) for x in (sys.argv[3:5] or (50.325,-4.155))]
w=world_at(lat,lon,business="on"); print("we:",w.submit("let go the best bower").text[:90])
K.set_crewed(w,{"cap":3 if near else 0,"range_nm":3})
def tr(): return [v for v in w.vessels.vessels if v.brain is not None and v.plan and bd(w.position,v.position)[1]<2.9*1852]
ships=tr(); print("near us at the start:",[(v.name,str(v.plan[0])[:30],v.brain.intent and v.brain.intent.words) for v in ships])
at0={v.id:v.position for v in ships}; last={}
for i in range(int(H*6)):
    w.run(600)
    for v in ships:
        c=v.crew; s=(bool(c and c.awake),v.state,str((v.plan or [("-",)])[0][0]),bool(c and c.at_anchor),sum(a.state.value=="down" for a in ground_tackle(c.ship).anchors) if c else None,v.done)
        if s!=last.get(v.id): last[v.id]=s; print(f"  {w.clock.stamp():26} {v.name:14} awake {s[0]!s:5} {s[1]:14} plan {s[2]:7} at_anchor {s[3]!s:5} down {s[4]} done {s[5]} {v.speed_kn:.1f} kn moved {bd(at0[v.id],v.position)[1]/1852:.2f} nm",flush=True)
for v in ships: print("end",v.name,v.state,f"moved {bd(at0[v.id],v.position)[1]/1852:.2f} nm",[e.text[:130] for e in v.crew.log if "nchor" in e.text or "weigh" in e.text.lower()][-5:] if v.crew else "")
for v in ships:
    if v.crew: print("  her log's last:",v.name,[(e.kind,e.text[:170]) for e in v.crew.log if e.kind.startswith(("captain","port","trade","dealing"))][-8:])
for v in ships:
    if v.crew and v.name=="São Pedro": c=v.crew; print("CAP",c.captain.state,c.captain.intent.words,"commands",c.captain.commands,getattr(c.captain,"_business",None)); print("BRAIN",v.brain.state,v.saved_plan); print("ALL",[(e.tick//60,e.kind,e.text[:230]) for e in c.log if e.kind.split(".")[0] in ("captain","port","trade","dealing","order","world","cargo","boat")][:14],[(e.tick//60,e.kind,e.text[:230]) for e in c.log if e.kind.split(".")[0] in ("captain","port","trade","dealing","order","world","cargo","boat")][-10:])
