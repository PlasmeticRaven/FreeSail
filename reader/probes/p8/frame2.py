import sys; sys.path[:0]=[".","tests"]
import tests.test_picture_gl as T, copy, os, io, base64, numpy as np
from PIL import Image
from freesail import units
from freesail.world.geo import destination
w=T._world(12); w.crewed_settings={"cap":0}
for i in range(14):
    off=destination(w.position,180.0+(i-6.5)*2.2,(5.0+(5*i)%14)*units.CABLE)
    T.put(w,"merchant brig","britain",{"lat_deg":off.lat_deg,"lon_deg":off.lon_deg},T.CRUISE,name="Brig %d"%i)
w.run(61); w.crewed_settings={"cap":12}
p=T.Painter(gl=True,wait_s=60.0); real=p.canvas.draw; keep=[]
p.canvas.draw=lambda r,s:(keep.append(copy.deepcopy(r)),real(r,s))[1]
def px(r): return np.asarray(Image.open(io.BytesIO(base64.b64decode(real(copy.deepcopy(r),60)["png"].split(",")[1]))).convert("RGB")).astype(int)
import statistics
for f in ("270",):
    ts=[]
    for _ in range(5):
        import time; a=time.time(); _x,rec=T._paint(p,w,f); ts.append((round(time.time()-a,2),round(rec["gl"]["total_ms"])))
    print("times",ts,flush=True)
    T._paint(p,w,f); r=keep[-1]; r.pop("chart",None); full=px(r); k=0; c=[]
    for s in r["snapshot"]["ships"]:
        q=copy.deepcopy(r); q["snapshot"]["ships"]=[x for x in q["snapshot"]["ships"] if x["key"]!=s["key"]]
        n=int((abs(px(q)-full).max(axis=2)>0).sum()); c.append(n); k+=n>0
    print(f,"ships whose going changes the picture:",k,"of",len(c),"pixels",c,flush=True)
os._exit(0)
