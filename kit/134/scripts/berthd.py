import json,sys,os; sys.path[:0]=[os.getcwd()]
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import Position as P
S="/scratch"; b=json.load(open(S+"/berths.json")); H=json.load(open(S+"/hours.json"))
for pid,wind in (("bougie",225),("palermo",220),("lisbon",70)):
    e=b[pid]; kw=dict(start_time=datetime(1805,6,12,int(H.get(pid,5)),0),wind_from_deg=float(wind),wind_speed_kn=12.0,gustiness=0.3,variability=0.2,position={"lat_deg":e[0],"lon_deg":e[1]},chart=e[3] or "atlantic-east",ports=[pid],nation=e[2],ship_heading_deg=float(wind))
    w=make_world(7,"data/ships/topsail-schooner.yaml",Scenario(**kw))
    port=w.dealings.ports[pid]; here=P(e[0],e[1])
    print(pid,e,"hour",H.get(pid,5),"charted fathoms/m at berth",w.chart.depth_at(here) if hasattr(w.chart,"depth_at") else None, "anchorage",port.anchorage.position, port.anchorage.name)
    w.run(10); w.submit("let go the best bower"); w.run(300)
    log=getattr(w,"log",None) or getattr(w,"events",None)
    evs=getattr(log,"events",None) or getattr(log,"_events",None) or list(log)
    print("   depth now", w.ground.depth_m if hasattr(w.ground,"depth_m") else "", "aground", w.ground.aground if hasattr(w.ground,"aground") else w.ground.held())
    for ev in evs:
        if ev.tick<=310 and not ev.kind.startswith(("captain.plan","order.acc")): print("  ",ev.tick,ev.kind,str(getattr(ev,"text","") or getattr(ev,"message","") or ev)[:230])
