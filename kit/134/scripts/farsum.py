import json,sys
from collections import defaultdict
R=[json.loads(l) for l in open("/scratch/so_far_all.jsonl")]
P=defaultdict(dict)
for r in R: P[(r["reg"],r["how"],r["wind"],r["kn"],tuple(r["from"]),r["port"])][r["tree"]]=r
P={k:p for k,p in P.items() if len(p)==2}
g=[p["guard"] for p in P.values()]; t=[p["trunk"] for p in P.values()]
print("pairs",len(P),"regions",len({k[0] for k in P}),"errors",sum("err" in r for r in R),"starts nm",min(r["room0"] for r in g),max(r["room0"] for r in g))
for how,kn in (("on",34.0),("on",16.0),("along",34.0),("along2",34.0)):
    A=[p for k,p in P.items() if k[1]==how and k[3]==kn]; print(how,kn,"runs",len(A),"trunk over land",sum(p["trunk"]["cross_min"]>0 for p in A),"guard",sum(p["guard"]["cross_min"]>0 for p in A),"trunk minutes",sum(p["trunk"]["cross_min"] for p in A),"guard minutes",sum(p["guard"]["cross_min"] for p in A))
print("trunk over land",sum(r["cross_min"]>0 for r in t),"min",sum(r["cross_min"] for r in t),"guard",sum(r["cross_min"]>0 for r in g),"min",sum(r["cross_min"] for r in g))
print("way at once by nearer berth",sum(not r["no_way"] for r in g),"stood off",sum(r["no_way"] for r in g),"all 8 h",sum(r["off_h"]>=7.9 for r in g))
off=[r for r in g if r["off_h"]>0]; lim=lambda r:min(.8*r["room0"],6.0)
print("while off, under min(4/5,6nm) by >.05:",[(r["reg"],r["port"],r["how"],r["kn"],r["room0"],r["least_off"]) for r in off if r["least_off"]<lim(r)-0.05])
print("ratios low",sorted((round(r["least_off"]/r["room0"],2),r["reg"],r["room0"],r["least_off"]) for r in off)[:4])
for k,p in P.items():
    if p["guard"]["cross_min"]: print("OVER",k,"guard min",p["guard"]["cross_min"],"off_h",p["guard"]["off_h"],"no_way",p["guard"]["no_way"],"| trunk min",p["trunk"]["cross_min"])
print("worse than trunk",[(k,p["guard"]["cross_min"],p["trunk"]["cross_min"]) for k,p in P.items() if p["guard"]["cross_min"]>p["trunk"]["cross_min"]])
