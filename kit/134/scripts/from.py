import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
import standoff_far as F, yaml, freesail.world.captains as C
from freesail.world.geo import Position,destination
R=yaml.safe_load(open("data/charts/manifest.yaml")); R=R.get("regions") or R
w=F.world("channel-west",R["channel-west"]["bounds"],226.0,34.0); ch=w.chart; pl=C.Planner(w); NM=1852
for la,lo in ((48+24.7/60,-(5+2.7/60)),(48+24.6/60,-(5+2.3/60))):
    here=Position(la,lo); r0=C._sea_room_m(ch,here)/NM; print("here",C.plain_position(here),"room",round(r0,2),"depth",ch.depth_at(here))
    for b in range(15,75,5):
        row=[]
        for m in (4,6,8,10,12):
            at=destination(here,b,m*NM); h=ch.line_shore(here,at,1.2*NM); lp=[f.name for f,o,x in ch.line_passes(here,at,185.2) if x]; fu=ch.first_under(here,at,10.0)
            row.append((m,"room",round(C._sea_room_m(ch,at)/NM,1),"off",None if h is None else round(0 if h[2] else h[0]/NM,2),lp[:1],None if fu is None else (round(fu[0]/NM,1),round(fu[1],1))))
        print(b,row)
