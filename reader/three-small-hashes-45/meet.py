# ruff: noqa
"""By play alone: a brig at anchor off Falmouth, met; we sail on to the southward; she weighs and comes the same way, and is met again. python meet.py [save]"""
import sys; A=sys.argv[1:]; sys.argv=[sys.argv[0],"none","x"]
import anchored as M, tempfile, shutil
from pathlib import Path
from freesail.ship.parts import ground_tackle
from freesail.core import replay
from freesail.api.session import ship_factory
w=M.hand(); v=w.vessels.find("P")
def show(w,t):
    v=w.vessels.find("P"); c=v.crew; tk=ground_tackle(c.ship) if c else None; print(f"  {t:16} {w.clock.stamp()} plan {str((v.plan or [('-',)])[0][0])} awake {bool(c and c.awake)} at_anchor {bool(c and c.at_anchor)} down {sum('down' in str(a.state).lower() for a in tk.anchors) if tk else None} {v.speed_kn:.1f} kn sails {sum(s.is_set for s in c.ship.sails.values()) if c else None} | {M.bd(w.position,v.position)[1]/M.N:.2f} nm from us; {v.position.lat_deg:.3f} {v.position.lon_deg:.3f}",flush=True)
for _ in range(90):
    if v.crew and v.crew.awake: break
    w.run(60)
show(w,"met"); print("   ",w.submit("fill away").text[:60]); w.run(400); print("   ",w.submit("steer south").text[:80])
from freesail.world.geo import Position
MARK=Position(lat_deg=50.035,lon_deg=-4.972); slept=lay=turned=False
for i in range(400):
    w.run(60); a=v.crew.awake
    if not a and not slept: slept=True; show(w,"asleep")
    if slept and not turned: turned=True; print("   ",w.submit("shape a course for 50 2.1 N 4 58.3 W").text[:80])
    if turned and not lay and M.bd(w.position,MARK)[1]<900: lay=True; print("   ",w.submit("heave to").text[:60]); show(w,"we heave to")
    if a and slept: break
    if i%40==39: show(w,"")
show(w,"met again"); w.run(1200); show(w,"twenty minutes"); w.run(1800); show(w,"fifty minutes"); print("    her log:",[e.text[:110] for e in v.crew.log if "anchor" in e.text.lower() or "bower" in e.text.lower()][-6:])
