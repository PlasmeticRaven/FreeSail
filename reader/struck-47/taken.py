# ruff: noqa
"""first-action: an order at <a>, the colours struck at <b>: when is he taken, and what is the Renard about. python taken.py <a> <b> [minutes] (cwd a tree)"""
import sys
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from checkpoint_names import scenario_world
from freesail.world.geo import bearing_and_distance as bd
a,b=int(sys.argv[1]),int(sys.argv[2]); M=int(sys.argv[3]) if len(sys.argv)>3 else 90
w=scenario_world(R/"data/scenarios/first-action.yaml",0); own=w.own; v=w.vessels.find("Renard") or next(x for x in w.vessels.vessels if x.id=="renard")
a and w.run(a); w.submit("steer south"); w.run(b-a); print(f"order {a} strike {b}:",w.submit("strike the colours").kind,f"Renard {v.state} {bd(own.position,v.position)[1]:.0f} m",flush=True); last=None
n=0
while w.clock.tick<b+M*60:
    w.run(60)
    if str(w.followed)!=str(own.id): print("   TAKEN by",w.clock.tick); break
    n+=1
    if n%8==0: print(f"   {w.clock.tick} we {own.captain.state} {own.readings.value('manoeuvre_in_hand')} {float(own.ship.dyn.speed)*1.944:.1f} kn | Renard {v.state} {v.speed_kn:.1f} kn {bd(own.position,v.position)[1]:.0f} m",flush=True)
else: print("   NOT TAKEN by",w.clock.tick)
if v.crew: print("   the Renard's log:",[(e.tick,e.text[:130]) for e in v.crew.log if e.tick>b and e.kind.startswith(("captain","order.rej","prize","action.enemy"))][:14])
