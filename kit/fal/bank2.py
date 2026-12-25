"""Out of Carrick Road on the pilot's course at a state of the tide. bank2.py ROOT SHIP COURSE STATE WIND"""
import sys,os,math; root,ship,course,state,wf=sys.argv[1:6]; start=sys.argv[6] if len(sys.argv)>6 else 'road'; sys.path.insert(0,root); os.chdir(root)
from datetime import datetime,timedelta
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.ports import load_port,port_files
from freesail.world.chart import load_chart
from freesail.world.tide import load_tide
from freesail.world.geo import bearing_and_distance as bd
c=load_chart("channel-west"); a=load_port(port_files()["falmouth"],c).anchorage.position; rock=c.features["black-rock-falmouth"].position
from freesail.world.geo import Position as PP
if start=='middle': a=PP(50.1631,-5.0377)
def mk(t): return make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=t,wind_from_deg=float(wf),wind_speed_kn=11.0,gustiness=0.0,variability=0.0,ship_heading_deg=float(course),ship_speed_kn=2.0,position={"lat_deg":a.lat_deg,"lon_deg":a.lon_deg},chart="channel-west",ports=["falmouth"],nation="britain"))
# a spring's low water: June 1805, new moon of the 27th
import functools
@functools.lru_cache(None)
def level(k):
    w=TW; return float(w.tide.height_at(a,w_time(k)))
if not os.path.exists("/scratch/p147/fal/lw.txt"):
    best=None
    w=mk(datetime(1805,6,27,0,0)); hs=[]
    for k in range(0,3*24*4):
        w=w; hs.append((w.tide_height_m,w.clock.now if hasattr(w.clock,"now") else None)); break
t0=datetime(1805,6,28,0,0)
def height(t): return mk(t).tide_height_m
import json
f="/scratch/p147/fal/lw.json"
if os.path.exists(f): d=json.load(open(f))
else:
    H=[(height(t0+timedelta(minutes=20*k)),20*k) for k in range(0,45)]; d={"H":H}; json.dump(d,open(f,"w"))
H=d["H"]; lo=min(H); hi=max(H); half=min((x for x in H if x[1]>lo[1]),key=lambda x:abs(x[0]-(lo[0]+hi[0])/2)) if any(x[1]>lo[1] for x in H) else min(H,key=lambda x:abs(x[0]-(lo[0]+hi[0])/2))
ebb=min((x for x in H if hi[1]<x[1]<lo[1]),key=lambda x:abs(x[0]-(lo[0]+hi[0])/2)) if any(hi[1]<x[1]<lo[1] for x in H) else None
pick={"low":lo,"half":half,"high":hi,"ebb":ebb}[state]
w=mk(t0+timedelta(minutes=pick[1]-10)); w.submit("set plain sail"); w.submit(f"steer {course}")
dr=float(w.ship.hull.spec.draught_m); least=9e9; near=9e9; struck=None
for k in range(400):
    w.run(10); u=w.tide_height_m+float(w.chart.depth_at(w.position))-dr
    if u<least: least,at=u,(w.clock.tick,round(bd(a,w.position)[1]))
    near=min(near,bd(w.position,rock)[1])
    if w.ground.aground: struck=[e.text[:120] for e in w.log if "ground" in e.kind][-1:]; break
    if bd(a,w.position)[1]>3600: break
print(start,ship,course,state,"wind",wf,"| tide %.2f to %.2f"%(pick[0],w.tide_height_m),"| draws %.2f least under her %.2f at"%(dr,least),at,"| rock %.0f m"%near,"| STRUCK %s"%struck if struck else "| clear, %d s"%w.clock.tick,flush=True)
