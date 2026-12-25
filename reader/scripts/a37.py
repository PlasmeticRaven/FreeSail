import json,glob,collections,sys
R=[json.loads(l) for f in glob.glob(sys.argv[1]) for l in open(f) if l.strip().endswith("}")]
print(len(R)); print("exc",[r for r in R if "exc" in r][:5], sum("exc" in r for r in R))
print("q/r/off",collections.Counter((r.get("q"),r.get("r"),r.get("off")) for r in R))
A=[r for r in R if r.get("q") and not r.get("off") and "kinds" in r]
def cls(r):
    ks=[k for k in r["kinds"]]
    if not ks: return "NO HANDLE: "+r["said"][:60]
    k=ks[0]
    return k[:50] if not k.startswith("ERR") else "ERR "+k.split()[1]
c=collections.Counter(cls(r) for r in A); print(c.most_common(60))
print("DECK",[r["t"] for r in A if r.get("deck")][:20])
bad=[r for r in A if not cls(r).startswith("query.")]
g=collections.defaultdict(list)
for r in bad: g[cls(r)].append(r)
for k,x in g.items():
    print("##",k,len(x))
    for r in x[:14]: print("   ",r["why"],"|",r["t"][:90],"|",r["said"][:150].replace("\n"," "))
