"""make DIR / open DIR: a boat veered astern under way in a breeze, sailed two hours; the trunk's save on the hash by its journal."""
import os, sys
from datetime import datetime
from freesail.api.session import make_world, ship_factory
from freesail.core import replay
from freesail.core.world import Scenario
def st(w):
    p=w.own.position; h=w.ship.extra.get("boat_in_tow") or ()
    return f"{p.lat_deg:.5f} {p.lon_deg:.5f} {w.ship.dyn.speed*1.944:.2f}kn astern={[round(x.wetted_area,1) for x in h]}"
mode,d=sys.argv[1:3]; os.makedirs(d,exist_ok=True)
for s in ("bilander","smack","merchant-brig","corvette-20","razee-44"):
    p=f"{d}/{s}.json"
    if mode=="make":
        w=make_world(7,f"data/ships/{s}.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=9.0,
          gustiness=0.0,variability=0.0,position={"lat_deg":49.6,"lon_deg":-5.2},region="channel-west",ports=["falmouth"],nation="britain"))
        w.run(5); print(s,"before",st(w))
        print("   ",w.submit("veer the boat astern").text); w.run(900); print("    15min",st(w))
        for o in ("steer south","set all plain sail"):
            print("   ",o,"->",w.submit(o).text[:100])
        w.run(5400); print("    end",st(w)); print("    ",[e.text[:130] for e in w.log if "boat" in e.kind or "boat" in e.text.lower()][-3:])
        replay.save_to_file(w,p); [os.remove(f"{d}/{f}") for f in os.listdir(d) if f.startswith(s+".") and not f.endswith(".json")]
    else:
        w,r=replay.load_report(p,ship_factory); print(s,st(w)); print("   ",r.words,flush=True)
