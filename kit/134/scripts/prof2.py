import sys,os,time; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
import yaml, standoff_far as F, freesail.world.captains as C, freesail.world.brains as B
from freesail.world.ships import vessel_from_spec
from freesail.world.geo import bearing_and_distance, destination
R=yaml.safe_load(open("data/charts/manifest.yaml")); R=R.get("regions") or R
w=F.world("channel-west",R["channel-west"]["bounds"],270.0,14.0); P={p.name:p for p in w.dealings.ports.values()}
o=C.Planner._way_round; o2=B.FarCaptain._way_from; o3=C.Planner.legs_for
def wr(self,a,b,berth):
    t=time.time(); r=o(self,a,b,berth); print("    way_round %.2f"%berth,C.plain_position(a),"->",C.plain_position(b),"%.0f nm"%(bearing_and_distance(a,b)[1]/1852),"room %.2f %.2f"%(C._sea_room_m(w.chart,a)/1852,C._sea_room_m(w.chart,b)/1852),"=>",[C.plain_position(q) for q in r],"%.2f s"%(time.time()-t),flush=True); return r
def lf(self,*a,**k):
    t=time.time(); r=o3(self,*a,**k); print("   legs_for %.2f s"%(time.time()-t),len(r)); return r
C.Planner._way_round=wr; C.Planner.legs_for=lf
for a,z,off in (("Brest","Roscoff",926.0),("Brest","Dartmouth",0.0),("Dartmouth","Brest",0.0)):
    A=P[a]; b=bearing_and_distance(A.anchorage.position,A.outer_road.position)[0]; at=destination(A.outer_road.position,b,off); w.vessels.vessels=[]
    v=vessel_from_spec(w,{"description":"merchant brig","name":"Hope","nation":"britain","position":at,"goal":"bound for "+C.plain_position(at),"intent":"bound for "+C.plain_position(at)},1); w.vessels.add(v)
    t=time.time(); v.brain.set_intent(f"bound for {z}"); r=v.brain._plan(); print(a,z,"|",r,"%.1f s"%(time.time()-t),[str(q[2]) if len(q)>2 else q[0] for q in v.plan][:9])
    pl=C.Planner(w); l=o3(pl,v.brain.intent,at,"brest" if a=="Brest" else "",None); print("  legs",[(x.words[:22],x.kind,x.port) for x in l])
