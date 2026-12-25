"""The reader's common passages: from half a mile outside a road, by order and by her own captain; the plan's marks, its length and the time to lay it."""
import sys,os,time,math; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
import yaml, standoff_far as F, freesail.world.captains as C, freesail.world.brains as B
from freesail.world.geo import bearing_and_distance, destination
from freesail.world.ships import vessel_from_spec, land_crossing
R=yaml.safe_load(open("data/charts/manifest.yaml")); R=R.get("regions") or R
w=F.world("channel-west",R["channel-west"]["bounds"],270.0,14.0); P={p.name:p for p in w.dealings.ports.values()}
N=["Falmouth","Plymouth","Dartmouth","Torbay","St Mary's","Brest","Roscoff","Morlaix"]
bad=0
for a in os.environ.get("FROM","Brest").split(","):
    A=P[a]; b=bearing_and_distance(A.anchorage.position,A.outer_road.position)[0]
    for how,at in (("road",A.outer_road.position),("half a mile out",destination(A.outer_road.position,b,926.0))):
        for z in N:
            if z==a: continue
            w.vessels.vessels=[]; w.clock.tick=0
            v=vessel_from_spec(w,{"description":"merchant brig","name":"Hope","nation":"britain","position":at,"goal":"bound for "+C.plain_position(at),"intent":"bound for "+C.plain_position(at)},1); w.vessels.add(v)
            t=time.time(); r=v.brain.refuses(f"bound for {z}"); v.brain.set_intent(f"bound for {z}"); v.brain._plan(); t=time.time()-t
            pts=[v.position]+[q[1] for q in v.plan if q[0]=="to"]; L=sum(bearing_and_distance(x,y)[1] for x,y in zip(pts,pts[1:]))/1852; D=bearing_and_distance(at,P[z].outer_road.position)[1]/1852
            no=B.NO_WAY in v.brain._business; bad+=bool(r) or no
            print(a,how,"->",z,"| refused" if r else "| ok",r[:60],"no way" if no else "","led" if getattr(v.brain,"led",0) else "","marks",len(pts)-1,"miles %.0f of %.0f"%(L,D),"%.2f s"%t,flush=True)
print("bad",bad)
