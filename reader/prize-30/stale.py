# ruff: noqa
"""A ship (no prize) let go from a convoy with her marks laid, put to sleep, sailed past those marks,
and planned for again asleep. python stale.py <hours asleep>: the plan her far brain lays, from where she is."""
import sys
from freesail import units
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance as bd
N=units.NAUTICAL_MILE; TO=sys.argv[2] if len(sys.argv)>2 else "Plymouth"
sf=load_scenario("data/scenarios/convoy-six.yaml"); sc=sf.scenario; sc.business="off"; sc.wind_from_deg,sc.wind_speed_kn=270.0,16.0
sc.ships=[s for s in sc.ships if s["id"]!="vengeur"]
w=make_scenario_world(sf); begin(w,sf); w.run(60); sq=w.squadrons.sets[0]
v=next(x for x in w.vessels.vessels if x.name=="Nancy")
def go(o):
    e=w.world_order(o,"the reader"); print(o,"->",e.data.get("result"),e.text[:140])
def plan(): return [(k[0],str(k[-1])[:34],round(bd(v.position,k[1])[1]/N,1) if k[0]=="to" else "") for k in v.plan]
go(f'ship "Nancy": intent bound for {TO}'); w.scenario.crewed={"range_nm":50.0}; w.run(300)
h=v.crew; print("awake",h.awake,h.captain.state)
go(f'squadron "{sq.name}": detach Nancy'); w.run(600); c=h.captain
print("captain",c.state,"marks",[l.words for l in c.legs],"at",c.leg_i,"let go",c._business.get("from_company"))
w.scenario.crewed={"range_nm":-2.0}; w.run(120); print("asleep",not h.awake,"plan",plan())
for i in range(int(float(sys.argv[1]))): w.run(3600); print("  after",i+1,"h",v.state,v.done,plan())
for o in (f'ship "Nancy": order make for Falmouth',f'ship "Nancy": order carry on',f'ship "Nancy": intent bound for Brest',f'ship "Nancy": intent bound for {TO}',):
    go(o); w.run(120); print("    plan",plan())
