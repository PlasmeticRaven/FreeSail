"""The five cases of fault 210/198, made by the director; and commissioned from ordinary; watch | act."""
import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
from datetime import datetime
from multiprocessing import Pool
def go(a):
    port,via,wd,mode=a
    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    import freesail.world.captains as C, f198
    f198.install(mode)
    w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=float(wd),wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":49.0,"lon_deg":-6.4},region="channel-west",nation="britain"))
    p=w.dealings.ports[port]; at=p.anchorage.position
    e=w.world_order(f'ship: a topsail schooner "Fly" of Britain at {C.plain_position(at)}, bound for {p.name}, intent: bound for {p.name} [reason: a test]',"the test")
    if e.data["result"]!="done": return port,via,wd,mode,e.text[:200]
    w.run(120); v=w.sea_vessels.find("Fly")
    e=w.world_order(f'ship "Fly": intent bound for {p.name} via {via} [reason: a test]',"the test"); w.sea_vessels.vessels=[v]
    for k in range(int(float(os.environ.get("HOURS","12"))*60)):
        w.clock.tick+=60; v.brain.tick(); v.tick(w,60.0)
        if v.done: break
    r=f198.REC.get(v.id,{}); r={k:(round(x) if isinstance(x,float) else x) for k,x in r.items()}
    c=f198.COST
    return port,via,wd,mode,e.data["result"],r,v.brain.state,C.plain_position(v.position),[str(q[2]) if len(q)>2 else q[0] for q in v.plan][:3],"us near",round(1e6*c[1]/max(1,c[0])),"us line",round(1e6*c[3]/max(1,c[2])),c[2]
if __name__=="__main__":
    A=[("torbay","the Bolt Head",0),("torbay","the Bolt Head",180),("torbay","the Bolt Head",270),("plymouth","the Berry Head",0),("plymouth","the Berry Head",180),("brest","Petit Minou",0)]
    with Pool(int(os.environ.get("NPROC","1"))) as p:
        for r in p.imap(go,[(*x,m) for x in A for m in os.environ.get("MODES","watch,act").split(",")]): print(*r,sep=" | ",flush=True)
