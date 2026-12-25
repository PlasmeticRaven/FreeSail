import sys, os; sys.path[:0]=[os.getcwd(), "/scratch"]
import reach330 as R
from datetime import datetime
from freesail.core.world import Scenario
from freesail.world.geo import destination
from tests.test_brains import FRIGATE, make_world
w = make_world(7, FRIGATE, Scenario(start_time=datetime(1805,6,12,10,0), wind_from_deg=270.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0, position={"lat_deg":50.32,"lon_deg":-3.54}, region="channel-mid", ports=["dartmouth"], nation="britain"))
c=w.chart; f=c.features["the-blackstone-dartmouth"]
print(f.name,f.kind,"extent",f.extent_m,"height",f.height_m,"dries",f.dries_m,"head",f.head_above_datum_m())
for d in (20,90,162,190):
    p=destination(f.position,90.0,d); print(d, c.danger_under(p,0.0,20.0,2.6,4.87))
c.line_passes(destination(f.position,0.0,2000), destination(destination(f.position,90.0,120),180.0,2000), 0.0)
for fid in ("lugo-rock","black-rock-falmouth"):
    g=c.features[fid]; print(fid,g.extent_m,g.head_above_datum_m())
    for d in (60,140,190): print(d, c.danger_under(destination(g.position,90.0,d),0.0,20.0,2.6,0.0))
    c.line_passes(destination(destination(g.position,0.0,2000),90.0,140), destination(destination(g.position,90.0,140),180.0,2000), 0.0)
for t in R.table(): print(t)
