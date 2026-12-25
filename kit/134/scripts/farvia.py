import sys,os; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
import freesail.world.captains as C
from multiprocessing import Pool
def go(a):
    port,via,wd=a
    w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=float(wd),wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":49.0,"lon_deg":-6.4},region="channel-west",nation="britain"))
    p=w.dealings.ports[port]; at=p.anchorage.position
    e=w.world_order(f'ship: a topsail schooner "Fly" of Britain at {C.plain_position(at)}, bound for {p.name}, intent: bound for {p.name} [reason: a test]',"the test")
    if e.data["result"]!="done": return port,via,wd,e.text[:200]
    w.run(120); v=w.sea_vessels.find("Fly"); s=v.position
    e=w.world_order(f'ship "Fly": intent bound for {p.name} via {via} [reason: a test]',"the test"); w.sea_vessels.vessels=[v]; dry=0; first=None; top=0; far=0
    from freesail.world.geo import bearing_and_distance
    for k in range(360):
        w.clock.tick+=60; v.brain.tick(); v.tick(w,60.0); d=w.chart.depth_at(v.position); far=max(far,bearing_and_distance(s,v.position)[1]/1852)
        if d is not None and d<0: dry+=1; first=first or w.clock.tick; top=max(top,-d)
        if v.done: break
    return port,via,wd,e.data["result"],"dry min",dry,"first",first,"highest",round(top),"farthest nm",round(far,2),"state",v.brain.state,"plan",[str(q[2]) if len(q)>2 else q[0] for q in v.plan][:4],e.text[:110]
if __name__=="__main__":
    A=[("torbay","the Bolt Head",0),("torbay","the Bolt Head",180),("torbay","the Bolt Head",270),("plymouth","the Berry Head",0),("brest","Petit Minou",0)]
    with Pool(4) as p:
        for r in p.imap(go,A): print(*r,sep=" | ",flush=True)
