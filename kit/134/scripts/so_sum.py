import json,sys
from collections import defaultdict
R=[json.loads(l) for l in open(sys.argv[1])]; E=[r for r in R if "err" in r]; R=[r for r in R if "err" not in r]
P=defaultdict(dict)
for r in R: P[(r["reg"],r["wind"],r["kn"],tuple(r["from"]),r["port"])][r["tree"]]=r
agg=defaultdict(lambda:[0]*8)
for k,p in P.items():
    if len(p)<2: continue
    t,g=p["trunk"],p["guard"]; a=agg[(k[0],k[2])]; b=agg[("ALL",k[2])]
    for x in (a,b):
        x[0]+=1; x[1]+=t["cross_min"]>0; x[2]+=g["cross_min"]>0; x[3]+=g["least_off"]<g["room0"]-0.3; x[4]+=g["least"]<1; x[5]+=t["least"]<1; x[6]+=g["shoal"]<8; x[7]+=t["shoal"]<8
print("errors",len(E),[e["err"][:100] for e in E[:3]])
print("region kn | runs | trunk over land | guard over land | guard nearer than at the start while off | guard <1nm | trunk <1nm | guard <8 m | trunk <8 m")
for k in sorted(agg): print(k,agg[k])
print("the guard's bad ones:")
for k,p in P.items():
    g=p.get("guard")
    if g and (g["cross_min"] or g["least_off"]<g["room0"]-0.3 or g["shoal"]<8):
        t=p.get("trunk",{})
        print(k,"lee",g["lee"],"room0",g["room0"],"least_off",g["least_off"],"least",g["least"],"@",g["least_t"],"cross",g["cross_min"],"shoal",g["shoal"],"off_h",g["off_h"],"plan0",g["plan0"][:2],"end",g["end"],g["end_room"],g["state"],"| trunk least",t.get("least"),"cross",t.get("cross_min"),"shoal",t.get("shoal"))
