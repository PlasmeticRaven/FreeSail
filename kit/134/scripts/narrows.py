import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
import freesail.world.captains as C
sf=load_scenario("data/scenarios/blockade.yaml"); w=make_scenario_world(sf); begin(w,sf); n,m=(w.sea_vessels.find(x) for x in("Naiad","Nimble")); w.run(11400); R={}
for v in (n,m): R[v.name]=dict(dry=0,shoal=99,least=99,at=None,shallow5=0)
while w.clock.tick<16200:
    w.run(60)
    for v in (n,m):
        d=w.chart.depth_at(v.position); r=w.chart.coast_distance(v.position)[0]/1852; q=R[v.name]
        q["dry"]+=d<0; q["shallow5"]+=0<=d<5
        if d<q["shoal"]: q["shoal"]=round(d,1); q["where"]=(w.clock.tick,C.plain_position(v.position))
        if r<q["least"]: q["least"]=round(r,2); q["at"]=(w.clock.tick,C.plain_position(v.position),round(d,1))
print(os.getcwd().split("/")[-1],R)
