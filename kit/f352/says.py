"""M1: each road's sentence against its figure. python3 says.py ROOT"""
import sys,re,glob,yaml
W={w:i for i,w in enumerate("nought one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
W|={"thirty":30,"forty":40,"fifty":50,"sixty":60}
for t,v in (("twenty",20),("thirty",30),("forty",40),("fifty",50),("sixty",60)):
    for u,k in list(W.items())[1:10]: W[f"{t}-{u}"]=v+k
U={"fathom":1.0,"braza":1.6718/1.8288,"brasse":1.624/1.8288,"passa":1.0}
num=r"(?:"+"|".join(sorted(W,key=len,reverse=True))+r")"
part=rf"({num})(?:( and a half)|( and a quarter)|( and three quarters))?"
pat=re.compile(rf"\b{part}(?:(?:,? (?:to|or|and)|,) {part})?(?:(?:,? (?:to|or|and)|,) {part})? (fathom|braza|brasse|passa)s?\b",re.I)
def val(w,h,q,t): return W[w.lower()]+(.5 if h else .25 if q else .75 if t else 0)
bad=n=none=0
for f in sorted(glob.glob(sys.argv[1]+"/data/charts/features/*.yaml")):
    for x in yaml.safe_load(open(f,encoding="utf-8"))["features"]:
        if x["kind"] not in("anchorage","road") or x.get("depth_fathoms") is None: continue
        got=[]
        for m in pat.finditer(x.get("says") or ""):
            g=m.groups(); k=U[g[-1].lower()]; v=[val(*g[i:i+4])*k for i in(0,4,8) if g[i]]; got.append((min(v),max(v),m.group(0)))
        if not got: none+=1; continue
        n+=1; d=float(x["depth_fathoms"])
        if not any(a-.5<=d<=b+.5 for a,b,_ in got): bad+=1; print(x["id"],"figure",d,"| says",[g[2] for g in got],"|",x["says"][:230])
print(n,"roads whose sentence gives a depth;",none,"give none;",bad,"apart")
