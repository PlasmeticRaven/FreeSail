"""V68: how many of the drawn things have their top under the land drawn at their place; how many stand on a made rise, how high. By day, from a mile off, sea where found."""
from shot import *
from collections import Counter
D=[f for f in CH.features.values() if M._drawn_kind(f) and f.id not in M.UNDRAWN]; import time; t0=time.time(); sunk=[]; rise=[]; n=0
for f in D:
    if time.time()-t0>100: break
    at=f.position; w=None
    G=V.Ground(at.lat_deg); 
    try: s=V.coast_from(CH,at.lat_deg,at.lon_deg-0.012,1.0,8000.0,0,G,20.0)
    except Exception as e: print("ERR",e); break
    kx=V.M_PER_DEG*math.cos(math.radians(at.lat_deg)); dr=M._Drawn(s["rings"]); g=dr.at(0.0,0.012*kx); n+=1
    S=M.Sight(f,True,False,1.0,M._highest_tide(f),0.5)
    if f.kind in M.DANGERS_OF:
        h=models.head_now(S)[0] if False else (f.height_m or 0)
        if h and g>h: sunk.append((f.id,h,round(g,1)))
    else:
        got=M.drawing_of(S,0.0,0.012*kx,dr.at,dr.earth(0.0,0.012*kx))
        for q in (got or {}).get("solids",[]):
            if q["t"]=="turned" and q["c"] in("land","earth") : rise.append((f.id,round(q["profile"][-1][1]-g),q["c"])); break
print(n,"of",len(D)); print("rocks under the drawn land",len(sunk),sunk[:40]); rise.sort(key=lambda r:-r[1]); print("on a made rise",len(rise),rise[:30])
