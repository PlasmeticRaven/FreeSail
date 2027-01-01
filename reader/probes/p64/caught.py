"""V63: a boat caught out as a real sea gets up. ROUTE WIND GUST SHIP BOAT from a tree's root; prints only.
The sea is the wind's own (a scenario's), nobody sets it. rows: each word of the sea to the boat and to the ship, the ten minutes, the loss, and the log beside both replays."""
import sys,os,shutil,tempfile,resource
from datetime import datetime
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(6<<30,6<<30))
from freesail.api.session import make_world,ship_factory
from freesail.core import replay
from freesail.core.world import Scenario
def sea_of(w): return w.__dict__.get("_own",w).sea.reading()
def make(ship,wind,gust=0.0,**k):
    return make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=wind,gustiness=gust,variability=gust,
      position=k.pop("position",{"lat_deg":49.3,"lon_deg":-5.9}),region="channel-west",ports=["falmouth"],nation="britain",sea=True,**k))
def say(w,o,n=230):
    t=w.submit(o); print("  >",o,"|",t.kind,"|",t.text[:n],flush=True); return t
def sea(log,a=0): return [(e.tick,e.kind,e.text) for e in log if e.tick>=a and e.kind in("boat.sea","boat.lost")]
def whole(w): return [(e.tick,e.kind,e.text) for e in w.log.all()] if hasattr(w.log,"all") else [(e.tick,e.kind,e.text) for e in w.log]
def both(w,tag):
    d=Path(tempfile.mkdtemp()); replay.save_to_file(w,d/"s.json"); j=d/"j"; j.mkdir(); shutil.copy(d/"s.json",j); out=[]
    for p in (d/"s.json",j/"s.json"):
        g,r=replay.load_report(p,ship_factory); out.append((r.how,g)); print("  ",tag,r.how,"log as it was",whole(g)==whole(w),"own",g.own.ship.name,[x[:110] for x in r.words][:2],flush=True)
    import json
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try: g=replay.replay(json.load(open(d/"s.json")),ship_factory,road=road); print("  ",tag,road,whole(g)==whole(w),flush=True); out.append((road,g))
        except Exception as e: print("  ",tag,road,type(e).__name__,str(e)[:120])
    shutil.rmtree(d); return out
if __name__=="__main__":
    ship,wind,gust,boat=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; rate=int(sys.argv[5]) if len(sys.argv)>5 else 60
    w=make(ship,wind,gust); w.run(5); s=sea_of(w); print(ship,wind,"kn gust",gust,"| sea",s.state,round(s.height_m,2),s.words)
    say(w,"heave to"); w.run(900); own=w.own; t=say(w,f"go to {boat}")
    if w.own is own: sys.exit()
    b=w.own; print("  in",b.ship.name); t0=None
    for k in range(6*3600//rate):
        w.run(rate); got=sea(b.log)
        if got and t0 is None:
            t0=got[0][0]; s=sea_of(w); print("  told at",t0,"sea",round(s.height_m,3),"read at",w.clock.tick); say(w,"report"); mid=both(w,"caught out")
        if w.own is not b or getattr(w.own.people.captain if w.own.people else None,"dead",False): break
    print("  end tick",w.clock.tick,"own",w.own.ship.name,"followed",w.__dict__.get("followed"))
    print("  boat's log:",*sea(b.log),sep="\n     "); print("  ship's log:",*sea(own.log),sep="\n     ")
    print("  captain dead",own.people.captain.dead if own.people else None,"| said lines",len(sea(b.log)),"| lost",own.dealings.boat.lost,own.dealings.boat.lost_words)
    say(w,"go to the boat"); say(w,"report the boat"); say(w,"steer south")
    end=w.clock.tick
    if t0:
        for how,g in mid: g.run(end-g.clock.tick); print("   then run on from",how,"lost the same",[x for x in whole(g) if x[1]=="boat.lost"]==[x for x in whole(w) if x[1]=="boat.lost"], "log to the loss",len(whole(g)))
    both(w,"after")
