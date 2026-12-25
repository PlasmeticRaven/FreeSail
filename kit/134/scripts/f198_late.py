"""Fault 198's measure, the wider draw: ordinary passages in 21 regions whose plan is CLEAR of the land
(the guard's own reading): a far merchant brig from a random place at sea 3 to 30 miles off the land, bound for
a port within 90 miles, and out of a port the same; four quarters of wind at 16 kn; 24 hours at the most.
The same ship with the reading off ("watch") and on ("act"). Usage (cwd = tree): f198_draw.py OUT.jsonl"""
import sys, os, json, math, random
sys.path.insert(0, os.getcwd()); sys.path.insert(0,"/scratch")
from multiprocessing import Pool
import yaml
from freesail import units
NM=units.NAUTICAL_MILE; HOURS=float(os.environ.get("HOURS","72")); ONLY={(a,tuple(b),c,d) for a,b,c,d in json.load(open("/scratch/f198_late.json"))}; CASES=int(os.environ.get("CASES","6")); KN=float(os.environ.get("KN","16"))
import standoff_far as F
def go(a):
    reg,b=a; out=[]
    import freesail.world.captains as C, f198b, freesail.world.brains as B
    from freesail.world.geo import Position, bearing_and_distance
    from freesail.world.ships import vessel_from_spec, land_crossing
    from freesail.world.brains import _plan_of_legs
    try: w=F.world(reg,b,270.0,KN)
    except Exception as e: return [{"reg":reg,"err":repr(e)[:200]}]
    ch=w.chart; pl=C.Planner(w); r=random.Random(198)
    ps=[p for p in w.dealings.ports.values() if b["south"]<=p.anchorage.position.lat_deg<=b["north"] and b["west"]<=p.anchorage.position.lon_deg<=b["east"]]
    got=[]; n=0
    while ps and len(got)<CASES and n<3000:
        n+=1; p=Position(round(r.uniform(b["south"],b["north"]),2),round(r.uniform(b["west"],b["east"]),2)); port=r.choice(ps)
        d=ch.depth_at(p); c=ch.coast_distance(p)
        if d is None or d<15 or c is None or not 3*NM<=c[0]<=30*NM or bearing_and_distance(p,port.anchorage.position)[1]>90*NM: continue
        try: plan=_plan_of_legs(pl.legs_for(C.read_intent(w,f"bound for {port.name}"),p,""))
        except Exception: continue
        if land_crossing(w,p,plan): continue
        got.append((p,port))
    for p,port in got:
        for wd in (0.0,90.0,180.0,270.0):
            if (reg,(p.lat_deg,p.lon_deg),port.name,wd) not in ONLY: continue
            for mode in ("act",):
                f198b.install(mode); w.wind.base_direction=math.radians(wd); w.clock.tick=0; w.vessels.vessels=[]
                spec={"description":"merchant brig","name":"Hope","nation":"britain","position":p,"goal":"bound for "+C.plain_position(p),"colours":"shown","intent":"bound for "+C.plain_position(p)}
                rec={"reg":reg,"from":(p.lat_deg,p.lon_deg),"port":port.name,"wind":wd,"mode":mode}
                try:
                    v=vessel_from_spec(w,spec,1); w.vessels.add(v); v.brain.set_intent(f"bound for {port.name}")
                    if v.brain.planned is False: v.brain._plan()
                    sh=99.0; t=0
                    for t in range(60,int(HOURS*3600)+1,60):
                        w.clock.tick=t; v.brain.tick()
                        if v.done: break
                        v.tick(w,60.0)
                        if v.done or v.brain.state in ("in port","at anchor"): break
                    q=f198b.REC.get(v.id,{}); rec|={k:(round(x,1) if isinstance(x,float) else x) for k,x in q.items() if k!="name"}
                    rec|={"t_h":round(t/3600,2),"state":v.brain.state,"left_nm":round(bearing_and_distance(v.position,port.anchorage.position)[1]/NM,1),"no_way":bool(getattr(B,"NO_WAY","x") in v.brain._business),"us_near":round(1e6*f198b.COST[1]/max(1,f198b.COST[0])),"us_line":round(1e6*f198b.COST[3]/max(1,f198b.COST[2])),"lines":f198b.COST[2]}
                except Exception as e: rec["err"]=repr(e)[:200]
                out.append(rec)
    return out
if __name__=="__main__":
    m=yaml.safe_load(open("data/charts/manifest.yaml")); R=m.get("regions") or m; keys=sys.argv[2:] or [k for k in R if "bounds" in R[k]]
    with open(sys.argv[1],"w") as f, Pool(int(os.environ.get("NPROC","2")),maxtasksperchild=1) as p:
        for o in p.imap_unordered(go,[(k,R[k]["bounds"]) for k in keys]):
            for r in o: f.write(json.dumps(r)+"\n")
            f.flush(); print(o[0]["reg"] if o else "none",len(o),flush=True)
