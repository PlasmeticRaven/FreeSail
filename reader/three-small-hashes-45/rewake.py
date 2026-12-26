# ruff: noqa
"""A ship at anchor brought to full detail, asleep again, weighed there by her own business, and woken under way; and woken at anchor twice. python rewake.py"""
import sys; sys.argv=[sys.argv[0],"none","x"]
import anchored as A
from freesail.world import crews
from freesail.ship.parts import ground_tackle
def show(w,t):
    v=w.vessels.find("P"); tk=ground_tackle(v.crew.ship) if v.crew else None; print(f"  {t:22} tick {w.clock.tick} plan {str(v.plan[:1])[:60]} awake {bool(v.crew and v.crew.awake)} at_anchor {bool(v.crew and v.crew.at_anchor)} anchors",[str(a.state).split('.')[-1] for a in tk.anchors] if tk else None,f"{v.speed_kn:.1f} kn at {v.position.lat_deg:.4f} {v.position.lon_deg:.4f}","sails set",sum(s.is_set for s in v.crew.ship.sails.values()) if v.crew else None)
for case in("still at anchor","weighed asleep"):
    print("==",case); w=A.hand(); w.scenario.crewed={"cap":0}; v=w.vessels.find("P"); real=crews.settings; crews.settings=lambda world:(1,99.0,99.0)
    crews.promote(w,v); show(w,"woken"); w.run(600); show(w,"ten minutes"); crews.demote(w,v); crews.settings=lambda world:(0,0.0,0.0); w.run(600); show(w,"asleep")
    if case!="still at anchor":
        A.say(w,'ship "P": order carry on'); w.run(1800); show(w,"her own business")
    crews.settings=lambda world:(1,99.0,99.0); crews.promote(w,v); show(w,"woken again"); w.run(1200); show(w,"twenty minutes"); print("     ",[e.text[:90] for e in v.crew.log][-5:]); crews.settings=real
