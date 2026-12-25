import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import parse_position as pp
import freesail.world.captains as C
sf=load_scenario("data/scenarios/dispatches-falmouth.yaml"); w=make_scenario_world(sf,seed=1); begin(w,sf); P=C.Planner(w)
for q in ("50 21.4 N 4 07.6 W","50 20.7 N 4 07.6 W","50 20.6 N 4 10.0 W","50 20.6 N 4 07.7 W","50 19.3 N 4 13.5 W","50 09.6 N 5 01.6 W","50 10.0 N 5 02.8 W"):
    p=P.port_of_the_water(pp(q)); s=sorted(w.chart.nearby(pp(q),3*1852,("headland","island","rock","town","castle")),key=lambda f:C.bearing_and_distance(pp(q),f.position)[1])[:2]
    print(q,p and p.id,[(f.name,round(C.bearing_and_distance(pp(q),f.position)[1]/1852,1)) for f in s])
