"""Package 138's tip 017aca30, the journals' side: who wrote what in whose book, after a load that has to
put the player somewhere. usage: s31.py <scene> ...   (h41 on the path)"""
from s28 import *
from freesail.agents.agent import captain, officer, SamplingPolicy
from freesail.agents.seat import seat_player
from tests.test_between_hulls import _brig_alongside
from freesail.core.world import World
O="officer of the watch"
def books(w):
    """(ship, whose book) -> [(tick, by, words)], every book of the stations and of the persons"""
    out={}
    for hid,hu in w.hulls.items():
        for k,j in (getattr(hu,"agent_journals",None) or {}).items():
            if j.entries: out[(hu.ship.name,k)]=[(e.tick,e.by,e.text[:90]) for e in j.entries]
    for k,j in (getattr(w,"person_journals",None) or {}).items():
        if j.entries: out[("PERSON",k)]=[(e.tick,e.by,e.text[:90]) for e in j.entries]
    return out
def cmpb(a,b,tag,skip=()):
    ks=sorted(set(a)|set(b)); bad=0
    for k in ks:
        x,y=a.get(k,[]),b.get(k,[])
        if x==y: continue
        bad+=1; print(f"   [{tag}] BOOK {k}: play {len(x)} load {len(y)}; only in play",[t for t in x if t not in y][:5],"; only in the load",[t for t in y if t not in x][:5])
    if not bad: print(f"   [{tag}] every book the same ({len(ks)})")
def logsame(a,b): return {h:(a.hulls[h].log.digest()==b.hulls[h].log.digest() if h in b.hulls else "not there") for h in a.hulls}
def place(w):
    p=players_person(w); s=[(hu.ship.name,hu.player_seat.station.name) for hu in w.hulls.values() if getattr(hu,"player_seat",None) is not None]
    return dict(followed=w.followed,body=getattr(p,"hull",None),seat=s,moves=[(m["tick"],m["ship"],*(["put"] if m.get("put") else []),*([m["view"]] if m.get("view") else [])) for m in w.his_moves or []])
def game(seated=False,home=True,after=("tell the officer: keep a good lookout","say all is well")):
    """the player goes to the X, leaves words there, comes home, leaves words; models at both"""
    w,_v,x=_brig_alongside(); hx=seat(x,"mX"); 
    if seated: s=seat_player(w,O); him=w.stations.holder(O)
    else: hA=seat(w.first_hull,"mA",officer); him=w.people.captain
    w.run(31)
    e=w.submit(f"send the boat to the X with {him.name}"); print("  sent:",e.kind,e.text[:90])
    t=[]
    for there in ((x.id,w.first_hull.id) if home else (x.id,)):
        while (w.followed!=there and not seated) or str(him.hull)!=str(there):
            w.run(1); assert w.clock.tick<6000
        t.append(w.clock.tick); w.run(65)
        if there==x.id:
            for o in ("tell the captain: she is a fine brig","say I am aboard"): 
                e=(getattr(x,"player_seat",None) or w).submit(o); print("  aboard X:",o,"->",e.kind,e.text[:110])
            w.run(65)
            if home: 
                if seated: e=x.player_seat.submit("go home") if False else w.submit(f"send the boat to the X for {him.name}")
                else: e=w.submit("come aboard")
                print("  home:",e.kind,e.text[:110])
    for o in after:
        e=(getattr(w.own,"player_seat",None) or w).submit(o); print("  after:",o,"->",e.kind,e.text[:110]); w.run(20)
    w.run(65); return w,t
