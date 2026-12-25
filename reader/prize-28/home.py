# ruff: noqa
"""`prize-home` as shipped at seeds of the reader's own, to midnight: python home.py <hours> <seed> ..."""
import sys, time
from freesail import units
from freesail.world.geo import bearing_and_distance
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
hours,*seeds=sys.argv[1:]
KEYS=("squadron.","prize.")
for seed in seeds:
    t0=time.time(); sf=load_scenario("data/scenarios/prize-home.yaml"); sf.seed=int(seed); w=make_scenario_world(sf); begin(w,sf); struck=None; amz=None; h=None
    while w.clock.tick<float(hours)*3600:
        w.run(300)
        h=next((x for x in w.hulls.values() if x.ship.name=="Deux Frères"),h)
        if struck is None and h.ship.extra.get("aground"): struck=w.clock.tick
        if amz is None and w.first_hull.ship.extra.get("aground"): amz=w.clock.tick
    road=w.dealings.ports["falmouth"].outer_road.position
    print(seed,w.seed,"| prize at anchor",h.at_anchor,"state",h.captain.state,"| struck",struck,[e.tick for e in h.log if e.kind=="ship.aground"],"| nm from road %.2f"%(bearing_and_distance(h.position,road)[1]/units.NAUTICAL_MILE),"| brought up",[e.tick for e in h.log if e.kind=="ship.brought_up"],"| Amazon anchored",w.players.at_anchor,"aground",amz,"| told",[(e.tick,e.kind,e.text) for e in w.log if e.kind.startswith(KEYS) and "possession" not in e.text][-6:],"| %.0f s"%(time.time()-t0),flush=True)
