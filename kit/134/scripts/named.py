import sys,os; sys.path.insert(0,os.getcwd())
from datetime import datetime
from multiprocessing import Pool
from freesail.api.session import make_world
from freesail.core.world import Scenario
def go(wd):
    w=make_world(7,"data/ships/topsail-schooner.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=float(wd),wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":50+9.9/60,"lon_deg":-(5+2.3/60)},region="channel-west",ports=["falmouth","plymouth","brest"]))
    e=w.world_order("captain: intent bound for Falmouth via the Lizard [reason: a test]","the test"); w.submit("set plain sail")
    w.run(4*3600)
    g=[x.tick for x in w.log if x.kind=="ship.aground"]; a=[(x.tick,x.kind) for x in w.log if x.kind in("ship.anchored","ship.brought_up")or"brought up" in x.text[:60].lower()][:3]
    said=[x.text for x in w.log if x.kind=="captain.plan"]
    return wd,e.data.get("result"),"AGROUND "+str(g[:6]) if g else "never aground",a,w.captain.state,w.at_anchor,said[:4]
if __name__=="__main__":
    import glob
    with Pool(4) as p:
        for r in p.imap(go,[int(x) for x in sys.argv[1:]]): print(*r,sep=" | ",flush=True)
