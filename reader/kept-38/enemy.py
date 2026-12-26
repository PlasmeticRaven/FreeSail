# ruff: noqa
"""Left hove to; an enemy privateer comes down on her. python enemy.py [night]"""
import sys
import tests.test_captain_away as A
from freesail import units
from freesail.world.geo import bearing_and_distance as bd, destination
w,x,h=A._his_ship_and_he_away("heave to"); w.scenario.crewed={"range_nm":200.0}
if len(sys.argv)>1: w.run(13*3600); print("  ",w.clock.stamp())
p=destination(x.position,270.0,9*1852.0); la,lo=p.lat_deg,-p.lon_deg
for o in (f'ship: a privateer schooner "Y" of France at {int(la)} {la%1*60:.2f} N {int(lo)} {lo%1*60:.2f} W, bound for Falmouth','ship "Y": intent bound for Falmouth'): print("  ",w.world_order(o).text[:110])
y=w.vessels.find("Y"); t=w.clock.tick; seen=None
for i in range(72):
    w.run(300); k=(x.captain.left,x.captain.state,y.state)
    if k!=seen: print(f"  {(w.clock.tick-t)/3600:.2f} h X left {k[0]!r} {k[1]} struck {bool(x.vessel.struck)} | Y {k[2]} {bd(x.position,y.position)[1]/1852:.1f} miles from her",flush=True); seen=k
print("  ",[e.text[:160] for e in x.log if "takes her up" in e.text])
