import sys; sys.path.insert(0,"/scratch"); sys.path.insert(0,".")
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
import freesail.world.captains as C, freesail.world.brains as B
for port,intent in (("torbay","bound for Plymouth"),("falmouth","bound for Torbay")):
    w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=0.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":49.0,"lon_deg":-6.4},region="channel-west",nation="britain"))
    p=w.dealings.ports[port]
    for t in (f'ship: a brig-sloop "Fly" of Britain at {C.plain_position(p.anchorage.position)}, bound for {p.name}, intent: bound for {p.name} [reason: a test]',f'ship "Fly": in ordinary at {p.name} [reason: a test]',f'ship "Fly": commissioned for {intent} at once [reason: a test]'):
        e=w.world_order(t,"the test"); print(e.text[:260])
    v=w.sea_vessels.find("Fly"); print(port,v.brain.state,v.brain.planned,v.plan[:6],v.brain._departing,{k:str(x)[:160] for k,x in v.brain._business.items()})
    w.sea_vessels.vessels=[v]
    for k in range(200):
        w.clock.tick+=60; v.brain.tick(); v.tick(w,60.0)
    print(v.brain.state,v.state,[str(q)[:60] for q in v.plan[:4]],{k:str(x)[:160] for k,x in v.brain._business.items()}); print(v.story[-4:] if hasattr(v,"story") else "")
