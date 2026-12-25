import sys; sys.path.insert(0,"."); sys.path.insert(0,"tests")
import test_known_truths as T
from freesail.world.ships import vessel_from_spec
import freesail.world.captains as C
far=T._gerrans_world(ship="data/ships/frigate-36.yaml",lat=49.85,lon=-5.2); far.vessels.serial+=1
v=vessel_from_spec(far,{"description":"smack","name":"Brothers","nation":"britain","position":{"lat_deg":50.195,"lon_deg":-4.945},"goal":"bound for Falmouth","intent":"fish on the seine ground in Gerrans Bay for 2 hours from Falmouth"},far.vessels.serial)
far.vessels.add(v)
for k in range(30*60):
    far.run(60)
    if far.clock.tick>=7200 and far.clock.tick%1800==0: print(far.clock.tick,C.plain_position(v.position),"tack",v.tack,"left",len(v.plan),"state",v.brain.state,flush=True)
    if v.done: print("done",far.clock.tick); break
