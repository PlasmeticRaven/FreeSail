# the hourly draw, forty more after the peopling, no sailing: how many come of it
import sys,os,collections; sys.path[:0]=[".","tests"]
exec(open("/tmp/probes/p10/seeds.py").read().split("put=B.Business._put")[0])
T=collections.Counter()
for seed in range(1,7):
    w=make_world(seed,"data/ships/topsail-schooner.yaml",Scenario(ports=ids,**sc0)); b=w.business; r=b._rng(); n=len(b.drawn); base=n; f=[]
    for i in range(40):
        k=len(b.drawn); b._trader(in_port=r.random()<.5); g=len(b.drawn)>k; f.append(g)
        if g:
            i_=b.drawn[-1]; T["hers in"]+=str(i_.intent).endswith("St Malo"); T["hers out"]+="road of St Malo" in str(i_.drawn_at if hasattr(i_,"drawn_at") else vars(i_))
    T["made"]+=sum(f); T["made of first 10"]+=sum(f[:10]); T["made of last 20"]+=sum(f[20:])
    print("seed",seed,sum(f[:10]),sum(f[10:20]),sum(f[20:]),"refused pairs",len(b.refused),flush=True)
print(os.path.basename(os.getcwd()),dict(T),"of 240")
