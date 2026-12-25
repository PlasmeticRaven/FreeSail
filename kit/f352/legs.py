import sys,re,yaml; sys.argv=["x"]; exec(open("/tmp/claude-0/s/090418368502/scratchpad/p147/f352/berth.py").read().split("if __name__")[0])
from freesail.world.geo import Position
def pt(w):
    if w in c.features: return c.features[w].position
    a,b,n,e,f,h=re.match(r"(\d+) ([\d.]+) ([NS]) (\d+) ([\d.]+) ([EW])",w).groups()
    return Position((int(a)+float(b)/60)*(1 if n=="N" else -1),(int(e)+float(f)/60)*(1 if h=="E" else -1))
for port in "boulogne cabras villefranche lisbon bougie marsaxlokk scilla milazzo lampedusa lipari santa-cruz-de-la-palma rochefort".split():
    d=yaml.safe_load(open(f"data/ports/{port}.yaml")); A=d["anchorage"]["feature"]; T=d["tracks"]
    for k in("to_sea","from_sea","in"):
        L=[x for x in T[k] if isinstance(x,str)]
        if k=="to_sea" and L[0]!=A: L=[A]+L
        ps=[pt(x) for x in L]
        print(port,k,[round((c.least_depth_along(p,q) or (99,))[0],2) for p,q in zip(ps,ps[1:])])
