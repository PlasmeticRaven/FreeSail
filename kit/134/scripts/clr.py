import sys,os; sys.path.insert(0,os.getcwd())
from pathlib import Path
from freesail.core import replay as R
from freesail.world.geo import Position, bearing_and_distance
import freesail.world.captains as C
from freesail import units
NM=units.NAUTICAL_MILE
_,w=R.read_checkpoint(Path("/scratch/ph_42_21600.checkpoint"))
p=w.dealings.ports["falmouth"]; o=p.outer_road.position; print("outer road",C.plain_position(o),"anchorage",C.plain_position(p.anchorage.position), round(bearing_and_distance(o,p.anchorage.position)[1]/NM,2))
h=next(x for x in w.hulls.values() if x.ship.name=="Deux Frères"); a=h.navigation.account_now(); print("true",C.plain_position(h.position),"account",C.plain_position(a),round(bearing_and_distance(h.position,a)[1]/NM,2),"sigma", getattr(h.navigation.reckoning,"sigma_north_nm",None), "Amazon true",C.plain_position(w.players.position),"account",C.plain_position(w.players.navigation.account_now()))
pl=C.Planner(w)
for la,lo in ((50.0,4+57/60),(50+1.6/60,4+58.9/60),(50+2.9/60,4+59.4/60),(50+3.8/60,5.0),(50+5.4/60,5+0.4/60)):
    s=Position(la,-lo); print(C.plain_position(s),"to road",round(bearing_and_distance(s,o)[1]/NM,1),{(of,be):pl.clear(s,o,of,be) for of,be in ((3,1),(1,1),(1,.5),(.5,.5),(.5,.25),(.25,.25))}, [ (f.name,round(off/NM,2)) for f,off,cr in w.chart.line_passes(s,o,NM) if cr], (lambda q:None if q is None else (round(q[0]/NM,2),C.plain_position(q[1]),q[2]))(w.chart.line_shore(s,o,NM)))
for q in p.tracks.get("from_sea"),p.tracks.get("in"): print(q)