def roads(w,s=(),until=None,quiet=True,tag=""):
    d=saved(w); a=books(w); print("  PLAY",place(w),{k:len(v) for k,v in a.items()})
    p=pathlib.Path(tempfile.mkdtemp())/"g.json"; replay.save_to_file(w,p)
    g,r=replay.load_report(p,ship_factory); print(" checkpoint",r.how,place(g)); cmpb(a,books(g),"cp"); outs=[g]
    for road in ROADS:
        with sinks(*s): g,r=load(d,road,to=until,quiet=quiet)
        if g is None: continue
        outs.append(g); print(" ",road,place(g),"logs",logsame(w,g)); print("     says",[x[:330] for x in r.words if "another build" not in x and "no checkpoint" not in x]); cmpb(a,books(g),road)
        g.submit("tell the officer: after the load") ; g.submit("say after the load"); g.run(95)
        d2=saved(g); b=books(g)
        for by in ROADS:
            with sinks(*s): g2,r2=load(d2,by,quiet=True)
            if g2 is not None: print("     again by",by,place(g2)==place(g) or (place(g2),place(g)),logsame(g,g2),[x[:200] for x in r2.words if "parted" in x or "You were" in x]); cmpb(b,books(g2),"again "+by)
    return outs
@scene
def plain(): w,t=game(); roads(w)
@scene
def plainaway(): w,t=game(home=False); roads(w)
@scene
def plainseat(): w,t=game(True); roads(w)
@scene
def seataway(): w,t=game(True,home=False); roads(w)
@scene
def lost(): w,t=game(); roads(w,[("X",t[0]+30)])
@scene
def lostseat(): w,t=game(True,home=False); roads(w,[("X",t[0]+30)])
def swapped(w,words,to):
    """the save, one order of it another: the replay does not go where play went"""
    d=saved(w); e=next(e for e in d["inputs"] if str(e.get("order") or "").startswith(words)); e["order"]=to; return d
def parted(w,d,tag,until=None):
    a=books(w); print("  PLAY",place(w),{k:len(v) for k,v in a.items()})
    for road in ROADS:
        g,r=load(d,road,to=until,quiet=True)
        if g is None: continue
        print(" ",tag,road,place(g)); print("     says",[x[:420] for x in r.words if "another build" not in x and "no checkpoint" not in x]); cmpb(a,books(g),road)
        for o in ("tell the officer: after the load","tell the captain: after the load","say after the load"): e=g.submit(o); print("     ",o,"->",e.kind,e.text[:120])
        g.run(95); d2=saved(g); b=books(g)
        for by in ROADS:
            g2,r2=load(d2,by,quiet=True)
            if g2 is not None: print("     again by",by,place(g2)==place(g) or (place(g2),place(g)),logsame(g,g2),[x[:200] for x in r2.words if "parted" in x or "You were" in x or "you were" in x]); cmpb(b,books(g2),"again "+by)
@scene
def stays():
    """in the replay he does not call his boat"""
    w,t=game(); parted(w,swapped(w,"come aboard","say I stay"),"stays")
@scene
def nevergoes():
    """in the replay he never went; loaded while he is aboard her in play"""
    w,t=game(home=False); parted(w,swapped(w,"send the boat","say I stay at home"),"nevergoes")
@scene
def nevergoesseat():
    w,t=game(True,home=False); parted(w,swapped(w,"send the boat","say I stay at home"),"nevergoes")
@scene
def bychoice():
    """he follows the X by a driver's word, his body at home; words there"""
    w,_v,x=_brig_alongside(); seat(x,"mX"); seat(w.first_hull,"mA",officer); w.run(31); w.follow(x.id); w.run(31)
    for o in ("tell the captain: from the view of her","say from the view of her"): e=w.submit(o); print("  ",o,"->",e.kind,e.text[:120]); w.run(31)
    w.run(200); roads(w); print("  ---- she is lost in the replay at 150"); roads(w,[("X",150)])
@scene
def gap():
    """why the Amazon's officer writes nothing while the player is in no ship"""
    w,t=game(); d=saved(w); at=t[0]+30
    with sinks(("X",at)): g,r=load(d,replay.BY_TRANSCRIPT,quiet=True)
    for tag,u in (("play",w),("load",g)):
        h=u.first_hull.agents[O]; print("==",tag,"state",h.agent.state,"samples",len(h.transcript),"deck",h.agent.deck)
        print("   log",[(e.tick,e.kind,e.text[:80]) for e in u.first_hull.log.all() if at-40<=e.tick<=at+320 and not e.kind.startswith(("standing","sail","trim"))][:26])
        print("   transcript",[(x.get("tick"),x.get("kind") or x.get("role") or list(x)[:4]) for x in h.transcript if at-100<=int(x.get("tick") or 0)<=at+300][:16])
        print("   books",[(e.tick,e.text[:26]) for e in h.journal.entries if at-130<=e.tick<=t[1]+200])
