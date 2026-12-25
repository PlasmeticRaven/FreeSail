"""For each port of the trial: the first hour by day at which the captain's own reading of the tide is the ebb (or 5 where he reads none)."""
import sys,os,json; sys.path[:0]=[os.getcwd()]
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.captains import Perception
S="/scratch"; B=json.load(open(S+"/berths.json")); D=json.load(open(S+"/marks344.json")); o={}
for k,v in sorted(D.items()):
    if v.get("today") is None or v["n"]==1: continue
    b=B[k]; r=[]
    for h in range(4,17):
        w=make_world(7,"data/ships/cutter.yaml",Scenario(start_time=datetime(1805,6,12,h,0),wind_from_deg=270.0,wind_speed_kn=5.0,gustiness=0,variability=0,position={"lat_deg":b[0],"lon_deg":b[1]},chart="atlantic-east",ports=[k],nation=b[2]))
        w.run(1); r.append(Perception.read(w).tide_is("ebb"))
    h=next((4+i for i in range(1,len(r)) if r[i] and not r[i-1]),None)
    if h is None: h=next((4+i for i,x in enumerate(r) if x),5)
    o[k]=h; print(k,h,r,flush=True)
json.dump(o,open(S+"/hours.json","w"))
