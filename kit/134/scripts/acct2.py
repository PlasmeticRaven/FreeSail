"""How far a crewed ship's account is from the truth when she comes to full detail, and after. cwd = tree. acct.py SCENARIO HOURS"""
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance
sc,H=sys.argv[1],float(sys.argv[2])
if os.environ.get("ACCTFIX"):
    sys.path.insert(0,"/scratch"); import acctfix; acctfix.install()
sf=load_scenario(f"data/scenarios/{sc}.yaml"); w=make_scenario_world(sf); begin(w,sf); det={}
def acc(h):
    n=getattr(h,"navigation",None); a=n.account_now() if n is not None else None
    return None if a is None else round(bearing_and_distance(h.position,a)[1]/1852,1)
for v in w.sea_vessels.vessels: det[v.id]=v.detail
while w.clock.tick<H*3600:
    w.run(60)
    for v in w.sea_vessels.vessels:
        h=next((h for h in w.hulls.values() if h.ship.name==v.name),None)
        if v.detail!=det.get(v.id):
            print(f"{w.clock.tick/3600:.2f}",v.name,det.get(v.id),"->",v.detail,"account out",acc(h) if h else None,"nm",flush=True); det[v.id]=v.detail
