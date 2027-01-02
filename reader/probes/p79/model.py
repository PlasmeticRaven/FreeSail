"""V79: a model's picture from each room, all round, by day, night and cleared; and a brig asked for by name from every side. From a tree's root."""
import sys,io; sys.path[:0]=[".","tests"]
import test_below as B
from freesail.agents import tools,pictures as P
from freesail.ui.painter import Painter,ORBIT
from pathlib import Path
from datetime import timedelta
O=Path("/tmp/claude-0/s/189813301343/scratchpad/p79/o"); p=Painter(gl=True,orbit=ORBIT,wait_s=60)
def see(w,n,**k):
    got=tools.ship_view(w,"captain",**k)
    if isinstance(got,dict) and "picture" in got:
        if n: (O/f"{n}.png").write_bytes(list(p._kept.values())[-1].data)
        return got["words"]
    return str(got)
what=sys.argv[1]
if what=="named":
    for brg in (172,150,125,110,90,60,0):
        w=B._at_sea(astern=float(brg)); P.set_painter(w,p); o=[]
        for place in ("cabin","galley","gunroom"):
            w.submit(f"go to the {place}"); o.append((place,see(w,f"n{brg}-{place}",focused_on="the brig")[:95]))
        print(brg,o,flush=True)
else:
    w=B._at_sea(); P.set_painter(w,p)
    if what in ("cleared","cleared-night"):
        print(w.submit("clear for action").text[:90])
        for _ in range(60):
            w.run(60)
            if w.ship.extra.get("cleared"): break
        print("cleared:",w.ship.extra.get("cleared"))
        for x in ("beat to quarters","run out the guns"): print(w.submit(x).text[:120]); w.run(600)
    if what.endswith("night"):
        while w.daylight!="night": w.run(1800)
        print(w.submit("hoist a stern lantern").text[:80]); w.run(60)
    for place in ("cabin","gunroom","galley","sick berth"):
        print(w.submit(f"go to the {place}").text[:80])
        for f in ("0","90","180","270"): print("  ",place,f,see(w,f"{what}-{place.replace(' ','')}-{f}",facing=f)[:330].replace("\n"," "),flush=True)
p.close()
