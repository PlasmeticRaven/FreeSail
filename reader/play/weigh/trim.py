"""`trim sails` given before, with, and during a wear and a tack: are her yards braced for the tack she ends on, and is she laid aback. trim.py [SHIP]"""
import sys,math; sys.path.insert(0,'.'); from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
SHIP=sys.argv[1] if len(sys.argv)>1 else 'frigate-36'; KN=1852/3600
def world(rel=70,side=1,wind=270,knots=14):
    w=make_world(7,f'data/ships/{SHIP}.yaml',Scenario(start_time=datetime(1805,6,12,9,0),wind_from_deg=float(wind),wind_speed_kn=knots,gustiness=0.0,variability=0.0,ship_heading_deg=(wind-side*rel)%360,ship_speed_kn=5)); w.submit('set plain sail'); w.run(900); w.submit('trim sails'); w.run(240); return w
def state(w):
    d=w.ship.dyn; ys=[y for y in w.ship.spars.values() if y.is_yard and not y.sent_down]; s=1 if d.tack=='starboard' else -1
    wrong=sum(1 for y in ys if y.brace_angle*s<-0.02); back=sum(1 for q in w.ship.sails.values() if getattr(q,'backed',False)); return f'heading {math.degrees(d.heading)%360:.0f} tack {d.tack} {d.u/KN:.1f} kn; yards {min(round(math.degrees(y.brace_angle)) for y in ys)}..{max(round(math.degrees(y.brace_angle)) for y in ys)}, braced for the other tack {wrong} of {len(ys)}, backed {back}'
CASES={'the wear by course, then trim at once':[('steer {wear}',0),('trim sails',0)],'trim first, the wear at once':[('trim sails',0),('steer {wear}',0)],'trim in the middle of a wear':[('wear ship',90),('trim sails',0)],'late in a wear':[('wear ship',200),('trim sails',0)],'tack, then trim at once':[('tack ship',0),('trim sails',0)],'trim in the middle of a tack':[('tack ship',75),('trim sails',0)],'trim the yards, then tack at once':[('trim the yards',0),('tack ship',0)],'tack, trim twice':[('tack ship',0),('trim sails',0),('trim sails',0)],'wear, trim for close hauled':[('wear ship',0),('trim for close hauled',0)],'wear, brace sharp up':[('wear ship',0),('brace sharp up',0)],'wear, trim the sheets':[('wear ship',0),('trim the sheets',0)],'two wears and a trim':[('wear ship',0),('wear ship',0),('trim sails',0)]}
for side in (1,-1):
    for n,os_ in CASES.items():
        w=world(side=side); t=w.clock.tick; wear=f'{(270+side*70)%360:.0f}'; said=[]
        for o,k in os_: e=w.submit(o.format(wear=wear)); said.append(e.kind if e.kind=='order.rejected' else ''); w.run(k) if k else None
        ab=0
        for k in range(20): w.run(60); 
        L=[e for e in w.log if e.tick>=t]; print(f"{'stbd' if side>0 else 'larb'} {n}: {state(w)} | aback lines {sum(e.kind=='ship.aback' for e in L)} boxed {sum('box' in e.text.lower() for e in L)} missed stays {sum('stays' in e.text and 'miss' in e.text for e in L)} {[x for x in said if x]}",flush=True)
