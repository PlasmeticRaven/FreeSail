"""What the lookout, the master, the pilot and the instrument say of a rock of 50 m that she passes at half a cable, a quarter
and at the rock's own edge: run on the old tree and on the new. Usage: say330.py (cwd = tree)."""
import math, os, sys; sys.path[:0]=[os.getcwd()]
from dataclasses import replace, fields
from datetime import datetime
from freesail import units
from freesail.core.world import Scenario, World
from freesail.world.chart import load_chart, Feature
from freesail.world.geo import destination, bearing_and_distance
from freesail.api.readings import ahead_words
C=units.CABLE
chart=load_chart("channel-west"); rock=chart.find_feature("the Black Rock")
NEW="extent_by" in {f.name for f in fields(Feature)}
def scene(size,by,off,kn=4.0):
    kw={"extent_m":size}
    if NEW: kw["extent_by"]=by
    global W
    W=kw
    r=rock.position
    line=destination(r,90.0,off)            # she goes north, the rock to larboard at `off`
    start=destination(line,180.0,1500.0)
    sc=Scenario(start_time=datetime(1805,6,19,10,0),gustiness=0,variability=0,ship_heading_deg=0.0,position=start.to_dict(),region="channel-west")
    w=World(seed=7,scenario=sc); w.tide_state=None
    w.chart.features[rock.id]=replace(rock,**kw)
    end=destination(line,0.0,900.0)
    print(f"  the master: {w.navigation.shape_for(end,'the inner road')[1] if hasattr(w.navigation,'shape_for') else '?'}")
    a=ahead_words(w,start,0.0,units.knots_to_ms(kn)); print("  the instrument:",a and a["words"])
    for k in range(1,14):
        for _ in range(60): w.clock.advance()
        w._position=destination(start,0.0,k*units.knots_to_ms(kn)*60); w._geo_last=(w.ship_x,w.ship_y)
        for sev,kind,text,data in w.lookout.look(w):
            if kind=="lookout.land_ahead": print(f"  the lookout, {int(k)} min [{sev.name.lower()}]: {text}")
        t=w.chart.danger_under(w.position,0.0,20.0,2.6,0.0)
        if t: print(f"  STRIKES at minute {k}"); break
for size,by in ((50.0,"source"),(50.0,"judged"),(0.0,"")):
    for name,off in (("half a cable",C/2),("a quarter of a cable",C/4),("the rock's edge",(size or C)*0.98)):
        print(f"SIZE {size:g} {by or 'none'}: passing at {name} ({off:.0f} m)"); scene(size,by,off)
