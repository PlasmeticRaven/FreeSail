"""V81: a brig at seven hundred metres all round, asked for by name from the cabin, the sick berth and the galley: in peace, run out, and cleared with the guns run out; told in the picture or not, and how light it is. HOW from a tree's root."""
import sys,io; sys.path[:0]=[".","tests"]; how=sys.argv[1]
import test_below as B, math
from freesail.agents import tools,pictures as P
from freesail.ui.painter import Painter,ORBIT
from freesail.world.geo import destination
from PIL import Image,ImageStat
O="/tmp/claude-0/s/189813301343/scratchpad/p81/o/"
p=Painter(gl=True,orbit=ORBIT,wait_s=60); w=B._at_sea(astern=90.0); P.set_painter(w,p)
if how=="cleared":
    w.submit("clear for action")
    for _ in range(60):
        w.run(60)
        if w.ship.extra.get("cleared"): break
if how!="peace":
    for x in ("beat to quarters","cast loose the guns","load"): w.submit(x); w.run(400)
    w.submit("run out the guns"); w.run(200)
v=w.vessels.vessels[0]; print(how,"cleared",w.ship.extra.get("cleared"),"heel",round(math.degrees(float(w.ship.dyn.heel)),1) if hasattr(w.ship.dyn,"heel") else None)
for place in ("cabin","sick berth","galley"):
    w.submit(f"go to the {place}"); row=[]
    for b in (0,30,48,52,60,75,90,105,118,121,135,150,180,210,225,239,242,255,270,285,300,308,312,330):
        v.position=destination(w.position,math.degrees(float(w.ship.heading))+b,700.0)
        g=tools.ship_view(w,"captain",focused_on="the brig")
        if not(isinstance(g,dict) and "picture" in g): row.append(f"{b}:no"); continue
        d=list(p._kept.values())[-1].data; im=Image.open(io.BytesIO(d)).convert("L").crop((0,60,1280,720)); m=round(ImageStat.Stat(im).mean[0])
        inn="in the picture" in g["words"]; row.append(f"{b}:{'IN' if inn else 'NOT-SAID'}/{m}")
        open(O+f"{how}-{place.replace(' ','')}-{b}.png","wb").write(d)
    print(place," ".join(row),flush=True)
p.close()
