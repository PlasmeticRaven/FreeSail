"""Package 151 (6), fault 561: a ship founders with her boat away, every way her boat can be away. Plays, reads and prints. six.py CASE"""
import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import tempfile
from hands import o, replay
from beside_of import beside
from freesail.world import crews as K
from freesail.api.session import ship_factory
COMPANY='ship "{}": in company with us'
import re; src=open("reader/play/beside_of.py").read(); m=re.search(r'^COMPANY = (.+)$',src,re.M); COMPANY=eval(m.group(1)) if m else COMPANY
def state(w,t):
    print("   --",t,"tick",w.clock.tick); home=w.players.id
    for p in w.registry.persons():
        odd=str(p.home)!=str(p.hull) or p.where in("boat","lost")
        if odd: print("       ",p.name,p.role,"| of",p.home,"| in",p.hull,"|",p.where,"| dead",bool(getattr(p,"dead",0)))
    l=w.submit("the people").text.split(". "); print("       our list, not ours or away:",[a[:110] for a in l if "visitor" in a or "aboard the" in a or "boat:" in a or "in the boat" in a or "lost" in a])
def sink(w,j):
    with w.as_hull(j): j.water._founder(j.water.state, w.clock.tick)
def told(w,t0):
    for h in w.hulls.values():
        for e in h.log:
            if e.tick>=t0 and ":" not in str(h.id) and (e.kind.startswith(("person","boat","ship.found")) or any(x in e.text for x in("founder","gone down","went down","lost with"))): print(f"      {e.tick} [{h.ship.name}] {e.kind}: {e.text[:230]}")
def ask(w,*names):
    for n in names: o(w,f"where is {n}"); o(w,f"send for {n}"); o(w,f"send the boat to the Juno for {n}"); o(w,f'person: "{n}" goes to the gunroom',True)
c=sys.argv[1]; kind="a merchant brig" if c=="sea" else "a frigate"; w,v,j=beside(kind,"Juno"); w.world_order(COMPANY.format("Juno")); t0=w.clock.tick
ours=[p.name for p in w.people.people][:9]; hers=[p for p in w.registry.persons() if p.home==str(j.id)]; print("==",c,"| ours",ours,"| hers",[(p.name,p.role) for p in hers][:9])
N=lambda role: next((p.name for p in hers if role in (p.role or "")),hers[1].name)
def her(t):
    with w.as_hull(j): o(w,t)
if c=="sea":
    j.water.state.pumps_lost_tick=w.clock.tick; mate=hers[1].name; her(f"send the boat to the Amazon with {mate}"); w.run(150); state(w,"pulling")
    while str(j.id) in w.hulls and w.clock.tick<t0+20000: w.run(10)
    state(w,"she is gone"); ask(w,mate); w.run(200); state(w,"after")
if c=="seaboat":
    pass
if c=="recalled":
    her("send the boat to the Amazon with the boatswain and the gunner"); w.run(300); her("recall the boat"); w.run(20); state(w,"pulling back to her"); sink(w,j); w.run(70); state(w,"gone"); ask(w,N("boatswain"))
if c=="ourman":
    her("send the boat to the Amazon for Mr Pascoe"); 
    for _ in range(300):
        w.run(10)
        p=w.people.find("Mr Pascoe") or next(q for q in w.registry.persons() if q.name=="Mr Pascoe")
        if p.where=="boat": break
    w.run(60); state(w,"ours in her boat, pulling for her"); sink(w,j); w.run(70); state(w,"gone"); w.run(1800); ask(w,"Mr Pascoe"); state(w,"half an hour on")
if c=="ourshome":
    o(w,"send the boat to the Juno with Mr Pascoe"); w.run(2400); state(w,"ours aboard her"); her("send the boat to the Amazon with Mr Pascoe and the gunner"); w.run(200); state(w,"ours coming home in her boat, with one of hers"); sink(w,j); w.run(70); state(w,"gone"); w.run(1800); ask(w,"Mr Pascoe",N("gunner")); state(w,"half an hour on")
if c=="fetched":
    o(w,f"send the boat to the Juno for {N('gunner')}")
    for _ in range(300):
        w.run(10)
        if next(p for p in hers if p.name==N("gunner")).where=="boat": break
    w.run(60); state(w,"hers in OUR boat"); sink(w,j); w.run(70); state(w,"gone"); w.run(1800); ask(w,N("gunner")); state(w,"half an hour on")
if c=="third":
    for t in ('ship: a merchant brig "Nancy" of Britain at %s, bound for Falmouth, intent: bound for Falmouth',): 
        h=j.position; dm=lambda x,a,b:f"{int(abs(x))} {(abs(x)-int(abs(x)))*60:.2f} {a if x>=0 else b}"
        o(w,t%(dm(h.lat_deg+0.002,"N","S")+" "+dm(h.lon_deg,"E","W")),True); o(w,'ship "Nancy": order come to an anchor',True)
    w.run(600); her("send the boat to the Nancy with the boatswain"); w.run(150); state(w,"pulling for the Nancy"); sink(w,j); w.run(70); state(w,"gone"); ask(w,N("boatswain")); o(w,f"send the boat to the Nancy for {N('boatswain')}"); w.run(3000); state(w,"fetched")
if c=="left":
    her("send the boat to the Amazon with the boatswain and the gunner"); w.run(200); v.done=True; K.release_done(w); w.run(70); state(w,"she left the sea"); ask(w,N("boatswain"))
if c=="us":
    o(w,"send the boat to the Juno with Mr Pascoe and the gunner"); w.run(200); state(w,"ours pulling for her"); w.water._founder(w.water.state,w.clock.tick); w.run(70); state(w,"we are gone"); o(w,"where am I")
if c=="saves":
    from pathlib import Path; T=Path(tempfile.mkdtemp())
    her("send the boat to the Amazon with the boatswain and the gunner"); w.run(200); sink(w,j); w.run(30); p=replay.save_to_file(w,T/"a.json")
    f=lambda x:(x.clock.tick,sorted((q.name,str(q.home),str(q.hull),q.where,bool(getattr(q,"dead",0))) for q in x.registry.persons()),[e.text for e in x.players.log][-25:])
    b=f(w); d,r=replay.load_report(p,ship_factory); print("  checkpoint",r.how,"same at the save",f(d)==b); w.run(900); d.run(900); print("  fifteen minutes on, same",f(d)==f(w)); print("  where",d.submit(f"where is {N('boatswain')}").text)
told(w,t0)
