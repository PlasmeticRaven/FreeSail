import sys,os; sys.path.insert(0,os.getcwd())
from datetime import datetime
from multiprocessing import Pool
from freesail.api.session import make_world
from freesail.core.world import Scenario
import freesail.world.captains as C
def go(a):
    kind,wd=a; NM=1852
    w=make_world(7,"data/ships/brig.yaml",Scenario(start_time=datetime(1805,6,12,6,0),wind_from_deg=float(wd),wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":47.3790,"lon_deg":-2.6618},ship_heading_deg=290.0,region="biscay-north",ports=[]))
    goal="47 22.42 N 4 43.57 W"; mark="47 25.6 N 2 54.6 W"
    if kind=="near":
        e=w.world_order(f"captain: intent bound for {goal} via {mark} [reason: a test]","the test"); least=99; at=None; n=0
        for k in range(60*6):
            w.run(60); r=w.chart.coast_distance(w.position)[0]/NM
            if r<least: least,at=r,(w.clock.tick,C.plain_position(w.position),round(w.chart.depth_at(w.position),1))
            if any(x.kind=="ship.aground" for x in w.log): break
        g=[(x.tick,x.text[:160]) for x in w.log if x.kind=="ship.aground"][:1]
        return kind,wd,e.data.get("result"),"least nm",round(least,3),at,"AGROUND" if g else "afloat",g,"end",w.clock.tick,C.plain_position(w.position),[x.text[:230] for x in w.log if x.kind in("captain.plan","helm.set")][:3]
    from freesail.world.ships import vessel_from_spec
    from freesail.world.geo import Position
    v=vessel_from_spec(w,{"description":"merchant brig","name":"Hope","nation":"britain","position":Position(47.3790,-2.6618),"goal":"bound for 47 22.74 N 2 39.71 W","colours":"shown","intent":"bound for 47 22.74 N 2 39.71 W"},1); v.brain._plan=lambda: ""; v.plan=[("to",Position(47+25.6/60,-(2+54.6/60)),"the mark"),("to",Position(47.3737,-4.7261),"the goal")]; w.sea_vessels.vessels=[v]; least=99; at=None; dry=0
    for k in range(60*24):
        w.clock.tick+=60; v.brain.tick(); v.tick(w,60.0); r=w.chart.coast_distance(v.position)[0]/NM; d=w.chart.depth_at(v.position); dry+=d is not None and d<0
        if r<least: least,at=r,(w.clock.tick,C.plain_position(v.position),None if d is None else round(d,1))
        if v.done: break
    return kind,wd,"least nm",round(least,3),at,"dry minutes",dry,"end",w.clock.tick,C.plain_position(v.position),v.done
if __name__=="__main__":
    with Pool(4) as p:
        for r in p.imap(go,[("far",0),("far",180),("far",270),("near",0),("near",180),("near",90)]): print(*r,sep=" | ",flush=True)
