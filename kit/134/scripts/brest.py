import sys; sys.path.insert(0,'.')
from tests.test_prize_court import _frigate_at, FALMOUTH_ROAD
import freesail.world.captains as C
from freesail.world.geo import Position, bearing_and_distance
from freesail.world.ships import land_crossing
from freesail.world.brains import _plan_of_legs
from freesail import units
w=_frigate_at(FALMOUTH_ROAD)
e=w.world_order('ship: a merchant brig "X" of France at 50 07.5 N 5 02 W, bound for Brest'); print(e.text)
e=w.world_order('ship "X": intent bound for Brest'); print(e.data.get("result"),e.text)
pl=C.Planner(w); s=Position(50+7.5/60,-(5+2/60)); it=C.read_intent(w,"bound for Brest")
for dep in ("","falmouth"):
    legs=pl.legs_for(it,s,dep); print(repr(dep),[l.words for l in legs],"| crosses:",land_crossing(w,s,_plan_of_legs(legs)))
print(w.scenario.region, getattr(w.chart,'name',None), list(w.dealings.ports))
