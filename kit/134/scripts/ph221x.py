"""Fault 221, from a saved game. ph221x.py save SEED TICK | ph221x.py play SEED TAG "order|-" [AT_TICK] [HOURS]
play: from the save at SEED, one world order (or 'signal: ...' as the player's) given at AT_TICK; the prize's own log printed near the land."""
import sys, os
sys.path.insert(0, os.getcwd())
from pathlib import Path
from freesail import units
NM=units.NAUTICAL_MILE; S="/scratch/"
def make(seed):
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    sf=load_scenario("data/scenarios/prize-home.yaml")
    if hasattr(sf,"scenario") and hasattr(sf.scenario,"seed"): sf.scenario.seed=seed
    if hasattr(sf,"seed"): sf.seed=seed
    w=make_scenario_world(sf); begin(w,sf); return w
def prize(w):
    return next((x for x in w.hulls.values() if getattr(x.ship,"name","")=="Deux Frères"),None), w.sea_vessels.find("Deux Frères")
def play(w,out,order,at,hours,quiet=False):
    from freesail.world.geo import bearing_and_distance
    import freesail.world.captains as C
    f=open(out,"w"); n=len(w.log); h,v=prize(w); m=len(h.log) if h else 0; first=anch=brought=None; done=order in("-","")
    while w.clock.tick<hours*3600:
        if not done and w.clock.tick>=at:
            done=True
            for o in order.split(" && "):
                try:
                    e=w.submit(o[8:]) if o.startswith("player: ") else w.world_order(o,"the test"); print(w.clock.tick,"ORDER",o,"->",(e.data or {}).get("result"),e.kind,e.text[:360],file=f)
                except Exception as x: print(w.clock.tick,"ORDER",o,"-> RAISED",repr(x)[:260],file=f)
        w.run(60); t=w.clock.tick; h,v=prize(w); me=w.players if w.players is not None else w.own
        for x in w.log[n:]:
            if "Deux Fr" in x.text or "gone down" in x.text or "ompany" in x.text: print(t,"  AMAZON'S LOG",x.kind,"|",x.text[:260],file=f)
        n=len(w.log)
        if h is not None:
            for x in h.log[m:]:
                if not quiet and any(k in x.kind for k in ("captain","helm","order","ship.","squadron","sail.out","sail.in_st","lookout.land","manoeuvre","evolution","navigation","pilot","station")): print(t,"     hers",x.kind,"|",x.text[:210],file=f)
            m=len(h.log)
        if anch is None and me.at_anchor: anch=t; print(t,"THE AMAZON AT ANCHOR",C.plain_position(me.position),file=f)
        pos=h.position if h is not None else (v.position if v is not None else None)
        if pos is None: print(t,"THE PRIZE GONE FROM THE SEA",file=f); break
        d=w.chart.depth_at(pos); r=w.chart.coast_distance(pos); r=99 if r is None else r[0]/NM; ag=bool(((h.ship.extra if h is not None else {}) or {}).get("aground"))
        if ag and first is None: first=t; print(t,"THE PRIZE AGROUND",C.plain_position(pos),file=f)
        if h is not None and h.at_anchor and brought is None: brought=t; print(t,"THE PRIZE AT ANCHOR",C.plain_position(pos),"depth",round(d or 0,1),file=f)
        if t%600==0:
            b,s=bearing_and_distance(me.position,pos); cap=getattr(h,"captain",None) if h is not None else v.brain
            print(t,"##","near" if h is not None else "far",cap.state if cap else None,"anchored" if h is not None and h.at_anchor else "",C.plain_position(pos),"depth",None if d is None else round(d,1),"room",round(r,2),"from Amazon",round(b),round(s/NM,2),"AGROUND" if ag else "","| Amazon","at anchor" if me.at_anchor else me.captain.state if me.captain else None,file=f)
        f.flush()
    print("END",w.clock.tick,"aground",first,"prize anchored",brought,"Amazon anchored",anch,file=f); f.close(); return first,brought,anch
if __name__=="__main__":
    from freesail.core import replay as R
    if sys.argv[1]=="save":
        seed,tick=int(sys.argv[2]),int(sys.argv[3]); w=make(seed); w.run(tick); R.write_checkpoint(w,Path(f"{S}ph_{seed}_{tick}.checkpoint")); print("saved",seed,w.clock.tick)
    else:
        seed=int(sys.argv[2]); tag=sys.argv[3]; order=sys.argv[4]; at=int(sys.argv[5]) if len(sys.argv)>5 else 0; hours=float(sys.argv[6]) if len(sys.argv)>6 else 13.0
        c=sorted(Path(S).glob(f"ph_{seed}_*.checkpoint"))[-1]; _,w=R.read_checkpoint(c); print(seed,tag,order,play(w,f"{S}phx_{tag}_{seed}.txt",order,at,hours))
