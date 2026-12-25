import json,sys
R=[json.loads(l) for l in open(sys.argv[1])]; E=[r for r in R if "err" in r]; R=[r for r in R if "err" not in r]
P={}
for r in R: P.setdefault((r["reg"],tuple(r["from"]),r["port"],r["wind"]),{})[r["mode"]]=r
P={k:v for k,v in P.items() if len(v)==2}
s=lambda m,k:round(sum(v[m].get(k,0) or 0 for v in P.values()))
print("pairs",len(P),"errors",len(E),[e["err"] for e in E][:3])
for m in ("watch","act"):
    print(m,"ships over the land",sum((v[m].get("over",0) or 0)>0 for v in P.values()),"min over",s(m,"over"),"on a beat",s(m,"over_beat"),"laying",s(m,"over_lay"),"| ship-min",s(m,"min"),"beating",s(m,"beat"),"beating<3nm",s(m,"beat_near3"),"<1nm",s(m,"beat_near1"),"| foul beat",s(m,"foul_beat"),"foul lay",s(m,"foul_lay"),"held",s(m,"foul_both"),"| in port",sum(v[m]["state"] in("in port","at anchor") for v in P.values()))
print("ships with the reading foul at some time",sum(v["watch"].get("first_foul") is not None for v in P.values()))
w=[k for k,v in P.items() if (v["act"].get("over",0) or 0)>(v["watch"].get("over",0) or 0)]; print("worse over land",len(w),[(k,P[k]["watch"]["over"],P[k]["act"]["over"]) for k in w][:8])
late=[k for k,v in P.items() if v["watch"]["state"] in("in port","at anchor") and v["act"]["state"] not in("in port","at anchor")]; print("arrived without, not with",len(late),late[:8])
both=[v["act"]["t_h"]-v["watch"]["t_h"] for v in P.values() if all(v[m]["state"] in("in port","at anchor") for m in v)]
if both: both.sort(); print("both arrive",len(both),"later by h: median",both[len(both)//2],"worst",both[-1])
print("us near",sorted(v["act"]["us_near"] for v in P.values())[len(P)//2],"us line median/worst",sorted(v["act"]["us_line"] for v in P.values())[len(P)//2],max(v["act"]["us_line"] for v in P.values()))
