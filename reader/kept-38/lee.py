# ruff: noqa
"""Left hove to in Mount's Bay with the Lizard's land to leeward, and it blows harder: is she taken up in time? python lee.py <from, degrees>@<knots> <near|far> [hours] [lat lon]"""
import sys
import tests.test_captain_away as A
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
from freesail.world.captains import Perception
at=(float(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else (50.04,-5.42)
w,x,h=A._his_ship_and_he_away("heave to",at=at); 
if sys.argv[2]=="near": w.scenario.crewed={"range_nm":200.0}
else: w.submit("fill away"); w.run(240); print("  ",w.submit("steer southwest").text[:80])
import math; d,k=sys.argv[1].split("@"); w.wind.follow(math.radians(float(d)),float(k)*0.514444)  # the scene's steady wind, set by my hand once he is aboard us
last=None
for i in range(int(sys.argv[3] if len(sys.argv)>3 else 8)*12):
    w.run(300); v=x.vessel; c=x.captain; lee=None
    try: q=Perception.read(x); lee,wind=q.lee_land_nm,q.wind_kn
    except Exception as e: wind=None
    k=(x.awake,c.left,(v.plan or [("-",)])[0][0] if not x.awake else str(x.readings.value("manoeuvre_in_hand")),bool(x.ship.extra.get("aground")) or v.state,c.state)
    if k!=last or i%12==11: print(f"  {(i+1)/12:5.2f} h awake {k[0]} left {k[1]!r} {k[2]} | {k[3]} {k[4]} | wind {wind} lee land {lee} | at {x.position.lat_deg:.3f} {x.position.lon_deg:.3f} {v.speed_kn:.1f} kn",flush=True); last=k
print("  ",[e.text[:200] for e in x.log if "takes her up" in e.text or e.kind in("ship.aground","ship.lost","ship.wrecked")][:5])
