# ruff: noqa
"""An anchor order that waits its turn and is refused then: is the cast already gone?"""
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
for orders in (["let go the best bower",3,"heave the lead","let go the best bower"],["let go the best bower",3,"heave the log","come to an anchor"]):
    sc=Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=0.0,wind_speed_kn=10.0,gustiness=0.0,variability=0.0,position=dict(lat_deg=50.105,lon_deg=-5.035),region="channel-west",ship_heading_deg=100.0,ship_speed_kn=3.0)
    w=make_world(7,"data/ships/frigate-36.yaml",sc)
    for o in orders:
        if isinstance(o,int): w.run(o)
        else: e=w.submit(o); print(o,"->",e.kind,e.text[:140])
    w.run(900); print([(e.tick,e.kind,e.text[:130]) for e in w.log if e.kind in("work.belayed","sounding","evolution.failed","ship.anchored","ship.log_hove") or "Belayed" in e.text],"\n")
