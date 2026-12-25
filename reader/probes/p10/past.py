import sys; sys.path[:0]=[".","tests"]
from types import SimpleNamespace as NS
from freesail.world.chart import load_chart
from freesail.world.ports import load_port, port_files
from freesail.world.captains import Planner, Leg
from freesail.world.brains import _plan_of_legs
from freesail.world.ships import land_crossing, to_first_anchor
c=load_chart("atlantic-east"); w=NS(chart=c,dealings=None); pl=Planner(w); n=0; bad=[]
for k,f in port_files().items():
    p=load_port(f,c); legs=pl._port_track(p,"from_sea"); ap=list(legs)
    if not any(l.kind=="road" for l in legs): legs.append(Leg(p.outer_road.name,p.outer_road.position,"road",1.5,p.id))
    legs+=pl._port_track(p,"in")
    if not any(l.kind=="anchorage" for l in legs): legs.append(Leg(p.anchorage.name,p.anchorage.position,"anchorage",.5,p.id))
    plan=_plan_of_legs(legs); n+=1; s=plan[0][1]
    full,cut=land_crossing(w,s,plan[1:]),land_crossing(w,s,to_first_anchor(plan)[1:])
    if full and not cut: bad.append((k,full))
print("ports",n,"refused only for a leg past her anchor:",bad)
