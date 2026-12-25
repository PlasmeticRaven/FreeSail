import sys,os,math; root=sys.argv[1]; ship=sys.argv[2]; out=sys.argv[3]=="out"; wf=float(sys.argv[4]); sys.path.insert(0,root); os.chdir(root)
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import Position, bearing_and_distance as bd
sea,bay=Position(37.5760,-0.9853),Position(37.59115,-0.97910); a,b=(bay,sea) if out else (sea,bay)
w=make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,3,13,12,0),wind_from_deg=wf,wind_speed_kn=10.0,gustiness=0.0,variability=0.0,ship_heading_deg=bd(a,b)[0],ship_speed_kn=3.0,position={"lat_deg":a.lat_deg,"lon_deg":a.lon_deg},chart="atlantic-east",ports=["cartagena"],nation="spain"))
print(w.submit("set plain sail").text[:80]); last=None
for k in range(60):
    c=round(bd(w.position,b)[0])%360
    if c!=last: e=w.submit(f"steer {c:03d}"); last=c; r=e.text[:70]
    else: r=""
    w.run(60)
    st=getattr(w,"stream",None) or getattr(w,"current",None)
    print(k,"%.4f %.4f"%(w.position.lat_deg,w.position.lon_deg),"hdg %d"%math.degrees(w.ship.heading%(2*math.pi)) if hasattr(w.ship,"heading") else "", "to go",round(bd(w.position,b)[1]),"dep %.1f"%w.chart.depth_at(w.position),r, "AGROUND" if w.ground.aground else "")
    if w.ground.aground or bd(w.position,b)[1]<150: break
for e in list(w.log)[-6:]: print(e.tick,e.kind,e.text[:160])
print([ (k,v) for k,v in w.readings.words("stream").items()] if hasattr(w.readings.words("speed"),"items") else w.readings.words("speed"))
