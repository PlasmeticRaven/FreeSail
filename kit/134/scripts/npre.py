"""Run again, on the tree of the cwd, the near-port cases where B of (A,B) wanted a way or was refused. npre.py A B OUT"""
import sys, os, json, math
sys.path.insert(0, os.getcwd()); sys.path.insert(0,"/scratch")
from multiprocessing import Pool
import yaml
NM=1852.0; HOURS=float(os.environ.get("HOURS","12"))
def go(a):
    reg,cases=a; out=[]
    import standoff_far as F, freesail.world.captains as C, freesail.world.brains as B
    from freesail.world.geo import Position, bearing_and_distance
    from freesail.world.ships import vessel_from_spec
    R=yaml.safe_load(open("data/charts/manifest.yaml")); R=R.get("regions") or R
    w=F.world(reg,R[reg]["bounds"],270.0,14.0); ch=w.chart
    for c in cases:
        p=next(p for p in w.dealings.ports.values() if p.name==c["port"]); at=Position(*c["at"]); w.wind.base_direction=math.radians(c["wind"]); w.clock.tick=0; w.vessels.vessels=[]
        rec={k:c[k] for k in ("reg","port","at","wind")}
        try:
            v=vessel_from_spec(w,{"description":"merchant brig","name":"Hope","nation":p.nation or "britain","position":at,"goal":"bound for "+C.plain_position(at),"intent":"bound for "+C.plain_position(at)},1); w.vessels.add(v)
            rec["refuses"]=v.brain.refuses(f"bound for {p.name}"); v.brain.set_intent(f"bound for {p.name}")
            if v.brain.planned is False: v.brain._plan()
            rec["plan"]=[str(q[2]) if len(q)>2 else q[0] for q in v.plan][:6]; over=0; nw=0
            for t in range(60,int(HOURS*3600)+1,60):
                w.clock.tick=t; v.brain.tick()
                if v.done: break
                v.tick(w,60.0); d=ch.depth_at(v.position); over+=d is not None and d<0; nw+=B.NO_WAY in v.brain._business
                if v.brain.state in ("in port","at anchor"): break
            rec|={"over":over,"no_way_min":nw,"state":v.brain.state,"t_h":round(t/3600,2),"left":round(bearing_and_distance(v.position,p.anchorage.position)[1]/NM,1)}
        except Exception as e:
            import traceback; rec["err"]=traceback.format_exc()[-300:]
        out.append(rec)
    return out
if __name__=="__main__":
    A={(r["reg"],r["port"],tuple(r["at"]),r["wind"]):r for r in map(json.loads,open(sys.argv[1])) if "at" in r}
    G={}
    for r in map(json.loads,open(sys.argv[2])):
        if "at" in r and "err" not in r and (r["no_way_min"] or r["refuses"]): G.setdefault(r["reg"],[]).append(r)
    n=0
    with open(sys.argv[3],"w") as f, Pool(int(os.environ.get("NPROC","3"))) as p:
        for o in p.imap_unordered(go,list(G.items())):
            for r in o:
                f.write(json.dumps(r)+"\n"); a=A.get((r["reg"],r["port"],tuple(r["at"]),r["wind"]),{})
                print(r["reg"],r["port"],r["at"],r["wind"],"| trunk",a.get("state"),"over",a.get("over"),a.get("t_h"),"| now",r.get("err") or (r["state"],"over",r["over"],r["t_h"],"nw",r["no_way_min"],r["refuses"],"left",r["left"],r["plan"][:3]),flush=True)
