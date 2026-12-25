import sys
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
import freesail.world.captains as C
name=sys.argv[1]; hours=float(sys.argv[2])
sf=load_scenario("data/scenarios/"+name); w=make_scenario_world(sf); begin(w,sf)
end=int(hours*3600)
while w.clock.tick<end:
    w.run(min(6*3600,end-w.clock.tick))
    print(name,"tick",w.clock.tick,"lines",len(w.log),w.log.digest()[:16],flush=True)
    for v in w.sea_vessels.vessels:
        print("   ",v.name,C.plain_position(v.position),v.detail,(v.brain.intent.words if v.brain and v.brain.intent else "")[:40],flush=True)
