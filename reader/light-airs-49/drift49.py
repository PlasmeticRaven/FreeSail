import sys,os
tree=sys.argv[1]; wind=float(sys.argv[2]); os.chdir(tree); sys.path.insert(0,tree)
import tests.test_brains as TB
from freesail.core.world import Scenario
from freesail.api.session import make_world
from freesail.world import crews
from freesail.world.geo import bearing_and_distance as bd, Position
crews.CREWED_CAP=0
w=make_world(7,TB.FRIGATE,Scenario(wind_from_deg=270.0,wind_speed_kn=wind,gustiness=0.0,variability=0.0,position={"lat_deg":42.0,"lon_deg":5.0}))
w.submit("set plain sail"); w.submit("heave to"); w.run(1800)
v=TB.put(w,"merchant brig","britain","42 00 N 5 30 E","bound for 43 00 N 5 30 E",name="X")
import math; v.plan=[("lie_to",math.inf)]
p,q=v.position,w.position; w.run(3600); print("wind",wind,"far hove to drifts %.2f nm in the hour; the frigate hove to, near, %.2f"%(bd(p,v.position)[1]/1852,bd(q,w.position)[1]/1852))
