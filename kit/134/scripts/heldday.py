"""prize-home as shipped with a made-up model at the prize's captain's station that only stands by: what
is told aboard her, and where she ends. cwd = tree. heldday.py OUT [HOURS] [SEED]. Reads and prints only."""
import sys, json, time; sys.path[:0]=["."]
from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
from freesail.agents.remote import make_station
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance
out=open(sys.argv[1],"w"); hours=float(sys.argv[2]) if len(sys.argv)>2 else 10; seed=int(sys.argv[3]) if len(sys.argv)>3 else 7
sf=load_scenario("data/scenarios/prize-home.yaml"); w=make_scenario_world(sf,seed=seed); begin(w,sf); t0=time.time()
say=lambda *a: (print(*a,file=out,flush=True))
hull=None
while hull is None or hull.captain.state!="in company":
    w.run(60); hull=next((h for h in w.hulls.values() if h.ship.name=="Deux Frères"),None)
stand=reply("",call("stand_by",until="eight bells"))
h=Harness(hull,make_station(hull,"captain",SamplingPolicy.in_lockstep(600,"notable","urgent")),Fake([stand]*50000,when_done=stand),save=lambda a,b:None)
h.model_name,h.door="the fake captain","runner"; h.start(); say("seated at",w.clock.tick,hull.captain.held,"seed",w.seed)
n=len(hull.log); m=len(w.log); road=w.dealings.ports["falmouth"].outer_road.position
hh=lambda t: f"{10+t//3600:02d}:{t%3600//60:02d}"
while w.clock.tick<hours*3600:
    w.run(300)
    for e in hull.log[n:]:
        if e.kind.startswith(("prize.","ship.aground","ship.afloat","ship.brought","ship.anchored")) or e.severity.value=="urgent": say(hh(e.tick),"PRIZE",e.kind,e.text[:260])
    n=len(hull.log)
    for e in w.log[m:]:
        if "Deux" in e.text or e.kind in ("ship.aground","ship.brought_up"): say(hh(e.tick),"AMAZON",e.kind,e.text[:200])
    m=len(w.log)
    if w.clock.tick%1800==0: say(hh(w.clock.tick),"she is",round(bearing_and_distance(hull.position,road)[1]/1852,2),"nm off the road",hull.captain.state,"held",hull.captain.held,"aground",bool(hull.ship.extra.get("aground")),"anchor",hull.at_anchor,"wall",round(time.time()-t0))
say("END")