def asis(d,quiet=True):
    p=pathlib.Path(tempfile.mkdtemp())/"g.json"; p.write_text(json.dumps(d)); return replay.load_report(p,ship_factory)
@scene
def gap2():
    """is she worked at all while he is in no ship; and the same loss with him at home"""
    w,t=game(); d=saved(w)
    for tag,at in (("he is aboard her",t[0]+30),("he is home again",t[1]+20)):
        seen=[]; whole=World._second
        for road in ROADS:
            looks=[]
            def f(self):
                whole2(self)
                if self.is_followed or True:
                    fh=self.first_hull
                    if self.clock.tick%120==0: looks.append((self.clock.tick,self.followed,fh.awake,round(fh.position.lat_deg,4),round(fh.position.lon_deg,4),len(fh.agents[O].transcript),fh.agents[O].agent.state))
            with sinks(("X",at)):
                whole2=World._second; World._second=f
                g,r=load(d,road,quiet=True)
            n=[e for e in g.first_hull.agents[O].journal.entries]; print("==",tag,road,"her officer's notes",len(n),"of",len(w.first_hull.agents[O].journal.entries),"| last three",[(e.tick,e.text[:20]) for e in n][-3:]); print("    ",[x for x in looks if at-130<=x[0]<=at+500])
@scene
def stays2():
    """the next save as it is, and by a later build"""
    w,t=game(); d=swapped(w,"come aboard","say I stay")
    for road in ROADS:
        g,r=load(d,road,quiet=True); g.run(60); d2=saved(g); h,r2=asis(d2); print("==",road,"next save as it is:",r2.road,logsame(g,h),[x[:200] for x in r2.words]); cmpb(books(g),books(h),"as it is")
        h,r3=load(d2,replay.BY_ACTS,quiet=True); print("   by a later build:",logsame(g,h),[x[:200] for x in r3.words if "parted" in x])
        A=[(e.tick,e.kind,e.text) for e in g.first_hull.log.all()]; B=[(e.tick,e.kind,e.text) for e in h.first_hull.log.all()]
        i=next((i for i,(x,y) in enumerate(zip(A,B)) if x!=y),None)
        if i is not None: print("    the game",A[i-1:i+4],"\n    replay  ",B[i-1:i+4])
@scene
def away2():
    w,t=game(home=False); d=saved(w); g,r=load(d,replay.BY_ACTS,quiet=True); g.run(60); d2=saved(g); h,r2=asis(d2); print("next save as it is:",r2.road,logsame(g,h),[x[:200] for x in r2.words]); cmpb(books(g),books(h),"as it is")
@scene
def silent():
    """two orders aboard the lost ship, and none after he is home: what becomes of the Amazon's officer, and in the next save"""
    w,t=game(after=()); w.run(900); d=saved(w); at=t[0]+30; n=lambda u:len(u.first_hull.agents[O].journal.entries)
    print("play: her officer's notes",n(w),"to tick",w.clock.tick)
    for road in ROADS:
        with sinks(("X",at)): g,r=load(d,road,quiet=True)
        j=g.first_hull.agents[O].journal.entries; print("==",road,"notes",n(g),"last",(j[-1].tick,j[-1].text[:40]),"| says",[x for x in r.words if "another build" not in x and "no checkpoint" not in x])
        g.run(120); print("    two minutes on:",n(g))
    # one order aboard her that counts, he away at the end
@scene
def lostaway():
    """he is aboard her to the save's end; she is lost in the replay: refused, and with the owner's word"""
    w,t=game(home=False); d=saved(w); a=books(w)
    for road in ROADS:
        for any_ in (False,True):
            with sinks(("X",t[0]+30)): g,r=load(d,road,anyway=any_,quiet=True)
            if g: print("==",road,any_,place(g),[x[:500] for x in r.words if "another build" not in x]); cmpb(a,books(g),road)
if __name__=="__main__" and sys.argv[0].endswith("s31.py"):
    for n in sys.argv[1:]: print("#######",n); S[n]()
