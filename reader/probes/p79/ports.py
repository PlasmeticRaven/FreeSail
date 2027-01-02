"""V79: cleared, cast loose, loaded and run out, a brig on the beam: what a model is told from each room, by name; and the picture to that side. From a tree's root."""
import sys; sys.path[:0]=[".","tests"]
import test_below as B
from freesail.agents import tools,pictures as P
from freesail.ui.painter import Painter,ORBIT
from pathlib import Path
O=Path("/tmp/claude-0/s/189813301343/scratchpad/p79/o"); p=Painter(gl=True,orbit=ORBIT,wait_s=60)
w=B._at_sea(astern=90.0); P.set_painter(w,p)
w.submit("clear for action")
for _ in range(60):
    w.run(60)
    if w.ship.extra.get("cleared"): break
for x in ("beat to quarters","cast loose the guns","load the guns","run out the guns"): print(x,"|",w.submit(x).text[:110]); w.run(240)
from freesail.world.geo import bearing_and_distance,destination
import math
v=next(iter(w.vessels)) if not hasattr(w.vessels,"vessels") else w.vessels.vessels[0]
v.position=destination(w.position,math.degrees(float(w.ship.heading))+90.0,700.0)
print("guns run out:",w.submit("how are the guns").text[:200] if 0 else str(getattr(w.ship,"extra",{}).get("run_out")))
print("brig",[round(x) for x in bearing_and_distance(w.position,v.position)],"head",round(math.degrees(float(w.ship.heading))%360),"cleared",w.ship.extra.get("cleared"))
for place in ("quarterdeck","cabin","galley","sick berth"):
    w.submit("come on deck" if place=="quarterdeck" else f"go to the {place}")
    for k in ({"focused_on":"the brig"},{"facing":"90"}):
        g=tools.ship_view(w,"captain",**k); ok=isinstance(g,dict) and "picture" in g
        if ok: (O/f"port-{place.replace(' ','')}-{list(k)[0]}.png").write_bytes(list(p._kept.values())[-1].data)
        print(place,k,(g["words"] if ok else str(g))[:110],flush=True)
p.close()
