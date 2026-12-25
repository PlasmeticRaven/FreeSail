# ruff: noqa
"""Orders before an anchor, on three companies: what was dropped, put off, told, and left unfinished. python anchor_scenes.py [deep]"""
import sys
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
D={"brig-merchant":"data/ships/merchant-brig.yaml","brig":"data/ships/brig.yaml","frigate":"data/ships/frigate-36.yaml","cutter":"data/ships/cutter.yaml"}
SHOAL=dict(lat_deg=50.105,lon_deg=-5.035); DEEP=dict(lat_deg=49.3,lon_deg=-6.6)
SC=[("brace, let go",["brace sharp up","let go the anchor"],SHOAL),
("set sail, let go",["set the topsails","let go the anchor"],SHOAL),
("set, lead, let go",["set the topsails","set the jib","heave the lead","let go the anchor"],SHOAL),
("set, lead, come to",["set the topsails","heave the lead","come to an anchor"],SHOAL),
("lead, tack, come to",["set plain sail",900,"heave the lead","tack ship","come to an anchor"],SHOAL),
("lead, let go in the deep",["heave the lead","let go the anchor"],DEEP),
("lead, come to in the deep",["heave the lead","come to an anchor"],DEEP),
("tack, lead, let go in the deep",["set plain sail",900,"tack ship",5,"heave the log","let go the anchor"],DEEP),
("lunar",["take a lunar","let go the anchor"],SHOAL),
("two anchors",["let go the best bower",400,"brace sharp up","heave the lead",3,"let go the small bower"],SHOAL)]
for sn in sys.argv[1:] or ["brig-merchant","frigate"]:
    for name,orders,at in SC:
        sc=Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=0.0,wind_speed_kn=10.0,gustiness=0.0,variability=0.0,position=at,region="channel-west",ship_heading_deg=100.0,ship_speed_kn=3.0)
        w=make_world(7,D[sn],sc); t0=0; print(f"== {sn}: {name}")
        for o in orders:
            if isinstance(o,int): w.run(o); continue
            e=w.submit(o); t0=w.clock.tick
            if e.kind!="order.accepted": print("   REFUSED",o,"|",e.text[:170])
        r=w.ship.extra["evolutions"]; never=None
        for i in range(120):
            w.run(15)
            if not r.instances: break
        ev=[(e.tick-t0,str(e.severity).split(".")[-1],e.kind,e.text[:150]) for e in w.log if e.tick>=t0-3 and (e.kind in("work.belayed","evolution.belayed","ship.anchored","evolution.failed","ship.brought_up","sounding") or "will follow" in e.text or "Not hands" in e.text)]
        for x in ev[:14]: print("  ",x)
        print("   LEFT",[(i.evo.id,i.subject_id,"paused" if i.paused else "waiting" if i.waiting else "at work") for i in r.instances],"at",w.clock.tick-t0,flush=True)
