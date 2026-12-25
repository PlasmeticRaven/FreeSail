import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sc,seed,hrs=sys.argv[1],int(sys.argv[2]),float(sys.argv[3])
sf=load_scenario(f"data/scenarios/{sc}.yaml"); w=make_scenario_world(sf,seed=seed); begin(w,sf)
rock=w.chart.feature("black-rock") or w.chart.find_feature("the Black Rock")
from freesail.world.geo import bearing_and_distance as bd
near=9e9; ag=None; n=0; tacks=0; last=None; track=[]
for t in range(int(hrs*3600)):
    w.run(1)
    if t%10==0 and w.position is not None:
        near=min(near,bd(w.position,rock.position)[1]) if rock else near
        if t%600==0: track.append((t//60,str(round(w.position.lat_deg,4)),str(round(w.position.lon_deg,4)),w.captain and w.captain.state))
    if ag is None and w.ship.extra.get("aground"): ag=(t,round(w.position.lat_deg,4),round(w.position.lon_deg,4)); break
plan=[e.text[:230] for e in w.log if e.kind=="captain.plan"][:3]
print(sc,"seed",seed,os.path.basename(os.getcwd()),"aground",ag,"nearest the Black Rock m",round(near),"end",(round(w.position.lat_deg,4),round(w.position.lon_deg,4)),"state",w.captain.state); [print("    ",p) for p in plan]; print("    ",track[:10])
