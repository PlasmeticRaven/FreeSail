"""V52: (half) what is left of a wear let go, beside a ship told once; (irons) head to wind and going astern; (who) a standing order, the officer by leave, a captain in the far ship; (save) both wears waiting, opened. From a tree's root."""
import sys; sys.path[:0]=[__file__.rsplit("/",1)[0]]
from kin import *
import pickle
which=sys.argv[1]
def whole(s):
    out={}
    for n,y in s.yards.items() if isinstance(getattr(s,"yards",None),dict) else []: out["yard "+n]=round(float(getattr(y,"brace_angle",getattr(y,"angle",0)) or 0),2)
    for n,x in s.sails.items(): out["sail "+n]=(str(x.state),round(float(getattr(x,"trim",0) or getattr(x,"sheet",0) or 0),2))
    for n,p in getattr(s,"parts",{}).items() if isinstance(getattr(s,"parts",None),dict) else []:
        b={k:round(v,2) if isinstance(v,float) else str(v)[:30] for k,v in vars(p).items() if k in("angle","brace","braced","side","position","ease","eased")} if hasattr(p,"__dict__") else None
        if b: out["part "+n]=b
    return out
if which=="half":
    a,b=scene(),scene(); K["once"](a); a.run(60); K["twice"](b)
    for m in (9,15,25):
        a.run((m*60)-(a.clock.tick-b.clock.tick)*0 if m==9 else 600 if m==25 else 360); b.run((m*60) if m==9 else 600 if m==25 else 360)
        x,y=whole(a.ship),whole(b.ship); d={k:(x.get(k),y.get(k)) for k in {*x,*y} if x.get(k)!=y.get(k)}; print(m,"min | things read",len(x),"| differing:",dict(list(d.items())[:12]),"| once",state(a)["head"],state(a)["all_hands"],state(a)["queue"],"twice",state(b)["head"],state(b)["all_hands"],state(b)["queue"])
    print("crew keys differing:",[k for k in vars(a.ship.extra["crew"]) if str(vars(a.ship.extra["crew"])[k])[:400]!=str(vars(b.ship.extra["crew"])[k])[:400]][:12]); print("extra differing:",[k for k in {*a.ship.extra,*b.ship.extra} if k not in("crew","evolutions") and str(a.ship.extra.get(k))[:300]!=str(b.ship.extra.get(k))[:300]][:20])
if which=="irons":
    from tests.test_ports import world_at
    for head,u in ((3.,0.),(3.,-1.5),(27.,-1.5),(50.,-1.0),(333.,-1.5)):
        w=world_at({"lat_deg":49.6,"lon_deg":-5.4},heading=head,wind=0.0,speed=0.0); w.submit("set plain sail"); w.run(5); w.ship.dyn.heading=math.radians(head); w.ship.dyn.u=u
        for o in ("set the spanker","steer SE by S","steer SE by S"): w.submit(o); w.run(1)
        q=state(w)["queue"]; w.run(1200); print("head",head,"way",round(u/.5144,1),"queue",q,"| after 20 min",{k:state(w)[k] for k in("head","helm","target","tack","u","queue")},[(e.kind,e.text[:110]) for e in w.log if "not wanted" in e.text or e.kind in("ship.wore","ship.tacked")])
if which=="who":
    w=scene(); print(w.submit('standing order "the course": every 2 minutes then steer SE by S').text[:200]); w.run(900); report(w,"a standing order every two minutes",15)
    w=scene(); print(w.submit("shape a course for Falmouth outer road").text[:200]); w.run(60); print(w.submit("steer SE by S").text[:120]); w.run(900); report(w,"a course shaped, then steered",15)
if which=="save":
    import tempfile; from pathlib import Path; from freesail.core import replay; from freesail.api.session import ship_factory
    p=Path(sys.argv[2])
    if not p.exists(): w=scene(); K["twice"](w); replay.save_to_file(w,p); w.run(900); print("saved; played on here:",len(events(w,"ship.wore")),"wears, aground",len(events(w,"ship.aground")),w.log.digest()[:12])
    else:
        import shutil
        for tag in ("with its checkpoint","its journal alone"):
            q=p
            if tag!="with its checkpoint": q=Path(tempfile.mkdtemp())/"j.json"; shutil.copy(p,q)
            g,r=replay.load_report(q,ship_factory); g.run(900); print(tag,"| opened by",r.how,"| said",[x[:200] for x in r.words],"|",len(events(g,"ship.wore")),"wears, aground",len(events(g,"ship.aground")),g.log.digest()[:12])
if which=="after":
    from pathlib import Path; from freesail.core import replay; from freesail.api.session import ship_factory
    p=Path(sys.argv[2])
    if not p.exists(): w=scene(); K["twice"](w); w.run(900); replay.save_to_file(w,p); [q.unlink() for q in p.parent.glob(p.stem+"*") if q!=p]; print("saved",w.log.digest()[:12])
    g,r=replay.load_report(p,ship_factory); print("opened by",r.how,"| said",[x[:330] for x in r.words],"aground",len(events(g,"ship.aground")))
if which=="far":
    from tests.test_between_hulls import _brig_alongside
    w,b,h=_brig_alongside(); w.world_order('ship "X": under the orders of the ship'); cr=h
    def st(): d=h.ship.dyn; return round(math.degrees(d.heading)%360),d.helm_mode.name,round(math.degrees(d.target_heading or 0)%360),d.tack,[(i.evo.id,i.waiting) for i in h.ship.extra["evolutions"].instances]
    n=len(h.log)
    for o in ("make sail","wear ship","steer S","steer SSE"): print("captain's ship:",o,"|",h.submit(o).text[:140]); w.run(20)
    w.run(1500); print(st(),[(e.tick,e.kind,e.text[:130]) for e in list(h.log)[n:] if "not wanted" in e.text or e.kind in("ship.wore","ship.tacked","captain.state")][:10])
