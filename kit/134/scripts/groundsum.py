import json,sys,collections
R=[json.loads(l) for l in open(sys.argv[1])]; E=[r for r in R if "err" in r]; R=[r for r in R if "err" not in r]
print("errors",len(E),[ (r["reg"],r.get("ground"),r["err"][:90]) for r in E][:6])
for k in ("fish","ground named","station"):
    q=[r for r in R if r["kind"]==k]; land=[r for r in q if r["depth"] is not None and r["depth"]<0]; sea=[r for r in q if r not in land]
    print(k,"grounds",len({(r["reg"],r["ground"]) for r in q}),"places",len(q),"| over the land",len(land),"refused",sum(bool(r["refused"]) for r in land),"grounds with a place over land",len({(r["reg"],r["ground"]) for r in land}),"| in the water",len(sea),"refused",sum(bool(r["refused"]) for r in sea))
    for (g,h),n in collections.Counter(((r["reg"]+" "+r["ground"]),r["home"]) for r in sea if r["refused"]).most_common(12): print("   sea refused",g,"->",h,n)
