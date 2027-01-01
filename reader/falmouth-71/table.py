# ruff: noqa
"""The two trees beside each other, game by game and in sums."""
import json,glob,sys,collections
from pathlib import Path
D=Path(sys.argv[1]); R={}
for f in D.glob("f?.*.jsonl"):
    for l in open(f): r=json.loads(l); R[(f.name[:2],*map(str,r["game"]))]=r
def v(r): return "-" if r is None else f"{r['how']} {r.get('min','')}m" + (f" [{r['text'].split(', on ')[1][:28]}]" if r.get("text") and ", on " in r["text"] else "")
keys=sorted({k[1:] for k in R}); S=collections.Counter()
for k in keys:
    a,b=R.get(("f0",*k)),R.get(("f1",*k))
    if a and b:
        S[(k[0],k[1],"trunk",a["how"])]+=1; S[(k[0],k[1],"hash",b["how"])]+=1
        if "-v" in sys.argv or a["how"]!=b["how"] or "aground" in (a["how"],b["how"]): print(" ".join(k),"| trunk",v(a),"| hash",v(b), "" if k[0]!="out" else ("SAME" if {x:a.get(x) for x in a if x!='wall'}=={x:b.get(x) for x in b if x!='wall'} else "DIFFERS"))
for k,n in sorted(S.items()): print(k,n)
if any(k[0]=="out" for k in keys): print("out, the same to the whole record:",sum({x:R[("f0",*k)].get(x) for x in R[("f0",*k)] if x!='wall'}=={x:R[("f1",*k)].get(x) for x in R[("f1",*k)] if x!='wall'} for k in keys if k[0]=="out" and ("f0",*k) in R and ("f1",*k) in R),"of",sum(k[0]=="out" for k in keys))
