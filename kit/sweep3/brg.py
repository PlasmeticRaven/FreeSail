import sys; A=sys.argv[1:]; sys.argv=["x"]; exec(open("/KIT/sweep3/berth.py").read().split("if __name__")[0]); sys.path.insert(0,"/KIT/sweep3")
from places import P as NEW
from freesail.world.geo import Position
import re
for a in A:
    port,*ids=a.split(":"); la,lo,_=NEW[port]; p=Position(la,lo); print(port, c.depth_at(p)/FM, "shore",(c.coast_distance(p) or (9e9,0))[0])
    for i in ids:
        for f in c.features.values():
            if re.search(i,f.id): b,m=bd(p,f.position); print("   ",f.id,f.kind,f"{b:.0f} {P(b)} {m:.0f} m {m/1852:.2f} nm")
