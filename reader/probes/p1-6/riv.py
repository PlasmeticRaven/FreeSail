import sys,numpy as np,base64,random; sys.path[:0]=["."]
from freesail.api import viewer_coast as V
from freesail.world.chart import load_chart
from freesail.world.geo import Position,destination,bearing_and_distance
from freesail.world.regimes import tide_span
from freesail.world.tide import load_tide
ch=load_chart("channel-west"); T=load_tide(); K=60*1852.
A={"Truro river":(50.175,50.262,-5.065,-4.995),"Helford":(50.078,50.112,-5.20,-5.08),"Percuil":(50.142,50.19,-5.02,-4.975),"Penryn":(50.152,50.172,-5.112,-5.06),"Lynher":(50.36,50.405,-4.30,-4.205),"Laira":(50.36,50.39,-4.13,-4.075),"Cattewater":(50.354,50.368,-4.135,-4.095)}
def sheet(own,tide,g):
    return [(r,np.frombuffer(base64.b64decode(r["kinds"]),np.uint8).reshape(r["n"],-1)) for r in V.coast_from(ch,own.lat_deg,own.lon_deg,tide,9000.,0,V.Ground(own.lat_deg,*g),60.)["rings"]]
def drawn(own,rings,p):
    br,di=bearing_and_distance(own,p); no,ea=di*np.cos(np.radians(br)),di*np.sin(np.radians(br))
    for r,k in rings:
        i=int((no-r["mid_m"][0]+r["half_m"])//r["cell_m"]); j=int((ea-r["mid_m"][1]+r["half_m"])//r["cell_m"])
        if 0<=i<r["n"] and 0<=j<r["n"] and not k[i,j]&0x80: return bool(k[i,j])
    return None
P=[Position(50.0971,-5.1529)]; H=tide_span(T,P[0])[1]
for d in(800.,3000.):
    own=destination(P[0],180.,d); rg=random.Random(1); print(sys.argv[1],"my place from",d,"m, 8 placings, drawn:",[drawn(own,sheet(own,H,(rg.uniform(0,400),rg.uniform(0,400))),P[0]) for _ in range(8)])
for nm,(s,n,w,e) in A.items():
    rng=random.Random(7); mid=Position((s+n)/2,(w+e)/2); H=tide_span(T,mid)[1]; own=destination(mid,200.,4200.); o=[]
    pts=[Position(rng.uniform(s,n),rng.uniform(w,e)) for _ in range(500)]
    d=lambda p,a,b:Position(p.lat_deg+a/K,p.lon_deg+b/(K*.64))
    ev={}
    for q,p in enumerate(pts): ev[q]=[ch.elevation_at(d(p,a,b)) or -9 for a in(-60,-30,0,30,60) for b in(-60,-30,0,30,60)]
    for tide in(H,1.0):
        wat=[q for q in ev if max(ev[q])<tide-.05]; sta=[q for q in ev if min(ev[q])>tide+.3]; fl=fw=n1=n2=0
        for g in((13,250),(210,90)):
            rs=sheet(own,tide,g)
            for q in wat:
                x=drawn(own,rs,pts[q]); n1+=x is not None; fl+=bool(x)
            for q in sta:
                x=drawn(own,rs,pts[q]); n2+=x is not None; fw+=x is False
        o.append(f"tide {tide:.1f}: water all about and drawn land {fl}/{n1}; ground standing all about and drawn water {fw}/{n2}")
    print(" ",sys.argv[1],nm,"|"," | ".join(o),flush=True)
