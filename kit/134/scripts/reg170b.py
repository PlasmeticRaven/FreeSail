"""The same starts and ports as reg170.py, asked of a far ship's captain by the guards' road: how many are still refused."""
import sys, os, random, time, json
sys.path.insert(0,os.getcwd()); sys.path.insert(1,"/scratch")
import freesail; assert freesail.__file__.startswith(os.getcwd())
import hl; from hl import *
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.brains import _plan_of_legs
from freesail.world.ships import vessel_from_spec
for reg in sys.argv[1:]:
    a,b,c,d=BOX[reg]; w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":(a+b)/2,"lon_deg":(c+d)/2},region=reg))
    pl=C.Planner(w); r=random.Random(170); st=[]
    while len(st)<12:
        p=Position(round(r.uniform(a,b),1),round(r.uniform(c,d),1))
        try:
            if sea(w.chart,p,20,5*NM): st.append(p)
        except Exception: pass
    ps=[p for p in w.dealings.ports.values() if a<=p.anchorage.position.lat_deg<=b and c<=p.anchorage.position.lon_deg<=d and w.chart.depth_at(p.anchorage.position) is not None]
    n=0; old=[]; still=[]; T=[]
    for i,s in enumerate(st):
        at=C.plain_position(s); v=vessel_from_spec(w,{"description":"merchant brig","name":f"Hope{i}","nation":"britain","position":s,"goal":"bound for "+at,"intent":"bound for "+at},900+i); w.sea_vessels.add(v)
        for p in ps:
            n+=1
            if not land_crossing(w,s,_plan_of_legs(pl.legs_for(C.read_intent(w,f"bound for {p.name}"),s,""))): continue
            t=time.time(); no=v.brain.refuses(f"bound for {p.name}"); T.append(round(time.time()-t,2)); old.append(p.id)
            if no: still.append((p.name,s.lat_deg,s.lon_deg,no[:90]))
    print(json.dumps(dict(reg=reg,plans=n,refused_as_first_laid=len(old),still=len(still),which=still,slowest=max(T or [0]),mean=round(sum(T)/max(1,len(T)),2))),flush=True)
