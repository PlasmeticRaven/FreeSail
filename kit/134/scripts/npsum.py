import json,sys
def L(p): return {(r["reg"],r["port"],tuple(r["at"]),r["wind"]):r for r in map(json.loads,open(p)) if "at" in r}
A,B=L(sys.argv[1]),L(sys.argv[2]); K=[k for k in A if k in B and "err" not in A[k] and "err" not in B[k]]
ok=lambda r:r["state"] in("in port","at anchor") and not r["no_way_min"] or r["state"]=="in port"
print("pairs",len(K),"ports",len({k[1] for k in K}),"errors",sum("err" in r for r in list(A.values())+list(B.values())))
for n,X in(("A",A),("B",B)): print(n,"in port",sum(ok(X[k]) for k in K),"over land ships",sum(X[k]["over"]>0 for k in K),"min",sum(X[k]["over"] for k in K),"wants a way",sum(X[k]["no_way_min"]>0 for k in K),"refused by order",sum(bool(X[k].get("refuses")) for k in K))
lost=[k for k in K if ok(A[k]) and not ok(B[k])]; print("in on A and not on B",len(lost),"gained",sum(ok(B[k]) and not ok(A[k]) for k in K))
for k in lost: print(k,"A over",A[k]["over"],"| B",B[k]["state"],"left",B[k]["left"],"nw",B[k]["no_way_min"],B[k]["refuses"],B[k]["plan"][:3])
