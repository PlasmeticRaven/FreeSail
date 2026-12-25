import sys, math; sys.path[:0]=["/tmp/claude-0/s/090418368502/scratchpad/p147/dart","/home/user/wt-h2"]
import numpy as np, os; os.chdir("/home/user/wt-h2")
from fit import CP, fit, c1, lat0, lon0
from freesail.world.chart import load_chart
from freesail.world.geo import bearing_and_distance as bd
from freesail.core.world import Position
c=load_chart("channel-mid"); f=c.features
p2=lambda u,v: c1(-700+u*950/1400, 950+v*950/1400)
s=fit(CP)
def pos(p):
    q=s[0]*complex(*p).conjugate()+s[1]; return Position(lat0+q.imag/111200, lon0+q.real/(111320*math.cos(math.radians(lat0))))
for n,u,v in [("N end of the ledge's crosses",1170,398),("4 foote",905,600),("the edge on the E line",880,630),("East Ledge, the corner",775,765),("outermost, S",700,908),("Beare Arse",672,1000),("S end",598,1070),("point by Mill Bay",1190,440),("Inner Froward?",1050,800),("point by Beare Arse",790,1060),("Range line's outer end",287,827),("10 on the line",585,585),("anchor in the Roade",402,350),("E line's foot",445,1104)]:
    q=pos(p2(u,v)); print("%-28s %.4f N %.4f W  chart %.1f m"%(n,q.lat_deg,-q.lon_deg,c.depth_at(q)))
for k,v in f.items():
    if abs(v.position.lat_deg-50.333)<.02 and abs(v.position.lon_deg+3.55)<.03: print(k,v.kind,round(v.position.lat_deg,4),round(v.position.lon_deg,4),v.name)
# the drawn shore on the east side: easternmost water per latitude
for la in [50.342,50.340,50.338,50.336,50.335,50.334,50.333,50.332,50.331,50.330,50.328]:
    row=[]; lo=-3.562
    while lo<-3.515:
        d=c.depth_at(Position(la,lo)); 
        if d<0: break
        lo+=.0002
    print(la,"shore at %.4f"%-lo)
