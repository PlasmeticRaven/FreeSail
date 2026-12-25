"""Carried fault 170's bench: twelve starts at sea to seven ports; the far captain's own road (cwd = tree)."""
import sys,os,time; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
import yaml, standoff_far as F, freesail.world.captains as C, freesail.world.brains as B
from freesail.world.ships import vessel_from_spec, land_crossing
from freesail.world.geo import Position, bearing_and_distance
R=yaml.safe_load(open("data/charts/manifest.yaml")); R=R.get("regions") or R
w=F.world("channel-west",R["channel-west"]["bounds"],270.0,14.0); P={p.name:p for p in w.dealings.ports.values()}
starts=[(50.4,-5.6),(49.8,-5.3),(50.0,-4.6),(49.9,-6.0),(48.15,-4.9)]
n=bad=was=0; T=[]
for la,lo in starts:
    for z in ("Falmouth","Plymouth","Brest","Roscoff","Morlaix","Dartmouth","St Mary's"):
        at=Position(la,lo); w.vessels.vessels=[]; w.clock.tick=0
        v=vessel_from_spec(w,{"description":"merchant brig","name":"Hope","nation":"britain","position":at,"goal":"bound for "+C.plain_position(at),"intent":"bound for "+C.plain_position(at)},1); w.vessels.add(v)
        v.brain.set_intent(f"bound for {z}"); t=time.time(); r=v.brain._plan(); T.append(time.time()-t); n+=1; bad+=bool(r); was+=v.brain.led
        if v.brain.led or r:
            pts=[at]+[q[1] for q in v.plan if q[0]=="to"]; L=sum(bearing_and_distance(a,b)[1] for a,b in zip(pts,pts[1:]))/1852
            print(z,(la,lo),"REFUSED "+r if r else "found","miles %.0f of %.0f"%(L,bearing_and_distance(at,P[z].outer_road.position)[1]/1852),"%.1f s"%T[-1],"own water" if not r and not land_crossing(w,at,v.plan) else "crosses own track" if not r else "")
print("asked",n,"plain plan crossed",was,"refused now",bad)
