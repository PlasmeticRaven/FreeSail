import sys,os; os.chdir("/home/user/wt-dart"); sys.path[:0]=["/home/user/wt-dart"]
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import Position as P, bearing_and_distance as bd
UP=[(50.3358,-3.5542),(50.3393,-3.5610),(50.3420,-3.5637),(50.3442,-3.5658),(50.3450,-3.5683),(50.3453,-3.5712),(50.3462,-3.5742),(50.3480,-3.5753),(50.3503,-3.5744)]
def go(ship,out,wind,start=None,say=12,near=120.,step=15,kn=9.0,sail="set the topsails"):
    way=UP[::-1]+[(50.3345,-3.5490)] if out else [(50.3345,-3.5490)]+UP
    if start: way=start
    (la,lo),m=way[0],[P(*p) for p in way[1:]]; b0=bd(P(la,lo),m[0])[0]
    w=make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,14,12,30),wind_from_deg=wind,wind_speed_kn=kn,gustiness=0.,variability=0.,ship_heading_deg=b0,ship_speed_kn=3.,position={"lat_deg":la,"lon_deg":lo},chart="atlantic-east",ports=["dartmouth"],nation="britain"))
    print(ship,"out" if out else "in",w.submit(sail).text[:80]); st=None; T=float(w.ship.hull.spec.draught_m); least=99
    for k in range(600):
        while m and bd(w.position,m[0])[1]<near: m.pop(0)
        if not m: print("  THROUGH in",k*step/60,"min, least under her",round(least,1)); return
        c=round(bd(w.position,m[0])[0])%360
        if c!=st: st=c; w.submit(f"steer {c:03d}")
        w.run(step); d=w.chart.depth_at(w.position); u=w.tide_height_m+d-T; least=min(least,u)
        if k%say==0 or w.ground.aground: print(f"  {k*step:5d}s {w.position.lat_deg:.4f} {-w.position.lon_deg:.4f} steer {c:03d} heading {math.degrees(w.ship.dyn.heading)%360:.0f} speed {w.ship.dyn.u*1.944 if hasattr(w.ship.dyn,'u') else -1:.1f} depth {d:.1f} under {u:.1f}")
        if w.ground.aground:
            print("  AGROUND",[e.text[:160] for e in list(w.log)[-4:]]); return
import math
if __name__=="__main__":
    go("brig",False,160.); go("brig",True,20.)
