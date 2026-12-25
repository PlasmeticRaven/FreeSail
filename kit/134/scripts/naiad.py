import sys
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world import brains as B
import freesail.world.captains as C
from freesail.world.ships import land_crossing
sf=load_scenario("data/scenarios/blockade.yaml"); w=make_scenario_world(sf); begin(w,sf)
fp=B.FarCaptain._plan
def p(self):
    had=list(self.vessel.plan)
    r=fp(self)
    if self.vessel.name=="Naiad": print(w.clock.tick,"PLAN",repr(r),"had",[(q[0],q[2] if len(q)>2 else '') for q in had],"for",self._business.get("plan_for"),"now",[(q[0],q[2] if len(q)>2 else '') for q in self.vessel.plan][:4],"cycle",self.vessel.cycle)
    return r
B.FarCaptain._plan=p
v=w.sea_vessels.find("Naiad")
for k in range(int(sys.argv[1])):
    w.run(1800); d=w.chart.depth_at(v.position); cd=w.chart.coast_distance(v.position)
    print(w.clock.tick,C.plain_position(v.position),"depth",None if d is None else round(d,1),"coast nm",None if cd is None else round(cd[0]/1852,1),v.detail,v.brain.state if v.brain else None,v.brain.intent.words if v.brain else None,v.done)
