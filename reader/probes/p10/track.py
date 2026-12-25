import sys; sys.path[:0]=[".","tests","tools"]
import audit_chart as A, os
from types import SimpleNamespace as NS
from freesail.world.ports import load_port, port_files
from freesail.world.captains import Planner
from freesail.world.brains import _plan_of_legs
from freesail.world.ships import approach_plan, land_crossing
from freesail.world.geo import bearing_and_distance as bd, destination as de
from freesail.world.regimes import tide_span
c=A.load_chart(A.CHART_NAME); w=NS(chart=c,dealings=None); p=load_port(port_files()["st-malo"],c)
print(os.path.basename(os.getcwd()),"tide",tide_span(A.T.load_tide(),p.anchorage.position))
i=approach_plan(w,p); o=_plan_of_legs(Planner(w)._port_track(p,"to_sea"))
print("in",[ (l[0],str(l[1]) if len(l)>1 else "") for l in i]); print("in crossing:",land_crossing(w,i[0][1],i[1:]),"| out crossing:",land_crossing(w,p.anchorage.position,o))
for nm,s,pl in (("in",i[0][1],i[1:]),("out",p.anchorage.position,o)):
    a=s
    for l in pl:
        if len(l)<2: continue
        b=l[1]; cr,run=bd(a,b)
        if run<1: continue
        g=c.least_depth_along(a,b); own=min((c.depth_at(de(a,cr,run*k/max(1,int(run/3)))) for k in range(max(1,int(run/3))+1)))
        # beside her: a cable each side
        side=min(c.least_depth_along(de(a,cr+s*90,185.2),de(b,cr+s*90,185.2))[0] for s in(-1,1))
        print(nm,l[0],"%5.0f m course %3.0f least %.2f at %s; mine every 3 m %.2f; a cable either side %.1f; mark's own %.1f; shore %.0f m"%(run,cr,g[0],g[1],own,side,c.depth_at(b),c.nearest_shore(b).distance_m)); a=b
