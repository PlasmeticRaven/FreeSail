# ruff: noqa
"""The tender's Raven, who the file says lies at anchor, taken by `--ship Raven` at the door, or a station seated in her, or only come near.
python door.py <cap or -> door|seat|near [after_s] (cwd a tree)"""
import sys
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from checkpoint_names import scenario_world
from freesail.ui.console import aboard_ship
from freesail.world import crews
from freesail.world.geo import bearing_and_distance as bd
from freesail.ship.parts import ground_tackle
cap,how=sys.argv[1:3]; after=int(sys.argv[3]) if len(sys.argv)>3 else 0
w=scenario_world(R/"data/scenarios/tender.yaml",0)
if cap!="-": crews.set_crewed(w,{"cap":int(cap),"range_nm":None})
w.run(after) if after else None
v=w.vessels.find("Raven")
if how=="door": aboard_ship(w,"Raven",print)
if how=="seat": crews.station_world(w,"Raven")
p0=v.position
def tell(t):
    c=v.crew; print(f"  {t:12} awake {bool(c and c.awake)} plan {(v.plan or [('-',)])[0][0]} anchors down {sum(a.state.value=='down' for a in ground_tackle(c.ship).anchors) if c else '-'} at_anchor {bool(c and c.at_anchor)} sails set {sum(x.is_set for x in c.ship.sails.values()) if c else '-'} {v.speed_kn:.1f} kn, {bd(p0,v.position)[1]:.0f} m from where she lay",flush=True)
print("==",cap,how,after); tell("at once")
for m in (1,10,30,60): w.run(m*60-(w.clock.tick-after)); tell(f"{m} min")
if v.crew: print("   ",[e.text[:140] for e in v.crew.log if any(x in e.text for x in("nchor","round","full detail"))][:5])
