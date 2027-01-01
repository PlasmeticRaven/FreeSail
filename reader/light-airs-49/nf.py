import sys,os
tree,stem=sys.argv[1:3]; os.chdir(tree); sys.path.insert(0,tree)
from datetime import datetime
from freesail.world.ships import polar_of
import tests.test_known_truths as T
mw=T.make_world; units=T.units; Sc=T.Scenario
path=f"data/ships/{stem}.yaml"
for w in (0.0,1.0,2.0,3.0,5.0,7.0,10.0):
  for off in (60,90,135,180):
    far=polar_of(path).speed_kn(off,w)
    sc=Sc(wind_from_deg=0.0,wind_speed_kn=w,gustiness=0.0,variability=0.0,ship_heading_deg=float(360-off),ship_speed_kn=far,start_time=datetime(1805,6,1,10,0))
    wd=mw(7,path,sc)
    for o in ("call all hands","set plain sail",f"steer {360-off:03d}"): wd.submit(o)
    for _ in range(25): wd.run(120); wd.submit("trim sails")
    n=units.ms_to_knots(wd.ship.dyn.u); h=units.rad_to_deg(wd.ship.dyn.heading)%360
    print(f"{stem:16s} wind {w:4.1f} off {off:3d} far {far:5.2f} near {n:5.2f} diff {far-n:+.2f} head {h:.0f} (asked {360-off})",flush=True)
