# ruff: noqa
"""The tender, by sailing: the Raven met at her anchor at full detail, we weigh and leave her till she sleeps; `lie`: she is left lying; `weigh`: the signal to weigh made as she sleeps; and met again. python leave.py lie|weigh (cwd a tree)"""
import sys
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from checkpoint_names import scenario_world
from freesail.world import crews as K
from freesail.ship.parts import ground_tackle
from freesail.world.geo import bearing_and_distance as bd
w=scenario_world(R/"data/scenarios/tender.yaml",0); K.set_crewed(w,{"cap":2,"range_nm":0.6}); w.run(61); v=w.vessels.find("Raven"); p0=v.position
def tell(t):
    v2=w.vessels.find("Raven"); c=v.crew
    print(f"  {t:22} {w.clock.stamp():26} in the world {v2 is v and not v.done} awake {bool(c and c.awake)} plan {str((v.plan or [('-',)])[0][0]):7} {v.state} down {sum(a.state.value=='down' for a in ground_tackle(c.ship).anchors) if c else '-'} sails {sum(x.is_set for x in c.ship.sails.values()) if c else '-'} {v.speed_kn:.1f} kn moved {bd(p0,v.position)[1]:.0f} m; {bd(w.position,v.position)[1]/1852:.2f} nm from us",flush=True)
def say(o): e=w.submit(o); print("    ",o,"->",e.kind,e.text[:130],flush=True)
tell("met"); say("weigh anchor"); w.run(1500); say("set plain sail"); w.run(120); say("steer east")
for i in range(150):
    w.run(60)
    if v.crew and not v.crew.awake: break
tell("she sleeps"); say("heave to")
if sys.argv[1]=="weigh": say("make the signal to weigh")
for _ in range(4): w.run(900); tell("a quarter hour")
print("   signals:",[e.text[:140] for e in w.log if "ignal" in e.text][-4:])
if sys.argv[1]=="lie": w.run(3600); tell("an hour more")
K.set_crewed(w,{"cap":2,"range_nm":30}); w.run(61); tell("met again (the range)"); w.run(1200); tell("twenty minutes")
