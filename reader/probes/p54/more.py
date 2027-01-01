"""V50: our own answer by night, dark, with a third ship by; a signal of guns alone; a save in the middle; the picture's share within a mile; the officer's door. From a tree's root."""
import sys, json, tempfile
sys.path[:0]=[__file__.rsplit("/",1)[0]]
from pathlib import Path
from night import *
from freesail.api import queries
from freesail.core import replay
from freesail.api.session import ship_factory
which=sys.argv[1]
def L(log,n=0): return [(e.tick,e.kind,e.text[:200]) for e in list(log)[n:] if e.kind.startswith("signal.") or "light" in e.text.lower() and e.kind.startswith("lookout")]
if which=="answer":
    for third in (1.6,2.5,3.6):
        w,c,t=scene(1.9,0,0,third=third); k=c.crew.submit("make the signal to tack"); print("\n== third ship",third,"| she:",k.text[:110])
        for _ in range(14):
            w.run(60)
            if any(e.kind=="signal.read" for e in w.log): break
        n=len(t.crew.log) if t.crew else 0; e=w.submit("answer the signal"); print("OUR ORDER:",e.text); w.run(240); print("ours:",L(w.log)[-4:]); print("she:",L(c.crew.log)[-3:]); print("third, distance now",round(__import__('freesail.world.geo',fromlist=['x']).bearing_and_distance(w.position,t.position)[1]/1852,2),":",L(t.crew.log,n) if t.crew else "far body")
if which=="guns":
    for miles,lit in ((.8,0),(1.9,0),(1.9,1)):
        w,c,t=scene(miles,lit,0); n=len(c.crew.log); print("\n==",miles,"lit" if lit else "dark","|",w.submit("make the signal to alter the course to starboard").text); w.run(500); print("she is told:",[(e.kind,e.text[:150]) for e in list(c.crew.log)[n:]]); print("ours after:",L(w.log)[-3:])
if which=="picture":
    w,c,t=scene(.8,0,0); w.submit("make the signal to tack")
    for _ in range(14):
        w.run(60)
        if any(h.book=="answer" for h in S.vessel_locker(c).flying_now(int(w.clock.tick))): break
    s=json.loads(json.dumps(queries.snapshot(w,10),default=str))
    for x in s.get("ships") or []: print("drawn",x["range_m"],"night",x["snap"]["night_signals"],"| hoists or flags:",{k:v for k,v in x["snap"].items() if "flag" in k or "hoist" in k or "signal" in k and k!="night_signals"})
    from freesail.agents import tools
    print("told:",[e.text for e in w.log if e.kind=="signal.answered"]); print("reading:",w.submit("the signals").text); 
    for st in ("captain","officer of the watch","watcher"):
        try: r=tools.call(w,st,"reading",{"name":"the signals"}); print("door",st,json.dumps(r,default=str)[:400])
        except Exception as e: print("door",st,type(e).__name__,str(e)[:200])
if which=="save":
    from tests.test_harbour import Port
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    from freesail.world.geo import bearing_and_distance as bd
    sf=load_scenario(sys.argv[2]); w=make_scenario_world(sf); begin(w,sf); w.run(120)
    R=lambda q: q.vessels.find("Raven"); print(w.clock.stamp(),w.daylight,"Raven at",round(bd(w.position,R(w).position)[1]/1852,2),"crewed",R(w).crew is not None)
    print(w.submit("make the signal to tack").text[:150]); ups=0
    for _ in range(20):
        w.run(30)
        if any(h.flying(int(w.clock.tick)) for h in S.player_locker(w).flying): ups+=1
        if ups==2: break
    print("saved at",w.clock.tick,"answer yet?",any(e.kind=="signal.answered" for e in w.log)); d=Path(tempfile.mkdtemp())/"m.json"; replay.save_to_file(w,d); data=json.loads(json.dumps(w.save(),default=str)); w.run(600)
    g,r=replay.load_report(d,ship_factory); g.run(600); h=replay.replay(data,ship_factory); h.run(600)
    for tag,q in (("played on",w),("opened by "+r.how,g),("replay",h)): print(tag,q.log.digest()[:12],R(q).crew.log.digest()[:12] if R(q).crew else None,[x[:2]+(x[2][:110],) for x in L(q.log)][-3:])
