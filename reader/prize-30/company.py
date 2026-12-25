# ruff: noqa
"""Prize scenes on whichever build is on the path: python company.py <out.json> <scene> ... ; then
compare <trunk.json> <stage.json>. The scenario is `prize-home`, begun elsewhere."""
import sys, json, time
if sys.argv[1]=="compare":
    a,b=(json.load(open(x)) for x in sys.argv[2:4])
    for n in a:
        if n not in b: continue
        for who in ("player","prize","places"):
            x,y=a[n][who],b[n][who]; i=next((i for i,(p,q) in enumerate(zip(x,y)) if p!=q),None if len(x)==len(y) else min(len(x),len(y)))
            print(f"{n:14}{who:8}{len(x)}/{len(y)}","SAME" if i is None else f"differs at {i}\n      trunk {x[i:i+2]}\n      stage {y[i:i+2]}")
    raise SystemExit
from freesail import units
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
HOME="data/scenarios/prize-home.yaml"
def start(lat=None,lon=None,when=None,seed=7,intent=None,wind=None,dlat=-0.004,dlon=0.004,world_orders=(),run=121):
    sf=load_scenario(HOME); sc=sf.scenario; sf.seed=seed; sc.business="off"
    if lat is not None:
        sc.position={"lat_deg":lat,"lon_deg":lon}; sc.ships[0]["position"]={"lat_deg":lat+dlat,"lon_deg":lon+dlon}
    if when: 
        from datetime import datetime
        sc.start_time=datetime.fromisoformat(when)
        for o in sc.world_orders: o["at"]=when[:11]+"%02d:%02d"%(sc.start_time.hour,sc.start_time.minute+2)
    if intent is not None: sf.intent=intent; 
    if intent is not None and hasattr(sc,"intent"): sc.intent=intent
    if wind: sc.wind_from_deg,sc.wind_speed_kn=wind
    w=make_scenario_world(sf); begin(w,sf); w.run(run); return w
def prize(w): return next(h for h in w.hulls.values() if h.ship.name=="Deux Frères")
SEA=(48.9,-8.2)
def night(): w=start(*SEA,when="1805-06-12T22:00"); w.run(5400); return w
def works():
    w=start(*SEA)
    for o,n in (("heave to",900),("fill away",900),("tack ship",1200),("bear away four points",900),("give chase",600),("wear ship",900)): w.submit(o); w.run(n)
    return w
def gale(): w=start(*SEA,wind=(225.0,38.0)); w.run(4500); return w
SC=dict(night=night,works=works,gale=gale)
if __name__=="__main__":
    out={}
    for n in sys.argv[2:]:
        t=time.time(); w=SC[n](); h=prize(w)
        out[n]=dict(player=[f"{e.tick} {e.kind} {e.text}" for e in w.log],prize=[f"{e.tick} {e.kind} {e.text}" for e in h.log],places=[repr((x.position.lat_deg,x.position.lon_deg)) for x in (w.first_hull,h)])
        print(n,h.captain.state,w.clock.tick,"%.0f s"%(time.time()-t),[e.text for e in w.log if e.kind.startswith(("squadron","order.rej"))][-4:],flush=True)
    json.dump(out,open(sys.argv[1],"w"))
