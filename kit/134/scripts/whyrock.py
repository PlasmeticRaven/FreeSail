import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.captains import Planner
import freesail.world.captains as C
sf=load_scenario("data/scenarios/dispatches-falmouth.yaml"); w=make_scenario_world(sf,seed=11); begin(w,sf); w.run(290); c=w.captain
P=Planner(w); O=P.clear
def clear(a,b,*k,**kw):
    r=O(a,b,*k,**kw); print("clear",a,"->",b,k,r,[f.name for f,_,x in w.chart.line_passes(a,b,(k[1] if len(k)>1 else C.DANGER_BERTH_NM)*1852) if x]); return r
P.clear=clear
print("here",w.position,"departing",c._departing, "berth",c._berth_figures(), "inport", P.port_of_the_water(w.position))
L=P.legs_for(c.intent,w.position,c._departing,c._berth_figures())
print([(l.words,l.kind,l.port) for l in L])
