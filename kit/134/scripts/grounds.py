"""Truth 7b_106's kind: from every fishing ground of every region (its centre, its four station marks and the
middles between them), the plan home to the port the business gives it; and from every cruiser's station, the
plan to the nearest port of her nation. What the far captain's own `_plan` answers. Usage (cwd = tree): grounds.py OUT.jsonl"""
import sys, os, json, math
sys.path.insert(0, os.getcwd()); sys.path.insert(0,"/scratch")
from multiprocessing import Pool
import yaml
from freesail import units
NM=units.NAUTICAL_MILE
def go(a):
    reg,b=a; out=[]
    import standoff_far as F, freesail.world.captains as C, freesail.world.brains as B
    from freesail.world.business import Business
    from freesail.world.geo import Position, bearing_and_distance, destination
    from freesail.world.ships import vessel_from_spec, land_crossing
    try: w=F.world(reg,b,270.0,10.0)
    except Exception as e: return [{"reg":reg,"err":repr(e)[:200]}]
    ch=w.chart; biz=Business(w,1.0); biz.region=reg; biz.bounds=(b["south"],b["north"],b["west"],b["east"])
    jobs=[]
    try:
        from freesail.world import fishing
        G=biz.grounds(); jobs+=[("fish",f"fish on {f.name} for 2 hours from {h.name}",f"run home to {h.name}",f.name,h) for f,h in G]
        goods=set(biz.data["fishing"]["goods"]); homes=[p for p in biz.ports() if goods&set(p.market.goods)]
        for g in fishing.grounds(w):
            if g.name in {f.name for f,_ in G} or not biz.inside(g.position) or not homes: continue
            h=min(homes,key=lambda p:bearing_and_distance(g.position,p.outer_road.position)[1])
            jobs.append(("ground named",f"fish on {g.name} for 2 hours from {h.name}",f"run home to {h.name}",g.name,h))
    except Exception as e: out.append({"reg":reg,"err":"grounds "+repr(e)[:200]})
    raw=yaml.safe_load((C.CAPTAINS_DIR/"cruiser.yaml").read_text())
    for nat,es in (raw.get("stations") or {}).items():
        for e in es or []:
            f=ch.find_feature(str(e["place"]))
            if f is None or not biz.inside(f.position): continue
            mine=[p for p in w.dealings.ports.values() if p.nation==nat] or list(w.dealings.ports.values())
            h=min(mine,key=lambda p:bearing_and_distance(f.position,p.anchorage.position)[1])
            jobs.append(("station",f"keep the station off {f.name} within {float(e.get('within_nm',10)):g} miles",f"bound for {h.name}",f.name,h))
    for kind,words,home,name,h in jobs:
        try:
            s0=h.outer_road.position; w.vessels.vessels=[]
            v=vessel_from_spec(w,{"description":"smack","name":"Hope","nation":h.nation or "britain","position":s0,"goal":"bound for "+C.plain_position(s0),"intent":"bound for "+C.plain_position(s0)},1)
            v.brain.set_intent(words); m0=v.brain._station_mark(); assert m0 is not None, "no mark"
            marks=[l[1] for l in B._station_square(m0,v.brain.intent.radius_nm)]; mids=[m0]
        except Exception as e: out.append({"reg":reg,"kind":kind,"ground":name,"err":repr(e)[:160]}); continue
        for what,at in [("mark",m) for m in marks]+[("mid",m) for m in mids]:
            w.clock.tick=0; w.vessels.vessels=[]
            d=ch.depth_at(at); c=ch.coast_distance(at)
            rec={"reg":reg,"kind":kind,"ground":name,"home":h.name,"what":what,"at":(round(at.lat_deg,4),round(at.lon_deg,4)),"depth":None if d is None else round(d,1),"coast":None if c is None else round(c[0]/NM,2)}
            try:
                s=h.outer_road.position
                v=vessel_from_spec(w,{"description":"smack" if kind=="fish" else "brig-sloop","name":"Hope","nation":h.nation if h.nation else "britain","position":s,"goal":"bound for "+C.plain_position(s),"intent":"bound for "+C.plain_position(s)},1)
                w.vessels.add(v); v.position=at; v.brain._departing=""; v.brain.state="on passage"; v.plan=[]
                v.brain.set_intent(home)
                said=v.brain._plan()
                rec|={"refused":said,"plan":[str(q[2]) if len(q)>2 else q[0] for q in v.plan][:4],"first":C.plain_position(v.plan[0][1]) if v.plan and isinstance(v.plan[0][1],Position) else ""}
                rec["still"]=land_crossing(w,at,v.plan) if not said else ""
            except Exception as e: rec["err"]=repr(e)[:200]
            out.append(rec)
    return out
if __name__=="__main__":
    m=yaml.safe_load(open("data/charts/manifest.yaml")); R=m.get("regions") or m; keys=sys.argv[2:] or [k for k in R if "bounds" in R[k]]
    with open(sys.argv[1],"w") as f, Pool(int(os.environ.get("NPROC","4")),maxtasksperchild=1) as p:
        for o in p.imap_unordered(go,[(k,R[k]["bounds"]) for k in keys]):
            for r in o: f.write(json.dumps(r)+"\n")
            f.flush(); print(o[0]["reg"] if o else "none",len(o),flush=True)
