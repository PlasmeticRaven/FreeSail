from freesail.world.scenarios import begin, load_scenario, make_scenario_world
import freesail.world.captains as C
sf=load_scenario("data/scenarios/blockade.yaml"); w=make_scenario_world(sf); begin(w,sf)
n=w.sea_vessels.find("Naiad"); w.run(37560)
for _ in range(5):
    print(w.clock.tick,C.plain_position(n.position),[round(float(x),2) for x in n._wind_at(w)],n.brain.intent.words); w.run(120)
