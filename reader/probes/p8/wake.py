import sys; sys.path.insert(0,sys.argv[1]); from fleet import *
from tests.test_brains import world_at
from freesail.world import crews
w=world_at(49.5,-5.5); w.run(60)
for kind,goal,intent in (("frigate","cruising off the Lizard within 10 miles","keep the station off the Lizard within 10 miles"),("cutter","cruising off the Lizard within 10 miles","cruise for prizes off the Lizard within 10 miles")):
    off=destination(w.position,100,600); v=put(w,kind,"britain",{"lat_deg":off.lat_deg,"lon_deg":off.lon_deg},goal,intent=intent,colours="shown",name="Q"+kind)
    print(kind,v.brain,v.crew)
w.run(130); print(len(crews.crewed(w)))
