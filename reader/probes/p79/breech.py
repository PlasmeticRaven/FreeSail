"""V79: the glass from the galley and the sick berth with her guns cast loose, run out, and in peace with one side out; how bright the picture is. From a tree's root."""
import sys,io; sys.path[:0]=[".","tests"]
import test_below as B
from freesail.agents import tools,pictures as P
from freesail.ui.painter import Painter,ORBIT
from freesail.api.queries import ship_graph
from PIL import Image,ImageStat
from pathlib import Path
O=Path("/tmp/claude-0/s/189813301343/scratchpad/p79/o"); p=Painter(gl=True,orbit=ORBIT,wait_s=60)
w=B._at_sea(astern=90.0); P.set_painter(w,p)
g=ship_graph(w.ship); print([(q["x_m"],q["guns"]) for q in g["ports"] if q["deck"]=="upper"][:4],[(q["x_m"],q["guns"]) for q in g["ports"] if q["deck"]=="upper"][-4:])
def look(tag):
    for place in ("galley","sick berth"):
        w.submit(f"go to the {place}")
        for f in ("90","270"):
            r=tools.ship_view(w,"captain",facing=f,glass="low"); ok=isinstance(r,dict) and "picture" in r
            if not ok: print(tag,place,f,"REFUSED",str(r)[:150]); continue
            d=list(p._kept.values())[-1]; im=Image.open(io.BytesIO(d.data)).convert("L").crop((0,60,1280,720))
            print(tag,place,f,"light",round(ImageStat.Stat(im).mean[0]),"|",(r["words"] if ok else str(r))[:100],flush=True)
            (O/f"br-{tag}-{place.replace(' ','')}-{f}.png").write_bytes(d.data)
    w.submit("come on deck")
from collections import Counter
st=lambda: Counter(str(getattr(x,"state",None)) for x in w.ship.battery.guns) if hasattr(w.ship,"battery") else None
look("peace"); print(w.submit("beat to quarters").text[:60]); w.run(400); print(w.submit("cast loose the guns").text[:90]); w.run(60); look("loose1"); w.run(900); look("out")
p.close()
