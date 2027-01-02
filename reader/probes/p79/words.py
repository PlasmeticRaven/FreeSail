"""V79: what ship_view says from every place in every ship, by every way of asking. From a tree's root."""
import sys,re; sys.path[:0]=[".","tests"]
from datetime import datetime
from pathlib import Path
from test_picture_gl import _Kept,OFF_CARTAGENA
from freesail.agents import tools,pictures as P
from freesail.ui.painter import Painter,ORBIT
from freesail.api.session import make_world
from freesail.core.world import Scenario
for f in sorted(Path("data/ships").glob("*.yaml")):
    if f.stem.startswith("boat") or f.stem=="frigate-36": continue
    try: w=make_world(7,str(f),Scenario(wind_speed_kn=8.0,region="mediterranean-west",position={"lat_deg":OFF_CARTAGENA[0],"lon_deg":OFF_CARTAGENA[1]},start_time=datetime(1805,6,14,12,0)))
    except Exception as e: print(f.stem,type(e).__name__); continue
    w.run(60); k=_Kept(); P.set_painter(w,Painter(canvas=k,gl=True,orbit=ORBIT))
    for o in ("go to the cabin","go to the gunroom","go to the galley","go to the sick berth","go to the hold","come on deck","go aloft"):
        s=w.submit(o); w.run(1)
        for how in ({},{"facing":"180"},{"glass":"low","facing":"180"},{"orbit":"yes"},{"focused_on":"the brig"}):
            g=tools.ship_view(w,"captain",**how); a=k.asked[-1].get("aim") if k.asked else None
            print(f.stem,o,s.kind,how,repr(g["words"] if isinstance(g,dict) else g)[:400],len(k.asked),a)
