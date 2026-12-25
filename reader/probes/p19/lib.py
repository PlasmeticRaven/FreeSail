import sys,io,json,math,time,copy,base64; sys.path[:0]=[".","tests"]
import numpy as np
from PIL import Image
from datetime import datetime
from freesail import units
from freesail.agents import pictures as P
from freesail.agents.pictures import SHIP, Seat
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.ui.painter import ORBIT, Painter, Chromium
from freesail.world.geo import destination, bearing_and_distance as bd, Position
from tests.test_brains import put
from tests.test_picture_gl import _Kept
def world(ship="frigate-36",hour=12,minute=0,heading=90.,pos=(37.530,-0.985),seed=7,region="mediterranean-west",day=14,**k):
    kw=dict(wind_from_deg=0.,wind_speed_kn=8.,gustiness=0.,variability=0.,region=region,position={"lat_deg":pos[0],"lon_deg":pos[1]},start_time=datetime(1805,6,day,hour,minute),ship_heading_deg=heading); kw.update(k)
    return make_world(seed,"data/ships/%s.yaml"%ship,Scenario(**kw))
def seat(w): return Seat(None,str(getattr(w.own,"id","own")),"captain")
def at(w,brg,dist): p=destination(w.position,brg%360,dist); return {"lat_deg":p.lat_deg,"lon_deg":p.lon_deg}
def ask(w,facing="",gl=True,**aim):
    k=_Kept(); p=Painter(canvas=k,gl=gl,orbit=ORBIT); m=p.paint_for(w,seat(w),SHIP,facing,"now","",aim or None)
    return m if isinstance(m,str) else (m,k.asked[-1])
C=None
def draw(req):
    global C
    if C is None: C=Chromium()
    t=time.time(); g=C.draw(req,90.); g["wall"]=time.time()-t
    raw=base64.b64decode(g["png"].split(",")[1]); g["bytes"]=len(raw); g["img"]=np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"),dtype=float); return g
def without(req,key=None):
    r=copy.deepcopy(req); r["snapshot"]["ships"]=[s for s in r["snapshot"]["ships"] if key is not None and s["key"]!=key]; return r
def save(g,n): Image.fromarray(g["img"].astype("uint8")).save("/tmp/probes/p19/img/%s.png"%n)
