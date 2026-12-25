import sys, random
sys.path.insert(0,"/scratch")
import hl; from hl import *; import g170
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.brains import _plan_of_legs
from collections import Counter
for reg in sys.argv[1:]:
    a,b,c,d=BOX[reg]; w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":(a+b)/2,"lon_deg":(c+d)/2},region=reg))
    pl=C.Planner(w); r=random.Random(170); st=[]
    while len(st)<12:
        p=Position(round(r.uniform(a,b),1),round(r.uniform(c,d),1))
        try:
            if sea(w.chart,p,20,5*NM): st.append(p)
        except Exception: pass
    ps=[p for p in w.dealings.ports.values() if a<=p.anchorage.position.lat_deg<=b and c<=p.anchorage.position.lon_deg<=d and w.chart.depth_at(p.anchorage.position) is not None]
    bad=Counter(); n=0; mended=0
    for p in ps:
        for s in st:
            n+=1; plan=_plan_of_legs(pl.legs_for(C.read_intent(w,f"bound for {p.name}"),s,""))
            if land_crossing(w,s,plan):
                bad[p.id]+=1; e=next(q[1] for q in ([l for l in plan if len(l)>2 and str(l[2]) in [k.words for k in pl._port_track(p,"from_sea")]] or [("to",p.outer_road.position)]))
                m,_=g170.way(pl,s,e); mended+= m is not None and not crosses(w,s,m,e)
    print(reg,"ports",len(ps),"plans",n,"refused",sum(bad.values()),f"{100*sum(bad.values())/n:.0f}%",dict(bad),"a way to the port's first mark found by the grid",mended,"starts",[(s.lat_deg,s.lon_deg) for s in st])
