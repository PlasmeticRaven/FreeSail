import sys; sys.path[:0]=["/scratch","."]
import ph221x as X
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail import units
from freesail.world.geo import bearing_and_distance
import freesail.world.captains as C
sf=load_scenario("data/scenarios/captive.yaml"); w=make_scenario_world(sf); begin(w,sf); f=open(sys.argv[1],"w"); n=0; ag={}; an={}
while w.clock.tick<30*3600:
    w.run(300); t=w.clock.tick
    for x in w.log[n:]:
        if any(k in x.text for k in ("company","gone down","taken the ground","anchor")): print(t,x.kind,x.text[:200],file=f)
    n=len(w.log)
    for h in w.hulls.values():
        if h.ship.name=="Amazon":
            m=globals().get("M",0)
            for x in h.log[m:]:
                if x.kind.startswith(("captain.state","prize","squadron","person")) or x.kind=="station.lost" or (x.kind=="station.kept" and "not in sight" in x.text): print(t,"   HERS",x.kind,x.text[:180],file=f)
            globals()["M"]=len(h.log)
    for h in w.hulls.values():
        nm=h.ship.name
        if h.ship.extra.get("aground") and nm not in ag: ag[nm]=t; print(t,nm,"AGROUND",C.plain_position(h.position),file=f)
        if h.at_anchor and nm not in an: an[nm]=t; print(t,nm,"AT ANCHOR",C.plain_position(h.position),file=f)
        if t%3600==0: print(t,"##",nm,h.captain.state if h.captain else None,C.plain_position(h.position),"room",round(w.chart.coast_distance(h.position)[0]/1852,2),file=f)
    f.flush()
print("END aground",ag,"anchored",an); print("END aground",ag,"anchored",an,file=f)
