import sys,os,math; root,ship,wind=sys.argv[1],sys.argv[2],float(sys.argv[3]); sys.path.insert(0,root); os.chdir(root)
la,lo=(float(x) for x in sys.argv[4].split(",")) if len(sys.argv)>4 else (50.16307,-5.03453)
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import regimes as R
from freesail.world.geo import Position, bearing_and_distance as bd
w=make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,12,19,0),wind_from_deg=wind,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":la,"lon_deg":lo},region="channel-west",ports=["falmouth"],nation="britain",ship_heading_deg=wind,ship_speed_kn=0.3))
P=Position(la,lo); fig=R.figures_of_ship(w.ship); lo_,hi=R.tide_span(w.tide,P); r=R.swinging_circle_m(w.chart.depth_at(P),lo_,hi,fig)
w.submit("come to an anchor"); g=w.ship.extra["ground_tackle"]; far=0; low=(9e9,None); worst=(9e9,None); held=None; ag=0; n=0
for k in range(14*60):
    w.run(60); d=[a for a in g.anchors if a.ground_x is not None and a.state.value=="down"]
    if not d: continue
    n+=1; a=d[0]; at=w.place_of_plane(a.ground_x,a.ground_y); off=bd(at,w.position); 
    if off[1]>far: far=off[1]; fb=off[0]
    t=w.tide_height_m; z=w.chart.depth_at(w.position)+t-fig.draught_m
    if t<low[0]: low=(t,w.time_text() if hasattr(w,"time_text") else k)
    if z<worst[0]: worst=(z,"%.5f %.5f"%(w.position.lat_deg,w.position.lon_deg),off,k)
    if w._aground: ag+=1
print(f"{ship} wind {wind:.0f} at {la} {lo}: rule's circle {r:.0f} m (to her far end); bow-to-anchor place at {at.lat_deg:.5f} {at.lon_deg:.5f}, {bd(P,at)[1]:.0f} m from the mark; scope {a.scope_m:.0f} m; she lay at most {far:.0f} m from her anchor (bearing {fb:.0f}), +half her length {fig.length_m/2:.0f}; lowest tide {low}; least under her midships {worst}; aground {ag} min of {n}",flush=True)
for e in w.log:
    if e.kind in("ship.aground","ship.afloat","ship.brought_up","ship.refloated","anchor.dragging"): print("  ",e.tick,e.kind,e.text[:200])
