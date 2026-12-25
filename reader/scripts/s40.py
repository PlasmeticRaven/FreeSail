"""The prize's delta (590287e1): the reader's scenes. usage: s40.py <scene> [args]"""
import sys, json, math, tempfile
sys.path.insert(0,"/tmp/claude-0/s/061868099727/scratchpad/prize28")
from company import start, prize
from freesail import units
from freesail.world.geo import Position, bearing_and_distance as bd, destination
from freesail.world.crews import demote
from freesail.world import captains as C
N=units.NAUTICAL_MILE; S={}
def scene(f): S[f.__name__]=f; return f
def ll(p): return "%.2f %.2f"%(p.lat_deg,p.lon_deg)
def plan(v): return [(k[0],str(k[2])[:40] if k[0]=="to" else str(k[1])[:12]) if len(k)>1 else k for k in v.plan]
def merchant(words="trade 60 tons of wine from Plymouth to Falmouth",at=(50.02,-4.95),run=1500,seed=7):
    w=start(*at,when="1805-06-12T04:00",seed=seed)
    a=w.players.vessel.position; p=destination(a,120.0,900.0); d=lambda x:"%d %.2f"%(int(abs(x)),(abs(x)%1)*60)
    for o in (f'ship: a merchant brig "Nancy" of britain at {d(p.lat_deg)} N {d(p.lon_deg)} W, bound for Falmouth',f'ship "Nancy": intent {words}'):
        e=w.world_order(o,"the reader"); print("  ",o[:90],"->",e.data.get("result"),e.text[:110])
    sq=next(s for s in w.squadrons.sets); v=w.vessels.find("Nancy")
    e=w.world_order(f'squadron "{sq.name}": join Nancy',"the reader"); print("   join",e.data.get("result"),e.text[:110]); w.run(180)
    h=v.crew; print("   awake",h is not None and h.awake,"state",h and h.captain.state,"role",h and h.captain.role)
    e=w.world_order(f'squadron "{sq.name}": detach Nancy',"the reader"); print("   detach",e.data.get("result"),e.text[:110]); w.run(run)
    print("   let go",h.captain._business.get("from_company"),"| awake",h.awake,"state",h.captain.state,"plan",[l.words for l in h.captain.legs],"leg",h.captain.leg_i); return w,v,h
def sleep(w,v,far=True): 
    w.scenario.crewed={"range_nm":-2.0 if far else 50.0}; w.run(130)
@scene
def trader():
    """a merchant let go of a set by order, bound for Falmouth; asleep she sells there, trades out and home, and is bound for Falmouth again"""
    w,v,h=merchant(); ports=w.dealings.ports; b=v.brain; sleep(w,v); print("asleep:",not h.awake,b.state,b.intent.words,plan(v))
    def at(port,words):
        v.position=port.anchorage.position; b.set_intent(words); b._departing=port.id; b.planned=False; b._plan(); print("from",port.id,":",words,"->",plan(v))
        a=v.position; m=next((k[1] for k in v.plan if k[0]=="to"),None)
        if m is not None: print("     the first mark: %.0f miles off; the straight line to it clear of the land:"%(bd(a,m)[1]/N),C.Planner(w).clear(a,m,0.0,0.0,2*N))
    at(ports["falmouth"],"trade 60 tons of tin from Falmouth to Plymouth"); at(ports["plymouth"],"trade 60 tons of wine from Plymouth to Falmouth"); at(ports["brest"],"trade 60 tons of wine from Brest to Falmouth")
@scene
def trades(hours="40"):
    """the same merchant left to herself: asleep she goes in, sells, buys, sails, and comes back; is she over the land?"""
    w,v,h=merchant(run=300); w.submit("heave to"); b=v.brain; w.scenario.crewed={"range_nm":-2.0}; demote(w,v); print("asleep:",not h.awake,plan(v)); last=None; over=[]
    ch=w.chart
    while w.clock.tick<float(hours)*3600 and not v.done:
        w.run(600)
        if h.awake: print("   woke",w.clock.tick)
        k=(b.state,b.intent.words,len(v.plan))
        d=ch.depth_at(v.position)
        if d is None or d<=0: over.append((w.clock.tick,ll(v.position)))
        if k[:2]!=(last or k)[:2] or last is None: print("  %5.1f h"%(w.clock.tick/3600),k[0],"|",k[1],"| at",ll(v.position),"|",plan(v)[:9],flush=True)
        last=k
    print("END %.1f h"%(w.clock.tick/3600),"done",v.done,b.state,b.intent.words,ll(v.position),"| ten-minute looks on dry land:",len(over),over[:3],over[-2:])
@scene
def captive(hours="0"):
    """the shipped captive, begun four miles off Brest's road: the player's own Amazon a prize, brought in; the court's day brought on"""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    from datetime import datetime
    sf=load_scenario("data/scenarios/captive.yaml"); sc=sf.scenario; sc.business="off"
    w0=make_scenario_world(load_scenario("data/scenarios/captive.yaml")); road=w0.dealings.ports["brest"].outer_road.position; tr=[k for k in C.Planner(w0)._port_track(w0.dealings.ports["brest"],"from_sea")]
    print("road",ll(road),"track",[(l.words,l.kind) for l in tr]); at=tr[-2].position if len(tr)>1 else destination(road,250.0,4*N)
    sc.position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg}; sc.ships[0]["position"]={"lat_deg":at.lat_deg+0.004,"lon_deg":at.lon_deg-0.002}
    w=make_scenario_world(sf); begin(w,sf); w.run(600); own=w.first_hull; v=own.vessel; k=0
    print("prize record",{a:(v.prize or {}).get(a) for a in ("captor","captor_nation","goal","role_was")},"followed",getattr(w.own,"id",None),"the player",w.followed.ship.name if hasattr(w,"followed") else "")
    def look(t): print("  ",t,"tick",w.clock.tick,"Amazon awake",own.awake,own.captain.state,"at anchor",own.at_anchor,"done",v.done,"in the sea",v in w.vessels.vessels,"%.1f nm of the road"%(bd(v.position,road)[1]/N),"| player hull",w.own.ship.name,"| court",{a:(v.prize or {}).get(a) for a in ("court_due","court_port")},bool((v.prize or {}).get("court")),flush=True)
    n=len(w.log)
    while w.clock.tick<8*3600 and not (v.prize or {}).get("court_due"):
        w.run(900)
        if w.clock.tick%3600<900: look("..")
        if v.done: break
    look("brought in?")
    j=[j for j in own.dealings.jobs if j.kind=="prize_court"]; print("  jobs",len(j))
    if j:
        j[0].due_tick=w.clock.tick+60; w.run(120); look("the day come"); w.run(900); look("a quarter after"); w.run(7200); look("two hours after")
        import tempfile; from pathlib import Path; from freesail.core import replay; from freesail.api.session import ship_factory
        p=Path(tempfile.mkdtemp())/"c.json"; replay.save_to_file(w,p); g,r=replay.load_report(p,ship_factory); print("  saved and opened:",r.how,g.log.digest()==w.log.digest(),[x[:150] for x in r.words])
    for hh in w.hulls.values():
        print("  LOG",hh.ship.name,[(e.tick,e.kind,e.text[:260]) for e in hh.log.all() if e.kind.startswith(("prize.","squadron")) or "court" in e.text][-9:])
if __name__=="__main__": S[sys.argv[1]](*sys.argv[2:])
