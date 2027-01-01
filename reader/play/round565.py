import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import fight as F; from g565 import say; from freesail.combat.guns import battery_of
for sc in ("fa","fd","fe"):
    for first in (F.line,None):
        w=F.begin(sc); w.run(180 if sc!="fd" else 200)
        while F.w_dist(w,next(v for v in F.sails(w) if v.name=="Gloire"))>12*185 and w.clock.tick<2400: w.run(60)
        if first: print("==",sc,w.clock.tick,F.truth(w))
        ws=("the frigate",F.line(w,"Gloire"),"the nearer frigate","the farther frigate","the British frigate","the nearer British frigate","the farther British frigate") if first else ("the French frigate","the enemy","her")
        for x in ws:
            if not battery_of(w.ship).target: say(w,"engage "+x+" to starboard")
