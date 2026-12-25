import sys,time,os; sys.path[:0]=[".","tests"]
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.captains import Planner
use=[]; f=Planner._port_track
def g(self,port,which,*a,**k):
    if getattr(port,"id","")=="st-malo": use.append(which)
    return f(self,port,which,*a,**k)
Planner._port_track=g
n,h=sys.argv[1],float(sys.argv[2]); sf=load_scenario("data/scenarios/%s.yaml"%n); w=make_scenario_world(sf); begin(w,sf); t=time.time(); reg=set()
for i in range(int(h*6)):
    w.run(600); b=getattr(w,"business",None); reg.add(getattr(b,"region",None))
    if time.time()-t>float(sys.argv[3]): break
print(os.path.basename(os.getcwd()),n,"ticks",w.clock.tick,"digest",w.log.digest()[:16],"regions",reg,"St Malo's track asked",len(use),sorted(set(use)),"sails",len(w.vessels.vessels),"%.0f s"%(time.time()-t),flush=True)
