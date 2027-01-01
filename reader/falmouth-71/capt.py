import json,glob,sys,collections
from pathlib import Path
D=Path(sys.argv[1]); R={}
for f in D.glob("f?.captain.*.jsonl"):
    for l in open(f): r=json.loads(l); R[(f.name[:2],*map(str,r["game"][1:]))]=r
def c(r):
    if r["how"]=="aground": return "aground on the Black Rock" if "Black Rock" in r["text"] else "aground elsewhere"
    if r["anchored"]: return "anchored in Carrick Road" if r["carrick"]<0.8 else "anchored in the mouth or outer road" if r["carrick"]<2.6 else "anchored at sea"
    return "at sea"
S=collections.Counter()
for k in sorted({k[1:] for k in R}):
    a,b=R.get(("f0",*k)),R.get(("f1",*k))
    if a and b: S[k[0],"trunk",c(a)]+=1; S[k[0],"hash",c(b)]+=1; print(*k,"| trunk",c(a),a["carrick"],a["min"],"| hash",c(b),b["carrick"],b["min"],"<<" if c(a)!=c(b) else "")
for k,n in sorted(S.items()): print(*k,n)
