from base import *
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import destination
sf=load_scenario("data/scenarios/channel-east.yaml"); w=make_scenario_world(sf); begin(w,sf); w.run(1980)
print("NIGHT_LAND_NM",Ch.NIGHT_LAND_NM,"daylight",w.daylight,"moonlit",w.lookout.moonlit)
for k in range(4):
    best=(9e9,0)
    for b in range(200,361,2):
        for r in range(300,4500,20):
            e=w.chart.elevation_at(destination(w.position,b,r))
            if e is not None and e>0: best=min(best,(r,b)); break
    s=w.lookout.sightings if hasattr(w.lookout,"sightings") else []
    print(TREE,w.clock.tick,w.position,"nearest land drying %d m = %.2f nm, bearing %d"%(best[0],best[0]/1852,best[1]),[ (x.feature.name,round(x.distance_m)) for x in s if x.seen_as in("land","light")][:4]); w.run(60)
