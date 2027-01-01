"""V64: another ship's boat's oars as the page is served them, by distance, day and dark. from a tree's root."""
import sys; sys.path[:0]=["tests","."]
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import destination
from freesail.api import viewer_ships as V, queries
for hour in (10,23):
    w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=270.0,wind_speed_kn=6.0,gustiness=0.0,variability=0.0,position={"lat_deg":49.6,"lon_deg":-5.2},region="channel-west",ports=["falmouth"],nation="britain"))
    w.run(5); own=w.own; w.submit("go to the launch"); w.submit("out oars"); w.submit("give way"); w.run(60); b=w.own; w.follow(str(own.id)) if hasattr(w,"follow") else None; print("hour",hour,"followed",w.own.ship.name)
    for m in (100,900,1400,1600,2500):
        q=destination(own.position,90.0,float(m)); b.vessel.position=q; b.__dict__["_position"]=q; w.run(61)
        s=queries.snapshot(w); print("  set",m,[(round(x["range_m"]),x["snap"].get("oars"),len(x["snap"].get("lines") or ())) for x in s.get("ships") or []],flush=True)
