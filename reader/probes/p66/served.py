"""V65: an observed game saved with a ship followed, opened by both roads beside the game played on: what the observer is served while she is followed, after she is let go, and where she has gone down, struck or been sent off since. from a tree's root."""
import sys,json,shutil,tempfile
from pathlib import Path
H=__file__.rsplit("/",1)[0]; sys.path.insert(0,H)
exec(open(H+"/follow.py").read().split("for how in")[0])
from freesail.api import queries
from freesail.world.water import water_of
T=Path(tempfile.mkdtemp()); n=[0]
def served(w):
    s=queries.snapshot(w); s=json.loads(json.dumps(s,default=str,sort_keys=True)); return s
def sky(w):
    try: return [w.submit(o).text[:200] for o in ("what ships are in sight","the glass")]
    except Exception as e: return [type(e).__name__+str(e)[:80]]
def part(a,b,p=""):
    if isinstance(a,dict) and isinstance(b,dict): return [x for k in sorted(set(a)|set(b)) for x in part(a.get(k),b.get(k),p+"/"+k)]
    return [] if a==b else [(p,str(a)[:60],str(b)[:60])]
def state(w): return f"tick {w.clock.tick} own {getattr(w.own.ship,'name','?')!r} followed {w.followed} chart {w.chart is not None} lookout's {getattr(w.lookout,'chart',None) is not None and w.lookout.chart is w.chart} ships {len(served(w).get('ships') or [])} log {w.log.digest()[:8] if hasattr(w.log,'digest') else len(w.log)}"
def three(w,tag,steps):
    n[0]+=1; d=T/str(n[0]); j=d/"j"; j.mkdir(parents=True); replay.save_to_file(w,d/"s.json"); shutil.copy(d/"s.json",j); gs=[("played on",w)]
    for k,g in (("checkpoint",d/"s.json"),("journal",j/"s.json")):
        try: x,r=replay.load_report(g,ship_factory); gs.append((k,x)); 
        except Exception as e: print("  ",tag,k,"LOAD",type(e).__name__,str(e)[:160]); continue
        if r.words: print("  ",k,"says",[q[:150] for q in r.words])
    print("==",tag)
    for name,f in [("at the load",lambda x:None)]+steps:
        base=None
        for k,x in gs:
            try: f(x); s=served(x); line=state(x)
            except Exception as e: print(f"   {name:22s}{k:11s}{type(e).__name__} {str(e)[:110]} tick {x.clock.tick}"); continue
            if base is None: base=s; print(f"   {name:22s}{k:11s}{line}")
            else: diff=part(base,s); print(f"   {name:22s}{k:11s}{line} | served","the same" if not diff else f"PARTS {len(diff)} {diff[:3]}",flush=True)
run=lambda t:(lambda x:x.run(t)); drop=lambda x:x.follow("nobody")
std=[("5 min",run(300)),("follow nobody",drop),("a minute",run(60)),("10 min",run(600))]
def crewed():
    w=make(); w.run(600); w.world_order('ship "Aa": intent patrolling off the Wolf within 4 miles'); return w
def hers(x,name): return next(h for h in x.hulls.values() if h.ship.name==name)
def sink(x,name="Aa"): water_of(hers(x,name).ship).tons=1e5
def strike(x,name="Aa"):
    hers(x,name).vessel.struck=True
if __name__=="__main__":
    what=sys.argv[1]
    if what=="steady":
        for name in ("Aa","Bb"):
            w=crewed(); w.follow(name); w.run(300); three(w,f"{name} followed",std+[("follow her again",lambda x,name=name:x.follow(name)),("a minute ",run(60)),("nobody again",drop),("look at",lambda x:x.look_at("49 42 N 5 12 W")),("a minute  ",run(60))])
    if what=="sunk":
        w=crewed(); w.follow("Aa"); w.run(300); sink(w); w.run(5); print("sunk: followed",w.followed,[h for h in w.hulls]); three(w,"she sank while followed, saved in the same minute",std)
        w=crewed(); w.follow("Aa"); w.run(300); sink(w); w.run(200); three(w,"she sank while followed, saved after",[("a minute",run(60)),("follow nobody",drop),("10 min",run(600))])
        w=crewed(); w.follow("Aa"); w.run(300); strike(w); w.run(70); three(w,"she struck while followed, then saved",std)
    if what=="near":
        import tests.test_observer as O
        w,_=O.observed_world(); print("ships",[v.name for v in w.vessels.vessels]); w.follow("Medusa"); w.run(300); three(w,"the tests' observed world, the Medusa followed, others near",std+[("her again",lambda x:x.follow("Medusa")),("a minute ",run(60))])
    if what=="player":
        from freesail.world.scenarios import load_scenario as L, make_scenario_world as M, begin as B
        for sc in ("squadron","lesson-falmouth"):
            sf=L(f"data/scenarios/{sc}.yaml"); w=M(sf); B(w,sf); w.run(60); w.submit("wear ship"); w.run(45); three(w,f"a player's game, {sc}, saved amid an evolution",[("10 min",run(600))]+([("follow another",lambda x:x.follow("Nimble")),("a minute",run(60)),("home",lambda x:x.follow("Amazon")),("a minute ",run(60))] if sc=="squadron" else []))
    if what=="two":
        w=crewed(); w.world_order('ship "Bb": intent bound for Falmouth'); w.follow("Bb"); w.run(120); w.follow("Aa"); w.run(120); three(w,"two crewed, one followed after the other",std)
        w=crewed(); w.follow("Aa"); w.run(120); w.follow("nobody"); w.run(120); three(w,"let go before the save",[("a minute",run(60)),("10 min",run(600))])
