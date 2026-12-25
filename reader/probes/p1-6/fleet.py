import pathlib,math,collections
from freesail.ship.loader import load_ship
from freesail.physics.motion import Particulars
from freesail.api import viewer_ships as V, queries
rows=[]; cal=collections.defaultdict(set)
for f in sorted(pathlib.Path("data/ships").glob("*.yaml")):
    try: s=load_ship(str(f))
    except Exception as e: print("skip",f.name,type(e).__name__,str(e)[:60]); continue
    p=Particulars.of(s); g=V.drawing(s); sp=s.hull.spec
    rows.append((s.rig if hasattr(s,"rig") else g.get("rig"),f.name,p.length_m,sp.beam_m,round(sp.displacement_kg/1000),sp.gm_m,p.roll_period_s,round(p.roll_period_s/.5)*.5,len(s.guns)))
    d={q["id"]:q for q in g["guns"]}
    for q in s.guns.values():
        x=d[q.id]; cal[(x["kind"],x.get("length_m"),x.get("breech_m"),x.get("muzzle_m"))].add((q.pounder,V._smoke(s,q.id)))
for r in rows: print("%-22s L %5.1f B %5.1f disp %5dt GM %.2f T %.2f served %.1f guns %d"%(r[1],r[2],r[3],r[4],r[5],r[6],r[7],r[8]))
print("gun outsides served:",len(cal)," that name more than one calibre:",{k:v for k,v in cal.items() if len({a for a,_ in v})>1})
sm=collections.defaultdict(set)
for k,v in cal.items():
    for a,b in v: sm[(k[0],b)].add(a)
print("smoke -> calibres",dict(sorted(sm.items(),key=str)))
g=V.drawing(load_ship("data/ships/frigate-36.yaml")); print("hull keys",list(g["hull"]),"station0",str(g["hull"].get("stations"))[:300]); print("a gun",g["guns"][0],"sail",{k:v for k,v in g["sails"][0].items() if k!="corners_m"})
