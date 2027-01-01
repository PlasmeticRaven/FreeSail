"""V68: the painter's pictures of the marks from places of my choosing. from a tree's root."""
import sys,math; sys.path[:0]=["."]
from datetime import datetime,timedelta
from pathlib import Path
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.chart import load_chart
from freesail.world.geo import bearing_and_distance,destination,Position
from freesail.api import viewer_coast as V, viewer_marks as M
from freesail.agents import pictures as P
OUT=Path(sys.argv[0]).parent/"o"
CH=load_chart("atlantic-east")
def world(pos,when,region="atlantic-east",wind=12.0,sky=None,heading=0.0,**k):
    sc=Scenario(wind_speed_kn=wind,region=region,position={"lat_deg":pos.lat_deg,"lon_deg":pos.lon_deg},start_time=when,**k)
    w=make_world(7,"data/ships/frigate-36.yaml",sc); return w
def off(fid,bearing,nm): return destination(CH.features[fid].position,bearing,nm*1852.0)
def painter():
    from freesail.ui.painter import Painter
    import inspect, freesail.ui.painter as U
    o=getattr(U,"ORBIT",None)
    if o is None:
        import freesail.ui.server as SV; o=getattr(SV,"ORBIT",None)
    return Painter(gl=True,orbit=o or {"tilt_deg":70.0},wait_s=60)
_P=[None]
def shot(w,name,at=None,glass="none",deg=None):
    if _P[0] is None: _P[0]=painter()
    if at is not None: b,d=bearing_and_distance(w.position,at); deg=(b-math.degrees(float(w.ship.heading)))%360
    seat=P.Seat(hull=w.own,hull_id=str(getattr(w.own,"id","the ship")),station="captain") if "station" in P.Seat.__dataclass_fields__ else None
    pic=_P[0].paint_for(w,seat,P.SHIP,f"{deg:.0f}","now",aim={"deck":True,"glass":glass,"stand":{"place":"quarterdeck"}})
    if isinstance(pic,str): print(name,"NO PICTURE",pic,_P[0].last_fault); return
    OUT.mkdir(exist_ok=True); (OUT/f"{name}.png").write_bytes(pic.data); print(name,pic.width if hasattr(pic,"width") else "",flush=True)
def served(w): return V.coast_view(w)
def ids(w): return {s.feature.id:s for s in V.what_is_asked(w)[6].sights}
