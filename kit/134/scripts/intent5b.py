"""The design's test of generality, today's baseline: each of the five proving scenarios' starts, her
captain given only `bound for` the port. The scenario's own weather, and four steady winds of 16 kn.
Usage (cwd = tree): intent5.py OUT.jsonl"""
import sys, os, json
sys.path.insert(0, os.getcwd())
from multiprocessing import Pool
from freesail import units
NM=units.NAUTICAL_MILE
S={"strait":"Gibraltar","falmouth-to-corunna":"Corunna","channel-east":"St Peter Port","biscay-south":"Corunna","portugal":"Lisbon"}
HOURS=float(os.environ.get("HOURS","96"))
def go(a):
    name,port,wd=a; rec={"scen":name,"port":port,"wind":wd}
    try:
        from freesail.world.scenarios import load_scenario, make_scenario_world
        import freesail.world.captains as C
        from freesail.world.geo import bearing_and_distance
        import yaml, tempfile
        d=yaml.safe_load(open(f"data/scenarios/{name}.yaml"))
        for k in ("standing_orders","orders","intent","world_orders"): d.pop(k,None)
        if wd is not None:
            d.pop("weather",None); d["wind"]={"from_deg":float(wd),"knots":16.0,"gustiness":0.0,"variability":0.0}
        tmp=f"/scratch/_i5b_{name}_{wd}.yaml"; yaml.safe_dump(d,open(tmp,"w"),sort_keys=False)
        sf=load_scenario(tmp); w=make_scenario_world(sf); rec["wind0"]=[round(units.ms_to_knots(w.wind.base_speed),1),round(__import__("math").degrees(w.wind.base_direction)%360),getattr(w,"systems",None) is not None]
        e=w.world_order(f"captain: intent bound for {port} [reason: a test]","the test"); rec["given"]=e.data.get("result"); rec["said"]=e.text[:160]
        if rec["given"]!="done": return rec
        p=[q for q in w.dealings.ports.values() if q.name.lower().endswith(port.lower())][0]
        n=0; ag=[]; least=99.0; way=0.0; last=w.position; found=[]
        while w.clock.tick<HOURS*3600:
            w.run(300); d=w.chart.depth_at(w.position); way+=bearing_and_distance(last,w.position)[1]/NM; last=w.position
            if d is not None and not w.at_anchor: least=min(least,d)
            for x in w.log[n:]:
                if x.kind=="ship.aground": ag.append(x.tick)
                if "no way round" in x.text or "finds no way" in x.text: found.append((x.tick,x.text[:140]))
            n=len(w.log)
            if ag or (w.at_anchor and w.clock.tick>3600 and bearing_and_distance(w.position,p.anchorage.position)[1]/NM<3.0 and w.captain.state in C.STATES and "anchor" in w.captain.state): break
        off=bearing_and_distance(w.position,p.anchorage.position)[1]/NM; d=w.chart.depth_at(w.position)
        rec|={"t_h":round(w.clock.tick/3600,1),"aground":ag[:1],"anchored":bool(w.at_anchor),"state":w.captain.state,"off_nm":round(off,2),"depth":None if d is None else round(d,1),"least":round(least,1),"way_nm":round(way),"wants_way":found[:2],"end":C.plain_position(w.position),"wind1":[round(units.ms_to_knots(w.wind.base_speed),1),round(__import__("math").degrees(w.wind.base_direction)%360)]}
    except Exception as x:
        import traceback; rec["err"]=traceback.format_exc()[-500:]
    return rec
if __name__=="__main__":
    ONLY=os.environ.get("ONLY","").split(",") if os.environ.get("ONLY") else None
    jobs=[(n,p,wd) for wd in (None,0.0,90.0,180.0,270.0) for n,p in S.items() if not ONLY or n in ONLY]
    with open(sys.argv[1],"w") as f, Pool(int(os.environ.get("NPROC","2")),maxtasksperchild=1) as pool:
        for r in pool.imap_unordered(go,jobs): f.write(json.dumps(r)+"\n"); f.flush(); print(json.dumps(r),flush=True)
