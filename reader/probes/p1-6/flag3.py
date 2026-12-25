import sys,math,dataclasses; sys.path[:0]=[".","tests"]
from datetime import datetime
from tests.test_known_truths import SEED,_a_cutter_crewed,_action_scenario
from tests.test_ships_in_sight import _with_a_cutter
from freesail.world.geo import destination
from freesail.api import viewer_ships as V
def row(w,tag):
    i=w.readings.value("strangers")["items"]; s=V.ships(w)
    for a,b in zip(i,s): print(f"  {tag}: {b['range_m']:.0f} m made_out {a['made_out']} nation {a['nation']} glass? known '{a['known'][-60:]}' | page flags {[f['words'] for f in b['snap']['flags']]} hoists {len(b['snap']['hoists'])}")
    if not i: print("  ",tag,"none in sight; page",len(s))
for c in(18.,19.8,20.9,30.,50.):
    w,v=_with_a_cutter(c); w.run(60); row(w,f"{c} cables plain")
w,v=_with_a_cutter(25.4); w.run(60); print(" ",w.submit("the glass on the sail").text[:70]); w.run(120); row(w,"glass, 4.7 km")
# she goes off after being read by the glass, and shifts her colours far away
for nm in(3.5,5.0,8.0):
    p=destination(w.position,90,nm*1852); v.position=p
    if v.crew is not None:
        try: v.crew.position=p
        except Exception: pass
    from freesail.world import signals as S
    c=S.vessel_locker(v).colours; S.set_colours(c,w.nations,"false","britain",w.clock.tick)
    w.run(60); row(w,f"gone off to {nm} nm, British colours hoisted there")
