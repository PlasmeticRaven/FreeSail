import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance as bd
sc,seed,secs=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
sf=load_scenario(f"data/scenarios/{sc}.yaml"); w=make_scenario_world(sf,seed=seed); begin(w,sf)
rock=w.chart.feature("black-rock") or w.chart.find_feature("the Black Rock"); out=[]
for t in range(0,secs,30):
    w.run(30); b,d=bd(w.position,rock.position); s=w.ship
    out.append((t+30,round(w.position.lat_deg,4),round(w.position.lon_deg,4),"rock",round(b),round(d),w.captain.state))
    if s.extra.get("aground"): break
for o in out[::4]+out[-1:]: print(*o)
print("---- log")
for e in w.log:
    if e.kind.split(".")[0] in ("captain","order","pilot","ship","sailing","reckoning","navigation","lead","lookout","ground") and not e.text.startswith("The watch"): print(e.tick if hasattr(e,"tick") else "",e.kind,e.text[:230])
