"""V69: does a wall hang past the rise it stands on: Dover by the glass from three sides; and for every building on a rise, its farthest corner against the level."""
from shot import *
N=datetime(1805,6,14,10,0)
for b in (150,100,200): w=world(off("dover-castle",b,0.9),N); shot(w,f"dov-{b}",CH.features["dover-castle"].position,"low")
bad=[]; n=0
for f in CH.features.values():
    if f.kind not in M.STRUCTURES or f.id in M.UNDRAWN or (f.kind=="light" and not f.lit_in(1805)): continue
    m=M.drawing_of(M.Sight(f,True,False,1.0,0.0,0.5),1500.0,0.0,lambda a,b:6.0)
    H=[s for s in m["solids"] if s["t"]=="hill"]
    if not H: continue
    n+=1; far=0
    for s in m["solids"]:
        if s["t"]=="hill": continue
        o=s.get("at",[0,0]); r=math.hypot(*o)
        if "pts" in s: r+=max(math.hypot(*p) for p in s["pts"])
        elif "size" in s: r+=math.hypot(s["size"][0]/2,s["size"][1]/2)
        elif "profile" in s: r+=max(p[0] for p in s["profile"])
        far=max(far,r)
    if far>H[0]["edge"]*1.05: bad.append((f.id,round(far),H[0]["edge"],H[0]["reach"]))
print("on a rise",n,"past its level",len(bad),sorted(bad,key=lambda x:x[2]-x[1])[:20])
