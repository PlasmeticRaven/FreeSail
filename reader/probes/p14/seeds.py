import sys,os,collections; sys.path[:0]=[".","tests"]
src=open("/tmp/probes/p10/seeds.py").read().split("put=B.Business._put")[0]; exec(src)
put=B.Business._put; log=[]
def p2(self,kind,*a,**k):
    v=put(self,kind,*a,**k); log.append((kind,v is not None,k.get("departing") or "edge",a[4])); return v
B.Business._put=p2
a,b_=map(int,sys.argv[1:3]); T=collections.Counter(); R=collections.Counter(); H=collections.Counter()
for seed in range(a,b_):
    log.clear(); w=make_world(seed,"data/ships/topsail-schooner.yaml",Scenario(ports=ids,**sc0)); b=w.business
    k=collections.Counter(d.kind for d in b.drawn); T.update(k)
    ms=[(l[2],l[3]) for l in log if l[0]=="trade" and l[1]]; hers=[m for m in ms if "st-malo"==m[0] or "St Malo" in m[1]]
    for l in log:
        if l[0]=="trade" and not l[1]: R[(l[2],l[3])]+=1
    H["in"]+=sum("St Malo" in m[1].split(" to ")[-1] or "bound for St Malo" in m[1] for m in ms); H["out"]+=sum(m[0]=="st-malo" for m in ms); H["pairs"]+=0
    print("seed",seed,dict(k),"tries",sum(l[0]=="trade" for l in log),"HERS",hers,flush=True)
print(os.path.basename(os.getcwd()),dict(T),dict(H)); print("REFUSED",sum(R.values()),R.most_common(40))
