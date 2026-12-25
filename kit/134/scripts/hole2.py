"""In a shipped scenario: at every sleep, the seconds pegged on her board; at every waking, her account's error then and one,
two and ten minutes after. cwd = tree. hole2.py SCENARIO HOURS (ACCTFIX=1 with the ruled line)"""
import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
from freesail.world import crews as K
from freesail.world.geo import bearing_and_distance
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
if os.environ.get("ACCTFIX"): import acctfix; acctfix.install()
W=[]; 
def err(h): return round(bearing_and_distance(h.navigation.account_now(),h.position)[1]/1852,2)
OD,OT=K.demote,K._to_full
def dem(world,v):
    h=v.crew
    if h is not None and h.shape=="full": print(f"{world.clock.tick/3600:.3f}",v.name,"sleeps, pegged",h.navigation._n,"way",h.navigation._run_n,"riding",h.navigation._riding_n,flush=True)
    OD(world,v)
def full(v):
    n=v.crew.navigation._n; OT(v); W.append([v,v.crew.parent.clock.tick,n,[err(v.crew)]])
K.demote,K._to_full=dem,full
sf=load_scenario(f"data/scenarios/{sys.argv[1]}.yaml"); w=make_scenario_world(sf); begin(w,sf)
while w.clock.tick<float(sys.argv[2])*3600:
    w.run(60)
    for x in list(W):
        v,t0,n,e=x
        if v.crew is None or v.crew.shape!="full": print(f"{t0/3600:.3f}",v.name,"woken, pegged",n,"out",e,"asleep again"); W.remove(x); continue
        e.append(err(v.crew))
        if len(e)>10: print(f"{t0/3600:.3f}",v.name,"woken, pegged",n,"out at waking",e[0],"1 min",e[1],"2 min",e[2],"10 min",e[10],flush=True); W.remove(x)
