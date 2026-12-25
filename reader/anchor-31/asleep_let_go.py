# ruff: noqa
"""Asleep in company from the start, her captor stands in for Falmouth: let go by the rule while asleep. Is she on the sea, and does she get in?"""
from company import start, prize
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
w=start(49.98,-4.99,wind=(200.0,16.0),when="1805-06-12T04:00"); h=prize(w); v=h.vessel; N=units.NAUTICAL_MILE; road=w.dealings.ports["falmouth"].outer_road.position
w.scenario.crewed={"range_nm":-2.0}; w.submit("steer north"); last=None
while w.clock.tick<5*3600:
    w.run(60); k=(h.awake,v.state,v.done,bool(v.squadron),v in w.vessels.vessels)
    if k!=last: print(w.clock.tick,"awake,state,done,in set,on the sea",k,"road %.1f"%(bd(v.position,road)[1]/N),[(p[0],str(p[-1])[:24]) for p in v.plan][:5],flush=True); last=k
    if v.done: break
print("told",[(e.tick,e.text) for e in w.log if e.kind.startswith(("squadron","prize.")) and e.tick>121],"court",(v.prize or {}).get("court_due"))
