"""V68: where round each burning light and each building the drawn land by day stands before it, by her masthead's eye and the deck's: how often a thing behind a hill is served, by day and by night."""
from shot import *; import numpy as np
def line(rings,n,e,z,eye):
    D=M._Drawn(rings); d=math.hypot(n,e); worst=-9e9
    for k in range(1,120):
        t=k/120; 
        if t*d<40 or (1-t)*d<60: continue
        h=D.at(n*t,e*t)
        if h<=0: continue
        drop=(t*d)**2/(2*6371000*1.16); full=d**2/(2*6371000*1.16)
        ray=eye+((z-full)-eye)*t; worst=max(worst,h-drop-ray)
    return worst
def sea(p): 
    try: q=CH.depth_at(p); return q is not None and q>8
    except Exception: return False
if __name__=="__main__":
    out=[]
    L=[f for f in CH.features.values() if f.kind=="light" and f.lit_in(1805)]; n=int(sys.argv[1]); L=L[n::4]
    for f in L:
        for nm in (.9,1.8,4.0,7.0):
            for b in range(0,360,30):
                p=destination(f.position,b,nm*1852)
                if not sea(p): continue
                w=world(p,datetime(1805,6,14,11,0)); s=served(w); br,d=bearing_and_distance(p,f.position)
                N,E=d*math.cos(math.radians(br)),d*math.sin(math.radians(br)); I=f.id in ids(w)
                up=line(s["rings"],N,E,f.height,w.lookout.height_of_eye_m); dk=line(s["rings"],N,E,f.height,6.0)
                if up>0 or dk>0: print(f"{f.id:26s} {nm} miles, she {b:3d} of it, at {p.lat_deg:.4f} {p.lon_deg:.4f}: land over the line by {up:.0f} m from aloft, {dk:.0f} from the deck; served by day {I}",flush=True)
