# go50.py TREE MODE SHIP KNOTS: trim sails given after every way of bringing her round; what each waiting brace was turned to
import sys,os,math; S='SCRATCH'; t,mode,ship,kn=sys.argv[1:5]; kn=float(kn); os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
import freesail.orders.verbs as V
calls=[]; o=V.to_the_wind_now
def f(sh,p,y):
    r=p if mode=="off" else o(sh,p,y)
    if p.get("mode")=="to the wind" and p.get("tack")!=sh.dyn.tack: calls.append((y,p.get("tack"),sh.dyn.tack,"turned" if r is not p else "LEFT"))
    return r
V.to_the_wind_now=f
C={ "steer-wear":("W by N",["steer SE","trim sails"]),"steer-tack":("W by N",["steer NE by E","trim sails"]),
"tack":("W by N",["tack ship","trim sails"]),"wear":("W by N",["wear ship","trim sails"]),"wsr":("W by N",["wear short round","trim sails"]),"boxhaul":("W by N",["box haul her","trim sails"]),
"gybe":("SW",["steer SE","trim sails"]),"gybe-small":("S by W",["steer S by E","trim sails"]),
"heave":("W by N",["heave to on the larboard tack","trim sails"]),"heave-other":("W by N",["heave to on the starboard tack","trim sails"]),
"fill-other":("W by N",["heave to","@600","fill away on the larboard tack","trim sails"]),"fill-other2":("W by N",["heave to","@600","fill away on the starboard tack","trim sails"]),"fill-steer":("W by N",["heave to","@600","fill away and steer SE","trim sails"]),
"scud":("W by N",["scud","trim sails"]),
"wear-belay":("W by N",["wear ship","trim sails","!through","belay wearing","@1"]),"tack-belay":("W by N",["tack ship","trim sails","!through","belay tacking"]),
"twice":("W by N",["tack ship","trim sails","@30","wear ship"]),
"box":("W by N",["luff","@90","box her off","trim sails"]),
"weigh-star":(None,["get under way on the starboard tack","trim sails"]),"weigh-lar":(None,["get under way on the larboard tack","trim sails"]),"weigh":(None,["get under way","trim sails"]),
}
sel=sys.argv[5].split(',') if len(sys.argv)>5 else C
for name in sel:
  base,seq=C[name]
  for mirror in (0,1):
    if mirror and not base: 
        pass
    def M(s):
        if not mirror: return s
        x=s.replace("starboard","#").replace("larboard","starboard").replace("#","larboard")
        if x.startswith("steer ") or " steer " in x or base and s==base:
            a,b=(x.rsplit("steer ",1)[0]+"steer ",x.rsplit("steer ",1)[1]) if "steer " in x else ("",x); x=a+"".join({"E":"W","W":"E"}.get(c,c) for c in b)
        return x
    sc=dict(start_time=datetime(1805,6,12,10,0),wind_from_deg=0.0,wind_speed_kn=kn,gustiness=0.0,variability=0.0)
    if base is None:
        from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
        at=load_port(port_files()['falmouth'],load_chart('atlantic-east')).anchorage.position
        sc.update(wind_from_deg=0.0 if not mirror else 315.0,position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg},chart='atlantic-east',ports=['falmouth'])
    w=make_world(7,f'data/ships/{ship}.yaml',Scenario(**sc)); calls.clear()
    if base: w.submit("set plain sail"); w.submit("steer "+M(base)); w.run(1500); w.submit("trim sails"); w.run(300)
    else: w.run(60); w.submit("let go the best bower"); w.run(300)
    at=w.clock.tick; n=len(w.log); t0=w.ship.dyn.tack; calls.clear()
    for s in seq:
        if s[0]=="@": w.run(int(s[1:]))
        elif s=="!through":
            for _ in range(900):
                w.run(1)
                if w.ship.dyn.tack!=t0: break
            w.run(5)
        else: w.submit(M(s))
    ab=0; ast=0
    for _ in range(2400 if base else 3600):
        w.run(1); ast+=w.ship.dyn.u<-0.05
    d=w.ship.dyn; sg=1 if d.tack=="starboard" else -1
    ys=[y for y in w.ship.spars.values() if y.is_yard and not y.sent_down]; wrong=[y.id for y in ys if sg*y.brace_angle<-0.05]
    L=[e for e in list(w.log) if e.tick>=at]
    L2=[f"{e.tick-at}:{e.text[:95]}" for e in L if e.kind in("ship.tacked","ship.wore","ship.box_hauled","ship.boxed_off","ship.missed_stays","ship.fell_off","ship.hove_to","ship.filled_away","ship.under_way","evolution.failed","work.belayed","ship.aback","order.rejected","ship.scudding","yard.braced","order.refused")]
    aoff=abs(math.degrees(d.apparent_wind_angle))
    from collections import Counter
    print(t,mode,ship,kn,name+("/m" if mirror else ""),f"{t0}->{d.tack} u {d.u/.5144:.1f} awa {aoff:.0f} wrong {len(wrong)}/{len(ys)} astern {ast}s",dict(Counter((c[1],c[2],c[3]) for c in calls)),"|"," / ".join(L2[:7]),flush=True)
