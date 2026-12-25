exec(open("/tmp/claude-0/s/090418368502/scratchpad/p147/f352/berth.py").read().split("if __name__")[0]) if 0 else None
import sys; X=sys.argv[1:]; sys.argv=["x"]; exec(open("/tmp/claude-0/s/090418368502/scratchpad/p147/f352/berth.py").read().split("if __name__")[0])
from freesail.world.geo import Position
la,lo,half,st=float(X[0]),float(X[1]),int(X[2]),int(X[3]); o=Position(la,lo); n=half//st
near=[(f.id,f.position) for f in c.features.values() if bd(o,f.position)[1]<half*1.4]
print("fathoms; N up; step",st,"m; . = land"); lab=[]
for i in range(n,-n-1,-1):
    row=[]
    for j in range(-n,n+1):
        q=Position(la+i*st/111120,lo+j*st/(111320*math.cos(math.radians(la)))); d=c.depth_at(q); s="  . " if d is None or d<=0 else f"{d/FM:4.0f}" if d/FM>=9.95 else f"{d/FM:4.1f}"
        for f,p in near:
            if abs((p.lat_deg-q.lat_deg)*111120)<=st/2 and abs((p.lon_deg-q.lon_deg)*111320*math.cos(math.radians(la)))<=st/2: k=chr(65+len(lab)%26); lab.append(f"{k}={f}"); s=" "*2+k+"*"; break
        row.append(s)
    print("".join(row))
print("; ".join(lab))
