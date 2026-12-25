"""Fault 170: does "stands off" take a FAR ship away from the land? Region by region, plans
that cross the land, given at sea to her own captain, in winds from the four quarters: the
trunk's `_plan` beside the guard's, the same ship from the same place.
Usage: standoff_far.py OUT.jsonl region ..."""
import sys, os, json, math, random, types, inspect, textwrap
sys.path.insert(0, os.getcwd())
from multiprocessing import Pool
from datetime import datetime
from pathlib import Path
import yaml
from freesail import units
NM=units.NAUTICAL_MILE
S="/scratch"
OLD=Path(S+"/wt_c6edf0d5/freesail/world/brains.py").read_text()
HOURS=float(os.environ.get("HOURS","8")); CASES=int(os.environ.get("CASES","16"))
WINDS=[("on",34.0),("on",16.0),("along",34.0),("along2",34.0)]  # the wind on the nearest shore, and along it either way
CH={}
def old_plan():
    import ast, freesail.world.brains as B
    t=ast.parse(OLD); c=next(n for n in t.body if isinstance(n,ast.ClassDef) and n.name=="FarCaptain")
    f=next(n for n in c.body if isinstance(n,ast.FunctionDef) and n.name=="_plan")
    ns={}; exec(compile(ast.Module([f],[]),"old","exec"),B.__dict__|{},ns); 
    g=ns["_plan"]; return types.FunctionType(g.__code__,B.__dict__,"_plan",g.__defaults__)
def world(reg,b,wd,kn):
    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    return make_world(7,"data/ships/cutter.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=wd,wind_speed_kn=kn,gustiness=0.0,variability=0.0,position={"lat_deg":(b["south"]+b["north"])/2,"lon_deg":(b["west"]+b["east"])/2},region=reg,nation="britain"))
def job(a):
    reg,b,cases=a
    return [r for c in cases for (how,kn) in WINDS for r in one(reg,b,[c],how,kn)]
def one(reg,b,cases,how,kn):
    import freesail.world.captains as C, freesail.world.brains as B
    from freesail.world.geo import Position, bearing_and_distance
    from freesail.world.ships import vessel_from_spec
    global CH
    try:
        if CH.get("reg")!=reg: w=world(reg,b,270.0,10.0); CH={"reg":reg,"ch":w.chart,"w":w}
        brg=CH["ch"].coast_distance(Position(*cases[0][:2]))[1]
        wd=round((brg+{"on":180,"along":90,"along2":270}[how])%360,0)
        w=CH["w"]; w.wind.base_direction=math.radians(wd); w.wind.base_speed=units.knots_to_ms(kn)
        assert getattr(w,"systems",None) is None
    except Exception as e: return [{"reg":reg,"err":repr(e)[:200]}]
    old=old_plan(); out=[]; ch=w.chart
    for (la,lo,port) in cases:
        for tree in ("trunk","guard"):
            w.clock.tick=0; w.vessels.vessels=[]; s=Position(la,lo)
            spec={"description":"merchant brig","name":"Hope","nation":"britain","position":s,"goal":"bound for "+C.plain_position(s),"colours":"shown","intent":"bound for "+C.plain_position(s)}
            try:
                v=vessel_from_spec(w,spec,1); w.vessels.add(v)
                if tree=="trunk": v.brain._plan=types.MethodType(old,v.brain)
                v.brain.set_intent(f"bound for {port}")
                if v.brain.planned is False: v.brain._plan()
            except Exception as e: out.append({"reg":reg,"err":repr(e)[:200],"port":port}); break
            r0=ch.coast_distance(s); room0=r0[0]/NM if r0 else 99; brg=r0[1] if r0 else 0
            rec={"reg":reg,"how":how,"wind":wd,"kn":kn,"from":(la,lo),"port":port,"tree":tree,"room0":round(room0,2),"lee":round(abs((wd-(brg+180)+180)%360-180)),"no_way":bool(v.brain._business.get(getattr(B,"NO_WAY","x"))),"plan0":[str(q[2]) if len(q)>2 else q[0] for q in v.plan][:3]}
            cross=0; least=room0; leasts=room0; shoal=99; tl=0; off_s=0; prev=v.position; one=0
            for t in range(60,int(HOURS*3600)+1,60):
                w.clock.tick=t; v.brain.tick()
                if v.done: break
                v.tick(w,60.0)
                if v.done: break
                nw=B.NO_WAY in v.brain._business if hasattr(B,"NO_WAY") else False
                off_s+=60*nw
                h=None
                dp=ch.depth_at(v.position)
                dry=dp is not None and dp<0
                if (h is not None and h[2]) or dry: cross+=1
                rm=ch.coast_distance(v.position); rm=rm[0]/NM if rm else 99
                if dry: rm=0.0
                if rm<least: least,tl=rm,t
                if nw or tree=="trunk": leasts=min(leasts,rm)
                if dp is not None: shoal=min(shoal,dp)
                one+= rm<1.0
                prev=v.position
            rec|={"cross_min":cross,"least":round(least,2),"least_t":tl,"least_off":round(leasts,2),"shoal":round(shoal,1),"min_within_1nm":one,"off_h":round(off_s/3600,1),"end":C.plain_position(v.position),"end_room":round(rm,1),"state":v.brain.state,"done":v.done}
            out.append(rec)
    return out
def cases_of(a):
    reg,b=a
    import freesail.world.captains as C
    from freesail.world.geo import Position
    from freesail.world.brains import _plan_of_legs
    from freesail.world.ships import land_crossing
    try: w=world(reg,b,270.0,16.0)
    except Exception as e: return reg,b,[],repr(e)[:200]
    pl=C.Planner(w); ch=w.chart; r=random.Random(1700); got=[]; tried=0
    ps=[p for p in w.dealings.ports.values() if b["south"]<=p.anchorage.position.lat_deg<=b["north"] and b["west"]<=p.anchorage.position.lon_deg<=b["east"]]
    n=0
    while len(got)<CASES and n<4000 and tried<900 and ps:
        n+=1; p=Position(round(r.uniform(b["south"],b["north"]),2),round(r.uniform(b["west"],b["east"]),2))
        try: d=ch.depth_at(p); c=ch.coast_distance(p)
        except Exception: continue
        if d is None or d<15 or c is None or not 1.5*NM<=c[0]<=8*NM: continue
        for port in r.sample(ps,min(3,len(ps))):
            tried+=1
            try: plan=_plan_of_legs(pl.legs_for(C.read_intent(w,f"bound for {port.name}"),p,""))
            except Exception: continue
            if land_crossing(w,p,plan): got.append((p.lat_deg,p.lon_deg,port.name)); break
    return reg,b,got,f"tried {tried} plans over {len(ps)} ports"
if __name__=="__main__":
    m=yaml.safe_load(open("data/charts/manifest.yaml")); R=m.get("regions") or m
    regs=[(k,R[k]["bounds"]) for k in (sys.argv[2:] or [k for k in R if k!="salvages"])]
    with open(sys.argv[1],"a") as f, Pool(int(os.environ.get("NPROC","3")),maxtasksperchild=1) as pool:
        jobs=[]
        for reg,b,got,why in pool.imap_unordered(cases_of,regs):
            print(reg,len(got),why,flush=True)
            if got: jobs.append((reg,b,got))
        for out in pool.imap_unordered(job,jobs):
            for r in out: f.write(json.dumps(r)+"\n")
            f.flush(); print("ran",out[0].get("reg") if out else "",flush=True)
    print("done",len(jobs))
