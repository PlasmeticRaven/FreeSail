import sys,os; sys.path.insert(0,os.getcwd())
from tests.test_known_truths import _scenario_world, BLOCKADE, _off_station_m
import freesail.world.captains as C
w=_scenario_world(BLOCKADE); sq=w.squadrons.find("the inshore squadron"); n,m=(w.vessels.find(x) for x in("Naiad","Nimble")); w.run(10800)
least=99; at=0
end=int(sys.argv[1])
while w.clock.tick<end:
    for _ in range(20):
        w.run(60); r=w.chart.coast_distance(n.position)[0]/1852
        if r<least: least,at=r,w.clock.tick
    d=w.chart.depth_at(n.position)
    print(w.clock.tick,"Naiad",C.plain_position(n.position),round(n.speed_kn,1),round(n.heading_deg),n.sail_state,n.brain.state,"room",round(w.chart.coast_distance(n.position)[0]/1852,2),"d",round(d) if d else d,"| Nimble",C.plain_position(m.position),round(m.speed_kn,1),round(m.heading_deg),m.sail_state,m.plan[0][0],"off m",round(max(_off_station_m(w,sq).values())),"| plan",[str(q[2]) if len(q)>2 else q[0] for q in n.plan][:2],flush=True)
print("nearest",round(least,2),at)
