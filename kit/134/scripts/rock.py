"""The cutter out of Falmouth: her plan, the lines her shaping says cross a danger, and what each rule could have read. cwd=tree; rock.py SEED SECONDS"""
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.captains import Perception, Planner
from freesail.world.geo import bearing_and_distance as bd
seed,T=int(sys.argv[1]),int(sys.argv[2])
sf=load_scenario("data/scenarios/dispatches-falmouth.yaml"); w=make_scenario_world(sf,seed=seed); begin(w,sf)
n=0; legs=None; rock=next(f for f in w.chart.features.values() if f.name=="the Black Rock" and f.position.lat_deg>50)
print("rock",rock.position,getattr(rock,"extent_m",None))
last=None
while w.clock.tick<T:
    w.run(10); c=w.captain; t=w.clock.tick
    L=[(l.words,l.kind,l.port,round(l.reached_nm,2)) for l in c.legs]
    if L!=legs: legs=L; print(t,"PLAN",c.state,c.leg_i,L, [bool([1 for f,o,x in w.chart.line_passes(a,b,185.2) if x]) for a,b in zip([w.position]+[l.position for l in c.legs],[l.position for l in c.legs])])
    for e in list(w.log)[n:]:
        if e.kind in("captain.state","captain.plan","ship.aground","evolution.done","order.accepted","order.rejected") or "Black Rock" in e.text or "crosses" in e.text or "Shaped" in e.text: print("  ",e.tick,e.kind,e.text[:230])
    n=len(w.log)
    p=Perception.read(w); s=(c.state,c.leg_i,c._inner_leg(),p.land_in_sight,p.manoeuvre!="none",p.pilot_aboard)
    if s!=last or t%300==0: last=s; print(t,"state/leg/inner/landsight/manoeuvre/pilot",s,"rock",round(bd(w.position,rock.position)[1]),"m brg",round(bd(w.position,rock.position)[0]),"head",round(p.heading_deg or 0),"dangers_nm",p.dangers_nm, "port water",getattr(Planner(w).port_of_the_water(w.position),"id",None) if hasattr(Planner,"port_of_the_water") else "-")
    if (w.ship.extra or {}).get("aground"): break
