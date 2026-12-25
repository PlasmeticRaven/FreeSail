import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
import standoff_far as F, yaml, freesail.world.captains as C
from freesail.world.geo import Position,destination,bearing_and_distance
from freesail.world.ships import land_crossing
R=yaml.safe_load(open("data/charts/manifest.yaml")); R=R.get("regions") or R
w=F.world("channel-west",R["channel-west"]["bounds"],226.0,34.0); ch=w.chart; pl=C.Planner(w); NM=1852
here=Position(48+24.7/60,-(5+2.7/60)); end=Position(48+31.0/60,-(5+1.8/60))
h=ch.line_shore(here,end,185.2,skip_start_m=185.2,skip_end_m=185.2); print("meets the land at",h and (C.plain_position(h[1]),h[2]))
for off in (0.25,0.3,0.4,0.5,0.6,0.8,1.0):
    m=pl._round_headland(here,end,off,0.1,185.2); L=[here,*[q[1] for q in m],end]
    print(off,[q[0] for q in m],"crosses",land_crossing(w,here,[("to",q[1],q[0]) for q in m]+[("to",end,"end")]) or "clear","least off",[None if (x:=ch.line_shore(a,b,1.5*NM,skip_start_m=185.2,skip_end_m=185.2)) is None else round(0 if x[2] else x[0]/NM,2) for a,b in zip(L,L[1:])],"least depth",[round(ch.least_depth_along(a,b)[0],1) for a,b in zip(L,L[1:])])
