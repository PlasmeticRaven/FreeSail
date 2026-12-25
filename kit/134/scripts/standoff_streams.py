"""Fault 170, the reader's hard places: the strong streams and dead lee shores close in, a whole tide
and more (26 h), the wind on the shore, along it, and shifting eight points every four hours."""
import sys, os, json, math, types
sys.path.insert(0,"/scratch"); sys.path.insert(0,os.getcwd())
import standoff_far as F, yaml
from multiprocessing import Pool
from freesail import units
NM=units.NAUTICAL_MILE; HOURS=float(os.environ.get("HOURS","26"))
SPOTS=[("channel-west","the Four",48.45,-4.88,"Dartmouth"),("channel-west","the Fromveur",48.42,-5.02,"Torbay"),("channel-west","the Raz",48.02,-4.86,"Roscoff"),("channel-west","off the Lizard",49.92,-5.20,"Torbay"),("channel-west","Mounts Bay",50.03,-5.45,"Dartmouth"),
("channel-mid","the Race of Alderney",49.72,-2.05,"St Malo"),("channel-mid","off Portland",50.45,-2.45,"St Malo"),("channel-mid","the bay of St Malo",48.80,-2.20,"Weymouth"),
("channel-east","off Dover",51.05,1.35,"Le Havre"),("channel-east","off Beachy Head",50.68,0.25,"Boulogne"),
("strait","the Strait's middle",35.95,-5.60,"Larache"),("strait","off Tarifa",35.97,-5.50,"Cadiz"),("strait","Gibraltar bay's mouth",36.07,-5.38,"Cadiz"),
("sicily","the Faro",38.20,15.60,"Palermo"),("sicily","the Faro's north mouth",38.32,15.70,"Syracuse"),("biscay-north","Quiberon bay",47.45,-2.90,"Brest"),("biscay-south","the bight by Arcachon",44.70,-1.35,"Ferrol"),("gulf-of-lion","off the Rhone",43.28,4.75,"Barcelona")]
def go(sp):
    reg,name,la,lo,port=sp
    import freesail.world.captains as C, freesail.world.brains as B
    from freesail.world.geo import Position, bearing_and_distance, destination
    from freesail.world.ships import vessel_from_spec
    b=yaml.safe_load(open("data/charts/manifest.yaml")); b=(b.get("regions") or b)[reg]["bounds"]
    w=F.world(reg,b,270.0,10.0); ch=w.chart; s=Position(la,lo); out=[]
    r0=ch.coast_distance(s); d0=ch.depth_at(s)
    if d0 is None or d0<5: return [{"spot":name,"err":f"depth {d0}"}]
    import freesail.world.ships as SH
    real=SH.land_crossing
    for how in ("on","along","along2","shifting"):
        for kn in (16.0,34.0):
            wd0=(r0[1]+{"on":180,"along":90,"along2":270,"shifting":180}[how])%360
            w.wind.base_speed=units.knots_to_ms(kn); w.wind.base_direction=math.radians(wd0); w.clock.tick=0; w.vessels.vessels=[]
            SH.land_crossing=lambda *a,**k:""
            v=vessel_from_spec(w,{"description":"merchant brig","name":"Hope","nation":"britain","position":s,"goal":"bound for "+C.plain_position(s),"colours":"shown","intent":"bound for "+C.plain_position(s)},1); w.vessels.add(v)
            # every way refused, so that she only stands off (the port is a name)
            SH.land_crossing=lambda world,start,plan: "crosses the land on the leg to a mark"
            v.brain.set_intent(f"bound for {port}")
            if v.brain.planned is False: v.brain._plan()
            least=r0[0]/NM; t0=0; cross=0; shoal=99; places=[]; tr=[]
            for t in range(60,int(HOURS*3600)+1,60):
                if how=="shifting": w.wind.base_direction=math.radians((wd0+90*(t//14400))%360)
                w.clock.tick=t; v.brain.tick()
                if v.done: break
                v.tick(w,60.0)
                dp=ch.depth_at(v.position); rm=ch.coast_distance(v.position)[0]/NM
                if dp is not None:
                    shoal=min(shoal,dp)
                    if dp<0: cross+=1; rm=0
                if rm<least: least,t0=rm,t
                a=C.plain_position(v.plan[0][1]) if v.plan and v.plan[0][0]=="to" else str(v.plan[:1])
                k=tuple(sorted(str(q[2]) if q[0]=="to" else q[0] for q in v.plan))
                if not places or places[-1][1]!=k: places.append((t,k))
                if t%7200==0: tr.append(round(rm,1))
            out.append({"spot":name,"reg":reg,"how":how,"kn":kn,"room0":round(r0[0]/NM,2),"depth0":round(d0,1),"least":round(least,2),"least_t":t0,"cross":cross,"shoal":round(shoal,1),"room_2h":tr,"places":len(places),"first":places[:3],"state":v.brain.state,"end":C.plain_position(v.position)})
    SH.land_crossing=real
    return out
if __name__=="__main__":
    with open(sys.argv[1],"w") as f, Pool(int(os.environ.get("NPROC","3")),maxtasksperchild=1) as p:
        for o in p.imap_unordered(go,SPOTS):
            for r in o:
                f.write(json.dumps(r)+"\n"); f.flush(); print({k:r[k] for k in r if k not in("first","reg")},flush=True)
