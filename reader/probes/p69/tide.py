"""V68: what the tide does to what is served: St Malo's water and a tideless one; the land, the buildings and the rocks by the hour; every rock served against the lookout's own sightings."""
from shot import *
def go(pos,region,when,hours,watch,label):
    print("==",label)
    for h in hours:
        w=world(pos,when+timedelta(hours=h),region); w.run(61); s=served(w); I=ids(w); D=M._Drawn(s["rings"]); out=[]
        look={x.feature.id:x.seen_as for x in w.lookout.sightings}
        for k in watch:
            f=CH.features[k]; b,d=bearing_and_distance(w.position,f.position); n,e=d*math.cos(math.radians(b)),d*math.sin(math.radians(b))
            g=D.at(n,e); got=M.drawing_of(I[k],n,e,D.at) if k in I else None
            top=None
            if got:
                zs=[q["z"][1] for q in got["solids"] if "z" in q]+[p[1] for q in got["solids"] if "profile" in q for p in q["profile"]]; top=max(zs) if zs else None
            out.append(f"{k}: {'served top %.1f'%top if top is not None else 'no'} ground {g:.1f} (h {f.height_m} dries {f.dries_m}) lookout {look.get(k)}")
        print(f"  {h:+d}h {w.daylight} tide {w.tide_height_m:.2f}", *out, sep="\n      ",flush=True)
M_=datetime(1805,6,13,9,0); names=[f.id for f in CH.features.values() if M._drawn_kind(f) and f.id not in M.UNDRAWN and abs(f.lat_deg-48.66)<.08 and abs(f.lon_deg+2.05)<.14]
print("about St Malo",names)
go(Position(48.675,-2.06),"atlantic-east",M_,range(0,8,2),names[:12],"St Malo")
med=[f.id for f in CH.features.values() if M._drawn_kind(f) and f.kind in M.DANGERS_OF and f.lat_deg<44 and f.lon_deg>0][:60]; print(len(med),med[:20])
f=CH.features["la-fourmigue-golfe-juan"]; go(off(f.id,180,0.7),"atlantic-east",M_,(0,6),[f.id],"Golfe Juan")
