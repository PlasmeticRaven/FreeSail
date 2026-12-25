"""Collins's crosses at Dartmouth's mouth laid on the ground, by the two castles and by the whole sheet's fit; beside Imray's places."""
import sys, math; sys.path[:0]=["/tmp/claude-0/s/090418368502/scratchpad/p147/dart","/home/user/wt-h2"]
import numpy as np, os; os.chdir("/home/user/wt-h2")
from fit import CP, fit, c1, xy, lat0, lon0
from freesail.world.chart import load_chart
from freesail.core.world import Position
c=load_chart("channel-mid"); f=c.features
px=lambda u,v: c1(-250+u*950/1400, 550+v*950/1400)
def back(z): return lat0+z.imag/111200, lon0+z.real/(111320*math.cos(math.radians(lat0)))
D,K=f["dartmouth-castle"].position,f["kingswear-castle"].position
print("castles",D,K)
two=[("Dartmouth Castle",px(965,150),(D.lat_deg,D.lon_deg)),("Kingswear Castle",px(925,638),(K.lat_deg,K.lon_deg))]
sw,sl=fit(CP),fit(two)
print("whole: %.3f m/px turned %.1f; castles alone: %.3f m/px turned %.1f"%(abs(sw[0]),math.degrees(np.angle(sw[0])),abs(sl[0]),math.degrees(np.angle(sl[0]))))
B=f["blackstone-dartmouth"].position if "blackstone-dartmouth" in f else None
print([ (k,v.position) for k,v in f.items() if "blackstone" in k or "homestone" in k])
pts=[("six crosses off the point SW of the castle, middle",px(745,284)),("  their outer one",px(743,300)),("  inner W",px(704,268)),("  E end",px(790,290)),("four crosses toward Blackstone Pt",px(432,232)),("cross with a dot, E shore",px(1022,384)),("the dot by it",px(1005,406)),("Ketle cross",px(1205,388)),("Blackstone drawn",px(92,440)),("Blackstone Point",px(135,300)),("13 in the mouth",px(995,300)),("7",px(710,478)),("8 and the anchor",px(612,480)),("5 W",px(455,370)),("5 E",px(662,836)),("crosses off Mill Bay",px(497,1000)),("  next",px(437,1057)),("range line W at castle",px(860,365)),("range line E at castle",px(880,490))]
for n,p in pts:
    r=[]
    for s in (sw,sl):
        q=s[0]*complex(*p).conjugate()+s[1]; r.append(back(q))
    print("%-52s whole %.4f %.4f (%s m) | castles %.4f %.4f (%s m)"%(n,r[0][0],-r[0][1],"%.1f"%c.depth_at(Position(*r[0])),r[1][0],-r[1][1],"%.1f"%c.depth_at(Position(*r[1]))))
