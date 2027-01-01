"""Get under way with NO course given: no tack named, and each tack named; the tack she takes, what is said, the water on each tack by the chart (mine: to one and a half times her draught), and how she fares 25 minutes with nobody steering. bare.py SHIP HOUR KNOTS PORTS [WINDS]"""
import sys; A=sys.argv[:]; sys.argv=['x',A[1],A[2],A[3],A[4],'25']; exec(open(A[0].rsplit('/',1)[0]+'/sweep.py').read().split("pts='N")[0])
from freesail.evolutions.scripts import close_hauled_true_angle
def water(w,wind,s,wants):
    at=w.position; h=(wind-s*(math.degrees(close_hauled_true_angle(w.ship))+6))%360; m=0
    while m<3*1852:
        if (R[w_port][1].depth_at(destination(at,h,m+100.0)) or 0)<wants: break
        m+=100
    return round(m/1852,1)
for w_port in ports:
    for wind in (map(float,A[5].split(',')) if len(A)>5 else range(0,360,45)):
        for tack in ('none','starboard','larboard'):
            w=begin(w_port,float(wind)); lies=rel(w); wt={t:water(w,wind,s,1.5*w.ship.hull.spec.draught_m) for t,s in (('starboard',1),('larboard',-1))}
            n=len(list(w.log)); q=sail(w,'get under way' if tack=='none' else f'get under way on the {tack} tack',None,25); r=rel(w)
            said=[e.text[:210] for e in w.log if e.tick>=360 and ('has water for' in e.text or 'to be cast on' in e.text or 'is cast on that tack' in e.text or 'lies to the tide' in e.text)]
            print(f"{w_port} wind {wind:.0f} {tack} lies {lies:.0f} water {wt} | {'AGROUND' if q['aground'] else 'held' if q['held'] else 'out' if q['away'] else 'NOT AWAY'} on the {'starboard' if r>0 else 'larboard'} m {q['m']} astern {q['astern']} aback {q['aback']} | {said}",flush=True)
