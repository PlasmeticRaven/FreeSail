"""The reader's measure, drawn afresh: a merchant brig put 2 to 8 miles from a port's outer road in good water
and told to go in; twelve hours, 14 knots from any side. Trees by cwd. Usage: nearport.py OUT.jsonl"""
import sys, os, json, math, random
sys.path.insert(0, os.getcwd()); sys.path.insert(0,"/scratch")
from multiprocessing import Pool
import yaml
from freesail import units
NM=units.NAUTICAL_MILE; HOURS=float(os.environ.get("HOURS","12")); CASES=int(os.environ.get("CASES","3")); SEED=int(os.environ.get("SEED","134"))
def go(a):
    reg,b=a; out=[]
    import standoff_far as F, freesail.world.captains as C, freesail.world.brains as B
    from freesail.world.geo import Position, bearing_and_distance, destination
    from freesail.world.ships import vessel_from_spec
    try: w=F.world(reg,b,270.0,14.0)
    except Exception as e: return [{"reg":reg,"err":repr(e)[:200]}]
    ch=w.chart; r=random.Random(f"{SEED}:{reg}")
    ps=[p for p in w.dealings.ports.values() if b["south"]<=p.anchorage.position.lat_deg<=b["north"] and b["west"]<=p.anchorage.position.lon_deg<=b["east"]]
    for p in ps:
        n=0; k=0
        while k<CASES and n<200:
            n+=1; at=destination(p.outer_road.position,r.uniform(0,360),r.uniform(2,8)*NM); wd=round(r.uniform(0,359))
            d=ch.depth_at(at); c=ch.coast_distance(at)
            if d is None or d<12 or (c is not None and c[0]<0.5*NM): continue
            k+=1; w.wind.base_direction=math.radians(wd); w.clock.tick=0; w.vessels.vessels=[]
            rec={"reg":reg,"port":p.name,"at":(round(at.lat_deg,3),round(at.lon_deg,3)),"wind":wd}
            try:
                v=vessel_from_spec(w,{"description":"merchant brig","name":"Hope","nation":p.nation or "britain","position":at,"goal":"bound for "+C.plain_position(at),"intent":"bound for "+C.plain_position(at)},1)
                w.vessels.add(v)
                rec["refuses"]=v.brain.refuses(f"bound for {p.name}") if hasattr(v.brain,"refuses") else ""
                v.brain.set_intent(f"bound for {p.name}")
                if v.brain.planned is False: v.brain._plan()
                rec["plan"]=[str(q[2]) if len(q)>2 else q[0] for q in v.plan][:6]; over=0; nw=0
                for t in range(60,int(HOURS*3600)+1,60):
                    w.clock.tick=t; v.brain.tick()
                    if v.done: break
                    v.tick(w,60.0); d=ch.depth_at(v.position); over+=d is not None and d<0; nw+=getattr(B,"NO_WAY","x") in v.brain._business
                    if v.brain.state in ("in port","at anchor"): break
                rec|={"over":over,"no_way_min":nw,"state":v.brain.state,"t_h":round(t/3600,2),"left":round(bearing_and_distance(v.position,p.anchorage.position)[1]/NM,1)}
            except Exception as e: rec["err"]=repr(e)[:200]
            out.append(rec)
    return out
if __name__=="__main__":
    m=yaml.safe_load(open("data/charts/manifest.yaml")); R=m.get("regions") or m; keys=sys.argv[2:] or [k for k in R if "bounds" in R[k]]
    with open(sys.argv[1],"w") as f, Pool(int(os.environ.get("NPROC","4")),maxtasksperchild=1) as p:
        for o in p.imap_unordered(go,[(k,R[k]["bounds"]) for k in keys]):
            for r in o: f.write(json.dumps(r)+"\n")
            f.flush()
