"""V79: guns run out, a brig at bearings across the beam: what a model in the galley and the sick berth is told, whole, and how dark the picture is. From a tree's root."""
import sys,io; sys.path[:0]=[".","tests"]
import test_below as B
from freesail.agents import tools,pictures as P
from freesail.ui.painter import Painter,ORBIT
from freesail.world.geo import destination
from PIL import Image,ImageStat
import math
p=Painter(gl=True,orbit=ORBIT,wait_s=60); w=B._at_sea(astern=90.0); P.set_painter(w,p); w.submit("clear for action")
for _ in range(60):
    w.run(60)
    if w.ship.extra.get("cleared"): break
for x in ("beat to quarters","cast loose the guns"): w.submit(x); w.run(480)
v=w.vessels.vessels[0]; first=True
for place in ("galley","sick berth"):
    w.submit(f"go to the {place}")
    for b in (60,75,90,105,120,240,255,270,285,300):
        v.position=destination(w.position,math.degrees(float(w.ship.heading))+b,700.0)
        g=tools.ship_view(w,"captain",focused_on="the brig"); ok=isinstance(g,dict) and "picture" in g
        if ok: im=Image.open(io.BytesIO(list(p._kept.values())[-1].data)).convert("L").crop((0,60,1280,720)); print(place,b,"mean light",round(ImageStat.Stat(im).mean[0]),"|",g["words"] if first or place!="galley" and b==90 else "",flush=True); first=False
        else: print(place,b,str(g)[:80],flush=True)
p.close()
