import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance as bd, parse_position as pp, destination
import freesail.world.captains as C
sf=load_scenario("data/scenarios/dispatches-falmouth.yaml"); w=make_scenario_world(sf,seed=1); begin(w,sf)
ch=w.chart; P=C.Planner(w); port=P._port("falmouth")
M=pp("50 08.5 N 5 01.5 W"); O=port.outer_road.position; A=port.anchorage.position; st=w.position
rock=[f for f in ch.nearby(M,2*1852,("rock","ledge","shoal")) ]
print("start",st,"depth",ch.depth_at(st)); print("near",[(f.name,f.kind,round(bd(M,f.position)[1]/185.2,1)) for f in rock])
def line(n,a,b):
    br,d=bd(a,b); k=int(d//20); ds=[(ch.depth_at(destination(a,br,i*20.0)),i*20) for i in range(k+1)]
    lo=min(ds); print(n,"bearing",round(br,1),"dist nm",round(d/1852,2),"least",round(lo[0],1),"at",lo[1],"m; under 6 m from",[x[1] for x in ds if x[0]<6][:1],[x[1] for x in ds if x[0]<6][-1:]," dangers within a cable:",[(f.name,round(o)) for f,o,x in ch.line_passes(a,b,185.2) if x])
for n,a,b in (("start-mark",st,M),("start-carrick",st,A),("start-outer",st,O),("carrick-mark",A,M),("mark-outer",M,O),("carrick-outer",A,O),("mark-50 00/4 57",M,pp("50 00 N 4 57 W")),("start-49.52",st,pp("50 06.2 N 5 01.8 W"))): line(n,a,b)
print("pilot course",port.pilot.course_out_deg, "wind",w.captain and [w.captain.intent.words], C.Perception.read(w).wind_from_deg, C.Perception.read(w).wind_kn)
line("carrick on 169",A,destination(A,169,bd(A,O)[1]))
f=ch.feature("carrick-road"); print(A,O)
