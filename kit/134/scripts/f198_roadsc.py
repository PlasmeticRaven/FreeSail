"""Fault 198's measure, the two other roads a far ship comes by a port of departure: commissioned from
ordinary by the world order, and drawn by the world's business lying in a port (`_put` with `departing`,
as `_trader` draws her). watch | act; 24 h at the most. Usage (cwd = tree): f198_roads.py"""
import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
from datetime import datetime
from multiprocessing import Pool
def r0(f198,v): return f198.REC.get(v.id,{}).get('min',0)
def go(a):
    road,port,intent,wd,mode=a
    try:
        from freesail.api.session import make_world
        from freesail.core.world import Scenario
        import freesail.world.captains as C, f198c as f198
        f198.install(mode)
        w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=float(wd),wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":49.0,"lon_deg":-6.4},region="channel-west",nation="britain",business=("on" if road=="business" else None)))
        p=w.dealings.ports[port]; at=p.anchorage.position; nat=p.nation
        if road=="ordinary":
            e=w.world_order(f'ship: a brig-sloop "Fly" of {nat.capitalize()} at {C.plain_position(at)}, bound for {p.name}, intent: bound for {p.name} [reason: a test]',"the test")
            if e.data["result"]!="done": return a,e.text[:200]
            v=w.sea_vessels.find("Fly")
            for t in (f'ship "Fly": in ordinary at {p.name} [reason: a test]',f'ship "Fly": commissioned for {intent} at once [reason: a test]'):
                e=w.world_order(t,"the test")
                if e.data["result"]!="done": return a,e.text[:200]
        else:
            b=w.business
            v=b._put("trade","merchant brig",nat,"Fly",at,intent,"",f"at anchor in {p.anchorage.name}",departing=p.id)
            if v is None: return a,"not drawn: the guard refused her plan"
            b._anchored_in(v,p)
        w.sea_vessels.vessels=[v]
        for k in range(int(float(os.environ.get("HOURS","36"))*60)):
            w.clock.tick+=60; v.brain.tick(); v.tick(w,60.0)
            if v.done or (r0(f198,v)>60 and v.brain.state in ("in port","at anchor")): break
        r=f198.REC.get(v.id,{}); r={k2:(round(x) if isinstance(x,float) else x) for k2,x in r.items() if k2!="name"}
        return a,r,v.brain.state,"after min",k,C.plain_position(v.position)
    except Exception as x: return a,repr(x)[:300]
if __name__=="__main__":
    A=[(rd,p,i,wd) for rd in ("ordinary","business") for p,i in (("plymouth","bound for Falmouth"),("plymouth","bound for Brest"),("torbay","bound for Plymouth"),("falmouth","bound for Torbay"),("brest","bound for Roscoff"),("brest","bound for Plymouth")) for wd in (0,90,180,270)]
    with Pool(int(os.environ.get("NPROC","1"))) as pool:
        for r in pool.imap(go,[(*x,m) for x in A for m in ("watch","act")]): print(*r,sep=" | ",flush=True)
