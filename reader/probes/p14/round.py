import sys,os; sys.path[:0]=[".","tests"]
exec(open("/tmp/probes/p10/seeds.py").read().split("put=B.Business._put")[0])
from freesail.world.captains import Planner, read_intent
from freesail.world.brains import _plan_of_legs
from freesail.world.ships import land_crossing
w=make_world(7,"data/ships/topsail-schooner.yaml",Scenario(ports=ids,**(sc0|dict(business="off")))); P=w.ports.ports; pl=Planner(w); R={}
for a in ids:
    for b in ids:
        if a!=b:
            s=P[a].anchorage.position; R[a,b]=not land_crossing(w,s,_plan_of_legs(pl.legs_for(read_intent(w,"bound for "+P[b].name),s,departing=a)))
print(os.path.basename(os.getcwd()),"clear",sum(R.values()),"of",len(R)); print("out clear, home over the land:",[k for k in R if R[k] and not R[k[1],k[0]]])
