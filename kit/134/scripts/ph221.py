"""Fault 221: prize-home as shipped at a seed. Usage (cwd = tree): ph221.py OUTPREFIX SEED [HOURS]"""
import sys, os, json
sys.path.insert(0, os.getcwd())
from freesail import units
NM=units.NAUTICAL_MILE
def go(a):
    out,seed,hours=a
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    from freesail.world.geo import bearing_and_distance
    import freesail.world.captains as C
    sf=load_scenario("data/scenarios/prize-home.yaml")
    sf.scenario.seed=seed if hasattr(sf,"scenario") and hasattr(sf.scenario,"seed") else None
    if hasattr(sf,"seed"): sf.seed=seed
    w=make_scenario_world(sf); begin(w,sf); rows=[]; n=0; lines=[]; first=None; anch=None
    f=open(f"{out}_{seed}.txt","w")
    print("seed",w.seed if hasattr(w,"seed") else "?",file=f)
    while w.clock.tick<hours*3600:
        w.run(60); t=w.clock.tick
        me=w.players if w.players is not None else w.own
        v=w.sea_vessels.find("Deux Frères") if hasattr(w,"sea_vessels") else None
        h=next((x for x in w.hulls.values() if getattr(x.ship,"name","")=="Deux Frères"),None)
        pos=h.position if h is not None else (v.position if v is not None else None)
        for x in w.log[n:]:
            if "Deux Fr" in x.text or x.kind in ("ship.aground","ship.anchored","ship.brought_up") or "gone down" in x.text: print(t,x.kind,"|",x.text[:230],file=f)
        n=len(w.log)
        if anch is None and me.at_anchor and t>3600: anch=t; print(t,"THE AMAZON AT ANCHOR",C.plain_position(me.position),file=f)
        if pos is None: print(t,"no prize in the sea",file=f); break
        d=w.chart.depth_at(pos); r=w.chart.coast_distance(pos); r=99 if r is None else r[0]/NM
        ag=bool((getattr(h.ship,"extra",None) or {}).get("aground")) if h is not None else (d is not None and d<0)
        cap=getattr(h,"captain",None) if h is not None else getattr(v,"brain",None)
        st=getattr(cap,"state",None); at=bool(getattr(h,"at_anchor",False)) if h is not None else None
        if ag and first is None: first=t; print(t,"THE PRIZE AGROUND",C.plain_position(pos),"depth",None if d is None else round(d,1),file=f)
        if t%600==0 or (ag and first==t):
            b,s=bearing_and_distance(me.position,pos)
            print(t,"near" if h is not None else "far",st,"anchored" if at else "","kn",round(units.ms_to_knots(getattr(h.ship.dyn,"speed",0.0) if h is not None and hasattr(h.ship,"dyn") else 0),1) if h is not None else v.speed_kn,C.plain_position(pos),"depth",None if d is None else round(d,1),"room nm",round(r,2),"from Amazon",round(b),round(s/NM,2),"AGROUND" if ag else "","| Amazon",me.captain.state if me.captain else None,"anchor" if me.at_anchor else "",[str(q)[:70] for q in (v.plan[:1] if v is not None else [])],file=f)
        f.flush()
    print("END",w.clock.tick,"first aground",first,"Amazon anchored",anch,file=f); f.close()
    return seed,first,anch
if __name__=="__main__":
    print(go((sys.argv[1],int(sys.argv[2]),float(sys.argv[3]) if len(sys.argv)>3 else 12.0)))
