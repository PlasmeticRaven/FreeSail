"""V70: the painter's pictures of guns in ships of my choosing, worked by orders. from a tree's root."""
import sys,math; sys.path[:0]=["."]
from datetime import datetime
from pathlib import Path
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.agents import pictures as P
from freesail.world.geo import destination,Position
OUT=Path(sys.argv[0]).parent/"o"; AT=Position(49.0,-7.0)
def world(ship="frigate-36",when=datetime(1805,6,14,10,0),wind=8.0,**k):
    return make_world(7,f"data/ships/{ship}.yaml",Scenario(wind_speed_kn=wind,region="channel-west",position={"lat_deg":AT.lat_deg,"lon_deg":AT.lon_deg},start_time=when,**k))
_P=[None]
def shot(w,name,deg=0,glass="none",place="quarterdeck",orbit=False):
    from freesail.ui.painter import Painter,ORBIT
    if _P[0] is None: _P[0]=Painter(gl=True,orbit=ORBIT,wait_s=60)
    seat=P.Seat(hull=w.own,hull_id=str(getattr(w.own,"id","the ship")),station="captain")
    pic=_P[0].paint_for(w,seat,P.SHIP,f"{deg:.0f}","now",aim=None if orbit else {"deck":True,"glass":glass,"stand":{"place":place}})
    if isinstance(pic,str): print(name,"NO PICTURE",pic,_P[0].last_fault); return
    OUT.mkdir(exist_ok=True); (OUT/f"{name}.png").write_bytes(pic.data)
def say(w,o): t=w.submit(o); print("  >",o,"|",t.kind,"|",t.text[:140],flush=True); return t
