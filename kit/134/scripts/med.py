import sys; sys.path.insert(0,"/scratch")
import hl; from hl import *; import hl2
init("channel-west"); w=hl.W["w"]; pl=C.Planner(w)
g=Position(48+20/60,-(4+50/60))
for s in ((49.8,-5.3),(48.9,-5.6),(49.9,-6.0),(49.3,-5.0),(50.0,-4.6)):
    s=Position(*s); m,why,cyc=trace(pl,s,g); n,how=hl2.mended(pl,s,g,m,why)
    print(s.lat_deg,s.lon_deg,why,cyc,[q[0] for q in m],"crosses:",crosses(w,s,m,g) or "no","->",[q[0] for q in n],how, "rock:",hl2.rock(w.chart,s,n,g))
print("depth at goal", w.chart.depth_at(g))
