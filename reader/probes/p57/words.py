"""The names a captain may use, and 'the boat' with one already astern. From a tree's root."""
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
def sea(s):
    return make_world(7,f"data/ships/{s}.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=0.5,gustiness=0.0,
      variability=0.0,position={"lat_deg":49.6,"lon_deg":-5.2},region="channel-west",ports=["falmouth"],nation="britain"))
for s,words in {"frigate-36":["the launch","the cutter","the second cutter","the jolly boat","the gig","the long-boat","my boat","the barge"],
  "merchant-brig":["the long-boat","the long boat","the longboat","the launch","the jolly-boat"],"three-decker":["the second launch","the small cutter","the cutter"],
  "cutter":["the punt","the yawl"],"smack":["the boat"]}.items():
    for x in words:
        w=sea(s); w.run(3); own=w.own; t=w.submit(f"go to {x}").text
        print(f"{s:14s} go to {x}: ", w.own.ship.name if w.own is not own else t[:110],flush=True)
for s in ("merchant-brig","privateer-schooner","polacre-of-war","frigate-36"):
    w=sea(s); w.run(3); own=w.own; w.submit("veer the boat astern"); w.run(1200)
    a=w.submit("go to the boat").text; print(s,"one astern: go to the boat ->",w.own.ship.name if w.own is not own else a[:140],"|",[e.text[:110] for e in own.log if e.kind=="boat.manned"][-1:],flush=True)
    w=sea(s); w.run(3); w.submit("veer the boat astern"); w.run(1200); print("    tow ->",w.submit("tow her with the boat").text[:130],flush=True)
