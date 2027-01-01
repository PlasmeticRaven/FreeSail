"""V72: every building of the chart close to (a cable off): how much of the ground made under it lies where the chart has water, and how deep; rises and rocks. ROUTE N|all from a tree's root."""
from shot import *; import numpy as np; from functools import partial
def near(f,dx=185.0,tide=1.0,seen=8000.0):
    """the drawing of f as served to a ship dx metres west of it"""
    at=f.position; ky=V.M_PER_DEG; kx=ky*math.cos(math.radians(at.lat_deg)); s=V.coast_from(CH,at.lat_deg,at.lon_deg-dx/kx,tide,seen,0,V.Ground(at.lat_deg),20.0); D=M._Drawn(s["rings"]); S=M.Sight(f,True,False,tide,M._highest_tide(f),0.5)
    a=(S,0.0,dx,D.at,D.earth(0.0,dx)); 
    return (M.drawing_of(*a,partial(D.runs,0.0,dx)) if hasattr(D,"runs") else M.drawing_of(*a)),D,(0.0,dx),kx,ky
def outline(h):
    if "level" in h:
        n=len(h["level"]); r=[1.1*l+h["run"] for l in h["level"]]; r=[min(a,b) for a,b in zip(r,h["shore"])] if "shore" in h else r
        return [(r[i],2*math.pi*i/n) for i in range(n)]
    if h["t"]=="hill": return [(h["reach"],2*math.pi*i/32) for i in range(32)]
    return [(math.hypot(h["size"][0]*math.cos(t),h["size"][1]*math.sin(t)),t) for t in np.arange(32)*math.pi/16]
def over(f,got,kx,ky):
    """of the ground made, the share over water of two metres and more, the area, the farthest out and the deepest there"""
    tot=wet=0; far=deep=0.0; turn=got.get("turn",0.0)
    for h in got["solids"]:
        if not(h["t"]=="hill" or (h["t"]=="crag" and h["z"][0]<=0.5)): continue
        for r,t in outline(h):
            for k in range(1,9):
                q=r*(k-.5)/8; w=r*r*(2*k-1)/64; a=t+turn+h.get("turn",0); o=h.get("at",(0,0)); n=q*math.cos(a)+o[0]; e=q*math.sin(a)+o[1]; tot+=w
                try: d=CH.depth_at(Position(f.lat_deg+n/ky,f.lon_deg+e/kx))
                except Exception: d=None
                if d is not None and d>2: wet+=w; far=max(far,q); deep=max(deep,d)
    return (wet/tot if tot else 0, 0, round(far), round(deep,1))
if __name__=="__main__":
    F=[f for f in CH.features.values() if f.kind in M.STRUCTURES and f.id not in M.UNDRAWN and not(f.kind=="light" and not f.lit_in(1805))]; F=[f for f in F if not(f.kind=="light" and f.lit.get("from",0)>1805)]
    rows=[]
    for f in F:
        got,D,at,kx,ky=near(f); K=[h["t"] for h in got["solids"] if h["t"]=="hill" or (h["t"]=="crag" and h["z"][0]<=0.5)]
        if K: rows.append((f.id,"rise" if "hill" in K else "rock",*over(f,got,kx,ky)))
    for kind in ("rise","rock"):
        R=sorted([r for r in rows if r[1]==kind],key=lambda r:-r[2]); print(kind,len(R),"over water by more than 1 in 20:",sum(r[2]>.05 for r in R)); [print("   ",r[0],f"{r[2]:.0%} of it, out to {r[4]} m, {r[5]} m deep") for r in R[:16] if r[2]>.02]
