"""V72: in one game (one salt), the ship closes a mark from seaward; what it stands on and how high, asked as the page asks. ID BEARING GAMES from a tree's root."""
from shot import *; from functools import partial
def kind(got):
    H=[h for h in got["solids"] if h["t"]=="hill"]; R=[h for h in got["solids"] if h["t"]=="crag" and h["z"][0]<=0.5]
    return ("rise "+("cut " if "shore" in H[0] else "whole ")+str(H[0]["z"]) if H else "")+(f"rock {R[0]['z']} {R[0]['size']}" if R else "") or "drawn land"
def low(got): 
    z=[]
    for s in got["solids"]:
        if not M.stands(s) or s["t"]=="crag": continue
        z.append(min(s["z"]) if "z" in s else min(p[1] for p in s["profile"]) if "profile" in s else min(s["a"][2],s["b"][2]))
    return min(z)
if __name__=="__main__":
    k,b,n=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); f=CH.features[k]
    for g in range(n):
        w=world(off(k,b,1.0),datetime(1805,6,14,10,0)); was=None; line=[]
        for d in (3500,2800,2300,2100,1900,1700,1500,1300,1100,1000,926,850,780,700,620,540,460,380,300,240,185,140,92):
            w.own.__dict__["_position"]=destination(f.position,b,d); a=V.what_is_asked(w); I=[s for s in a[6].sights if s.feature.id==k]
            if not I: line.append(f"{d}: not in sight"); continue
            s=V.coast_from(*a) if False else None
            D=None
            served_=V.coast_view(w); D=M._Drawn(served_["rings"]); br,dist=bearing_and_distance(w.position,f.position); N,E=dist*math.cos(math.radians(br)),dist*math.sin(math.radians(br))
            got=min(served_['marks'],key=lambda m:math.hypot(m['at'][0]-N,m['at'][1]-E)); N,E=got['at']; t=(kind(got),round(low(got),1)); near=math.hypot(got['at'][0]-N,got['at'][1]-E)
            if was is None or t[0].split()[0]!=was[0].split()[0] or abs(t[1]-was[1])>1: line.append(f"{d}: {t[0]}; walls' foot {t[1]}; land {D.at(N,E):.1f}")
            was=t
        print(f"game {g}:",*line,sep="\n     ",flush=True)
