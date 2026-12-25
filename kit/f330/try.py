import sys,os,math; root=sys.argv[1]; sys.path.insert(0,root); os.chdir(root)
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import Position as P, bearing_and_distance as bd, destination as dst
def pass_by(rock,off_m,course,hour,ship="cutter",run=700):
    c0=make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,12,hour),wind_from_deg=(course+120)%360,wind_speed_kn=10.0,gustiness=0.0,variability=0.0,position={"lat_deg":50.30,"lon_deg":-3.55},region="channel-mid",ports=["dartmouth"],nation="britain",ship_heading_deg=course,ship_speed_kn=4.0))
    r=c0.chart.features[rock].position; abeam=dst(r,(course+90)%360,off_m); start=dst(abeam,(course+180)%360,run)
    w=make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,12,hour),wind_from_deg=(course+120)%360,wind_speed_kn=10.0,gustiness=0.0,variability=0.0,position={"lat_deg":start.lat_deg,"lon_deg":start.lon_deg},region="channel-mid",ports=["dartmouth"],nation="britain",ship_heading_deg=course,ship_speed_kn=4.0))
    w.submit("set plain sail"); near=9e9; least=9e9; side=(course+90)%360; last=None
    for k in range(80):
        if k%2==0:
            dx,dy=r.offset_to(w.position); x=dx*math.sin(math.radians(side))+dy*math.cos(math.radians(side))  # metres to the right of the rock's line
            c=(course+max(-60,min(60,(off_m-x)*0.45)))%360; c=round(c)
            if c!=last: w.submit("steer %03d degrees"%c); last=c
        w.run(15); d=bd(w.position,r)[1]; near=min(near,d); least=min(least,w.chart.depth_at(w.position)+w.tide_height_m)
        if w._aground: break
    g=[e.text[:170] for e in w.log if e.kind=="ship.aground"]
    print(os.path.basename(root),rock,"asked %d m off, came to %.0f m; least water by the chart %.1f m; tide %.1f"%(off_m,near,least,w.tide_height_m),"| STRUCK: "+g[0] if g else "| clear",flush=True)
B="the-blackstone-dartmouth"
for off in (93,150,215): pass_by(B,off,350.0,6)
