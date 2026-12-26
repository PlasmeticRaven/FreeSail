# ruff: noqa
"""Truth 7-628's own three orders and no other: beat to quarters at 120 s, engage her to starboard at 420, fire as they bear at 720. python three.py [carry] (cwd a tree)"""
import sys
from tests.test_known_truths import _harbour_game
from freesail.world.geo import bearing_and_distance as bd
w=_harbour_game("data/scenarios/first-action.yaml"); v=next(x for x in w.vessels.vessels if x.id=="renard"); own=w.first_hull if hasattr(w,"first_hull") else w.own
def say(o): e=w.submit(o); print("  ",w.clock.tick,o,"->",e.text[:200],flush=True)
w.run(120); say("beat to quarters")
if "carry" in sys.argv: say("captain: carry on")
w.run(300); say("engage her to starboard"); w.run(300); say("fire as they bear"); f=None
for i in range(90):
    w.run(60); n=[x for x in own.log if x.kind=="action.fired" and x.tick>420]
    if n and f is None: f=n[0].tick; print("   HER GUNS FIRE at",f,"range",round(bd(own.position,v.position)[1]))
    if i%15==14: print("    ",w.clock.tick,f"range {bd(own.position,v.position)[1]:.0f} m, Renard {v.state}, we {own.captain.state} aside {own.captain.aside} {float(own.ship.dyn.speed)*1.944:.1f} kn, fired {len(n)}",flush=True)
if f is None: print("   NOTHING FIRED")
print([ (e.tick,e.text[:240]) for e in own.log if e.kind in("captain.aside","captain.carry_on","action.struck")][:5])
