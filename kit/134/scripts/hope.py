import sys,os; sys.path.insert(0,os.getcwd())
from tests.test_captains import _hope_off_the_lizard
import freesail.world.captains as C
from freesail.world.ships import land_crossing
w,v=_hope_off_the_lizard(); v.brain.set_intent("bound for Dartmouth")
if not v.brain.planned: v.brain._plan()
w.sea_vessels.vessels=[v]; prev=None; dry=0; t0=w.clock.tick; least=99
for k in range(24*60):
    w.clock.tick+=60; v.brain.tick(); v.tick(w,60.0); d=w.chart.depth_at(v.position); dry+= d is not None and d<0
    r=w.chart.coast_distance(v.position)[0]/1852; 
    if k%60==59 or v.done: print((k+1)//60,"h",C.plain_position(v.position),"room",round(r,1),"depth",None if d is None else round(d),v.brain.state,"off",C.NO_WAY in v.brain._business,[str(q[2]) if len(q)>2 else q[0] for q in v.plan][:4],"crosses",repr(land_crossing(w,v.position,v.plan))[:60])
    if v.done: break
print("dry minutes",dry); print([x for x in v.story][-6:])
