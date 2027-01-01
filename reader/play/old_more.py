"""old_more.py make|read|punt DIR: an enemy not made out; a game with a stand-in seated; the cutter's punt."""
import os,sys,json,glob,shutil,tempfile; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play"); import fight as F
from freesail.core import replay; from freesail.api.session import ship_factory
from freesail.world.geo import bearing_and_distance as bd
c,D=sys.argv[1:3]; os.makedirs(D,exist_ok=True)
if c=="make":
    for n,sc,t in (("first","../../data/scenarios/first-action",20),("cutter","b-cutter",600)):
        w=F.begin(sc); w.run(t); print(n,w.clock.tick,"the deck:",w.submit("what is in sight").text[:200]); replay.save_to_file(w,f"{D}/{n}.json")
if c=="read":
    for n in ("first","cutter","seated"):
        p=f"{D}/{n}.json"
        if not os.path.exists(p): continue
        b=tempfile.mkdtemp()+"/bare.json"; shutil.copy(p,b)
        for q in (p,b):
            try: w,r=replay.load_report(q,ship_factory); print("==",n,"bare" if q==b else "","|",r.how,w.clock.tick,"|",r.words); print("      the deck then:",w.submit("what is in sight").text[:160])
            except Exception as e: print("==",n,"bare" if q==b else "","|",type(e).__name__,str(e)[:1200])
if c=="punt":
    from pathlib import Path
    w0,_=replay.load_report(f"{D}/cutter.json",ship_factory); bs=[b.name for b in w0.ship.spec.boats]
    for b in bs:
        w,r=replay.load_report(f"{D}/cutter.json",ship_factory); print(b,"->",w.submit("go to "+b).text[:160]); w.submit("give way"); w.submit("pull for SE"); v=[]
        for _ in range(5): p=w.position; w.run(300); v.append(round(bd(p,w.position)[1]/300*1.9438,2))
        print("    knots made good, each five minutes:",v,w.submit("the speed").text); e=w.submit("return to the ship"); w.run(1800); print("    ",w.submit("the boat").text,w.followed)
