# shift51.py TREE MODE SHIP KNOTS: a player's ship, a trim waiting behind other work, the wind shifted across her bow or the stays missed
import sys,os,math; S='SCRATCH'; t,mode,ship,kn=sys.argv[1:5]; kn=float(kn); os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.physics.wind import WindParams
import freesail.orders.verbs as V
from collections import Counter
calls=[]; o=V.to_the_wind_now
def f(sh,p,y):
    r=p if mode=="off" else o(sh,p,y)
    if p.get("mode")=="to the wind": calls.append((p.get("tack"),sh.dyn.tack,"turned" if r is not p else "as ordered","marked" if p.get("gone_about") else "-"))
    return r
V.to_the_wind_now=f
def mk():
    w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=0.0,wind_speed_kn=kn,gustiness=0.0,variability=0.0))
    w.submit("set plain sail"); w.submit("steer W by N"); w.run(1500); w.submit("trim sails"); w.run(300); return w
def setw(w,frm):
    from freesail import units; w.wind.follow(math.radians(frm),units.knots_to_ms(kn))
def rep(w,at,name):
    ast=0
    for _ in range(2400): w.run(1); ast+=w.ship.dyn.u<-0.05
    d=w.ship.dyn; sg=1 if d.tack=="starboard" else -1; ys=[y for y in w.ship.spars.values() if y.is_yard and not y.sent_down]
    K=("ship.tacked","ship.wore","ship.missed_stays","ship.fell_off","evolution.failed","ship.aback","order.rejected","yard.braced","ship.boxed_off")
    print(t,mode,ship,kn,name,f"{d.tack} u {d.u/.5144:.1f} awa {abs(math.degrees(d.apparent_wind_angle)):.0f} wrong {sum(sg*y.brace_angle<-0.05 for y in ys)}/{len(ys)} astern {ast}s",dict(Counter(calls)),"|"," / ".join(f"{e.tick-at}:{e.text[:80]}" for e in w.log if e.tick>=at and e.kind in K)[:600],flush=True)
# 1: thrown aback by a shift as a trim waits behind a reef
for back in (0,120):
    for sh in (245.0,):
        w=mk(); at=w.clock.tick; calls.clear(); w.submit("reef topsails"); w.submit("trim sails"); w.run(20); setw(w,sh)
        if back: w.run(back); setw(w,0.0)
        rep(w,at,f"aback by a shift{' of two minutes' if back else ''}, trim behind a reef")
# 2: shifted in the middle of a tack and of a wear with a trim waiting
for v in ("tack ship","wear ship"):
    w=mk(); at=w.clock.tick; calls.clear(); w.submit(v); w.submit("trim sails"); w.run(40); setw(w,40.0 if v[0]=="t" else 300.0); rep(w,at,v+", the wind shifted in it")
# 3: aback after she has gone about, the marked trim not yet begun
w=mk(); at=w.clock.tick; calls.clear(); w.submit("tack ship"); w.submit("reef topsails"); w.submit("trim sails")
for _ in range(1500):
    w.run(1)
    if any(e.kind=="ship.tacked" and e.tick>=at for e in list(w.log)[-8:]): break
setw(w,115.0); w.run(120); setw(w,0.0); rep(w,at,"tacked, a trim behind a reef, then aback two minutes")
# 4: stays missed: the jib and way taken off her
for v in (["take in the mainsail","take in the spanker"],["take in the courses","take in the topgallants","take in the spanker"]):
    w=mk()
    for x in v: w.submit(x)
    w.run(500); at=w.clock.tick; calls.clear(); w.submit("tack ship"); w.submit("trim sails"); rep(w,at,"tack without "+", ".join(x[12:] for x in v))
