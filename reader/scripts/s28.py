import sys, json, copy, re, tempfile, pathlib, contextlib, traceback, io
from freesail.agents import Harness, Reply, SamplingPolicy
from freesail.agents.agent import captain, officer
from freesail.agents.fake import Fake, call
from freesail.agents.harness import harnesses_of, seating
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from freesail.world.knowledge import players_person
from freesail.world.water import WaterState
from tests.test_crews import hove_to_world
ROADS=(replay.BY_TRANSCRIPT, replay.BY_ACTS)
ANOTHER={"name":"another","rules":"0000aaaa1111bbbb"}
def brig(n,lat="49 30 N",lon="5 29 W",what="merchant brig"):
    return f'ship: a {what} "{n}" of Britain at {lat} {lon}, bound for Falmouth, intent: bound for Falmouth'
def seat(hull,name,make=captain,every=30,order="say all well"):
    n={"n":0}
    def act(last,turns):
        if "tool_results" in last: return Reply()
        n["n"]+=1
        if n["n"]%2: return Reply(calls=(call("journal",note=f"{name} note {n['n']}."),))
        return Reply(calls=(call("submit_order",text=order),))
    h=Harness(hull,make(SamplingPolicy.in_lockstep(every,"urgent"),world=hull),Fake([act],loop=True))
    h.model_name,h.door,h.save_fn=name,"runner",lambda *_:None
    h.start(); return h
@contextlib.contextmanager
def sinks(*what, founder=False):
    """each (name, tick)"""
    whole=World._second
    def f(self):
        whole(self)
        if self.is_followed:
            for name,at in what:
                if self.clock.tick==at:
                    if name=="FIRST":
                        with self.as_hull(self.first_hull): self.water._founder(WaterState(),at)
                        continue
                    v=self.vessels.find(name)
                    if not v: print("   (no",name,"to sink)"); continue
                    if founder and v.crew:
                        with self.as_hull(v.crew): v.crew.water._founder(WaterState(),at)
                    else: v.done=True
    World._second=f
    try: yield
    finally: World._second=whole
def saved(w): return json.loads(json.dumps(w.save()))
def load(d,road,to=None,anyway=False,quiet=False):
    b=dict(ANOTHER) if road==replay.BY_ACTS else d["build"]
    p=pathlib.Path(tempfile.mkdtemp())/"game.json"; p.write_text(json.dumps(d|{"build":b,"builds":[b]}))
    tag="ACTS" if road==replay.BY_ACTS else "TRAN"
    try: got,rep=replay.load_report(p,ship_factory,anyway,until_tick=to)
    except replay.ReplayRefused as e:
        print(f"[{tag} to={to}] REFUSED"); [print("    |",x) for x in e.report.words]; return None,e.report
    except BaseException as e:
        print(f"[{tag} to={to}] CRASH {type(e).__name__}: {e}"); traceback.print_exc(limit=-4,file=sys.stdout); return None,None
    if rep.road!=road: print("  !! road is",rep.road)
    if not quiet:
        print(f"[{tag} to={to}] loaded, tick {got.clock.tick}"); [print("    |",x) for x in rep.words]
    return got,rep
def who(w): return [(str(getattr(getattr(hu,'ship',None),'name','')),str(h.station.name),h.model_name,"released" if h.agent.released else "held") for hu,h in harnesses_of(w)]
def offered(rep):
    m=re.findall(r"oad it with --until (\d+)","\n".join(rep.words)) if rep else []
    return [int(x) for x in m]
def ships(w): return [(v.id,v.name,v.done) for v in w.vessels.vessels]
def full(d,s,names,anyway=False):
    """both roads; the moment offered; the next save, twice"""
    for road in ROADS:
        print("=====",road)
        with sinks(*s): got,rep=load(d,road,anyway=anyway)
        if got is None:
            for t in offered(rep):
                with sinks(*s): g,r=load(d,road,to=t)
                if g: print("   at offered",t,ships(g),who(g),"lost",g.ship_lost)
            continue
        print("   ",ships(got),who(got))
        for t in offered(rep):
            with sinks(*s): g,r=load(d,road,to=t,quiet=True)
            print("   at offered",t,ships(g),who(g),"| says:",[x for x in r.words if "gone in" in x or "parted" in x or "crewed" in x])
        got.run(30)
        d2=saved(got)
        print("   next save left_out:",[(b["id"],b.get("name"),b.get("since"),b["acts"],b["inputs"],[(r["station"]["name"],r["state"],len(r["transcript"])) for r in b["agents"]],{k:len(v) for k,v in b["agent_journals"].items()}) for b in d2["left_out"] or []])
        for by in ROADS:
            with sinks(*s): g2,r2=load(d2,by,quiet=True)
            if g2 is None: continue
            print("   second load",by[:20],"log same",g2.log.digest()==got.log.digest(),"seats same",who(g2)==who(got),"says",[x[:260] for x in r2.words if "transcripts" not in x])
            d3=saved(g2)
            a=[{**b,"acts":0} for b in d2["left_out"] or []]; b_=[{**b,"acts":0} for b in d3["left_out"] or []]
            print("     part same",a==b_,"acts recs",len(d2["station_acts"]),len(d3["station_acts"]))
            for by3 in ROADS:
                with sinks(*s): g3,r3=load(d3,by3,quiet=True)
                if g3: print("       third",by3[:20],"log",g3.log.digest()==got.log.digest(),"says",[x[:260] for x in r3.words if "transcripts" not in x])
S={}
def scene(f): S[f.__name__]=f; return f
def base(*names):
    w=hove_to_world(); [w.world_order(brig(n,lon=f"5 {29-i} W")) for i,n in enumerate(names)]; w.run(61)
    return w
@scene
def consort():
    w=base("X","Y"); seat(w.vessels.find("X").crew,"mX"); seat(w.vessels.find("Y").crew,"mY"); seat(w.first_hull,"mA",officer)
    w.run(420-w.clock.tick); full(saved(w),[("X",150)],["X"])
@scene
def two():
    w=base("X","Y"); seat(w.vessels.find("X").crew,"mX"); seat(w.vessels.find("Y").crew,"mY")
    w.run(420-w.clock.tick); full(saved(w),[("X",150),("Y",250)],["X"])
@scene
def founder():
    w=base("X"); seat(w.vessels.find("X").crew,"mX"); w.run(420-w.clock.tick); d=saved(w)
    for road in ROADS:
        with sinks(("X",150),founder=True): g,r=load(d,road)
        if g: print(ships(g),who(g))
@scene
def number():
    """in the replay the numbers are otherwise: ship of X's number is another, and she is lost"""
    w=base("X","Y"); seat(w.vessels.find("X").crew,"mX"); seat(w.vessels.find("Y").crew,"mY")
    w.run(420-w.clock.tick); d=saved(w)
    # the replay could not make X: her order refused, so Y has X's number
    for i,e in enumerate(d["inputs"]):
        if '"X"' in json.dumps(e.get("world_order") or e): k=i; break
    d2=copy.deepcopy(d); print("input",d2["inputs"][k])
    s=json.dumps(d2["inputs"][k]).replace("49 30 N","nowhere"); d2["inputs"][k]=json.loads(s)
    for road in ROADS:
        print("--- none lost"); g,r=load(d2,road); g and print(ships(g),who(g))
        print("--- Y (with X's number) lost at 150")
        with sinks(("Y",150)): g,r=load(d2,road)
        g and print(ships(g),who(g))
@scene
def early():
    """lost before the ships were ever looked over"""
    w=hove_to_world(); w.world_order(brig("X")); w.run(61); seat(w.vessels.find("X").crew,"mX")
    w.world_order(brig("Z",lon="5 28 W")); w.run(125-w.clock.tick); 
    w.run(420-w.clock.tick); d=saved(w)
    print([e["tick"] for e in d["inputs"]])
@scene
def both():
    w=base("X"); seat(w.vessels.find("X").crew,"mX")
    with sinks(("X",150)): w.run(420-w.clock.tick)
    d=saved(w)
    print("both at 150"); [ (lambda gr:0)(None) for _ in ()]
    for at in (150,130,110,170,200,300):
        for road in ROADS:
            print("--- play 150, replay",at)
            with sinks(("X",at)): g,r=load(d,road)
            if g: print("   ",ships(g),who(g))
@scene
def until():
    w=base("X"); seat(w.vessels.find("X").crew,"mX"); w.run(420-w.clock.tick); d=saved(w)
    for t in (119,149,150,151,170,179,180,181,200,300):
        for road in ROADS:
            with sinks(("X",150)): g,r=load(d,road,to=t)
            if g: print("   ",ships(g),who(g))
@scene
def second_until():
    """the second save loaded to moments before and after she was lost; and where she is not lost in this replay"""
    w=base("X","Y"); seat(w.vessels.find("X").crew,"mX"); seat(w.vessels.find("Y").crew,"mY"); w.run(420-w.clock.tick); d=saved(w)
    for r1 in ROADS:
        with sinks(("X",150)): g,r=load(d,r1,quiet=True)
        g.run(60); d2=saved(g); print("#### first load by",r1)
        for t in (119,149,175,200,400):
            for road in ROADS:
                with sinks(("X",150)): g2,r2=load(d2,road,to=t)
                if g2: print("   ",ships(g2),who(g2),"left_out",[(b["id"],b.get("since")) for b in saved(g2)["left_out"] or []])
        print("--- the second save where X is NOT lost now (another system again)")
        for road in ROADS:
            g2,r2=load(d2,road)
            if g2: print("   ",ships(g2),who(g2))
        print("--- lost earlier now (70), later now (300)")
        for at in (70,300):
            for road in ROADS:
                with sinks(("X",at)): g2,r2=load(d2,road)
                if g2: print("   ",ships(g2),who(g2))
@scene
def launched():
    """a ship that came on the sea after the last look, lost in the same minute"""
    w=base(); w.run(130-w.clock.tick); w.world_order(brig("X"));
    from freesail.world import crews
    w.run(1); v=w.vessels.find("X"); print("crew at once",bool(v.crew))
    hull=v.crew or w.station_world("X") if hasattr(w,"station_world") else v.crew
    print("hull",hull)
    if hull is None:
        w.run(181-w.clock.tick); hull=v.crew
    seat(hull,"mX"); w.run(420-w.clock.tick); d=saved(w)
    for at in (150,185,235):
        for road in ROADS:
            with sinks(("X",at)): g,r=load(d,road)
            for t in offered(r):
                with sinks(("X",at)): g,r=load(d,road,to=t,quiet=True)
                g and print("  offered",t,ships(g),who(g))
@scene
def own():
    from tests.test_ship_changed import fly_taken_up
    w,fly,me,e=fly_taken_up(); print("taken up",w.clock.tick,w.players.ship.name, me.hull)
    t0=w.clock.tick; seat(w.first_hull,"mA",officer); w.run(400); d=saved(w)
    for what in ("Fly","FIRST"):
        print("######## lost:",what)
        for any_ in (False,True):
            for road in ROADS:
                with sinks((what,t0+100)): g,r=load(d,road,anyway=any_)
                if g: print("   ",ships(g),who(g),"player's",g.players.ship.name,"first lost",g.first_hull.ship_lost)
                if not any_:
                    for t in offered(r):
                        with sinks((what,t0+100)): g,r=load(d,road,to=t,quiet=True)
                        g and print("  offered",t,ships(g),who(g),g.players.ship.name)
@scene
def firstship():
    w=base("X"); seat(w.vessels.find("X").crew,"mX"); seat(w.first_hull,"mA",officer)
    for at in (100,300): w.run(at-w.clock.tick); w.submit("say all is well")
    w.run(420-w.clock.tick); d=saved(w)
    print("## play lived, replay lost 150"); 
    for any_ in (False,True):
        for road in ROADS:
            with sinks(("FIRST",150)): g,r=load(d,road,anyway=any_)
            if g: print("   ",ships(g),who(g),g.ship_lost); 
            for t in offered(r):
                with sinks(("FIRST",150)): g,r=load(d,road,to=t); g and print("  offered",t,g.ship_lost,who(g))
    print("## play lost at 350, replay at 150; parted")
    w=base("X"); seat(w.vessels.find("X").crew,"mX"); seat(w.first_hull,"mA",officer)
    with sinks(("FIRST",350)): w.run(420-w.clock.tick)
    d=saved(w)
    for any_ in (False,True):
        for road in ROADS:
            with sinks(("FIRST",150)): g,r=load(d,road,anyway=any_)
            if g:
                print("   ",ships(g),who(g),g.ship_lost); g.run(30); d2=saved(g)
                with sinks(("FIRST",150)): g2,r2=load(d2,road)
                g2 and print("   its next save, loads:",g2.log.digest()==g.log.digest())
    print("## play lost at 150, replay at 350"); 
    w=base("X"); seat(w.vessels.find("X").crew,"mX"); seat(w.first_hull,"mA",officer)
    with sinks(("FIRST",150)): w.run(420-w.clock.tick)
    d=saved(w)
    for at in (350,151):
        for road in ROADS:
            with sinks(("FIRST",at)): g,r=load(d,road)
    print("## play lost at 150, replay not")
    for road in ROADS: g,r=load(d,road)
@scene
def firstship_until():
    """the first ship lost in the replay after a load to a tick; and saves whose log is only an end"""
    w=base("X"); seat(w.vessels.find("X").crew,"mX"); seat(w.first_hull,"mA",officer)
    w.run(420-w.clock.tick); d=saved(w)
    for t in (140,149,150,160,300):
        for road in ROADS:
            with sinks(("FIRST",150)): g,r=load(d,road,to=t)
            g and print("  lost",g.ship_lost)
@scene
def forgood():
    for mode in ("abroad_after","before"):
        w=base("X"); h=seat(w.vessels.find("X").crew,"mX"); w.run((300 if mode!="before" else 130)-w.clock.tick)
        h.door_act("leave","Enough.","the opt_out tool",final=True); w.run(420-w.clock.tick); d=saved(w)
        for t in (None,119,140,200,299,310):
            for road in ROADS:
                with sinks(("X",150)): g,r=load(d,road,to=t,quiet=True)
                if not g: continue
                s=seating(g,"captain","mX"); g.run(20); d2=saved(g)
                out=[]
                for r2 in ROADS:
                    with sinks(("X",150)): g2,rr=load(d2,r2,quiet=True)
                    if g2: out.append((seating(g2,"captain","mX").ok, [x[:200] for x in rr.words[1:]]))
                print(mode,"to",t,road[:12],"may be seated",s.ok,who(g),"| again:",out)
                print("      says",[x[:300] for x in r.words[1:]])
@scene
def forgood2():
    for mode in ("abroad_after","before"):
        w=base("X"); h=seat(w.vessels.find("X").crew,"mX"); seat(w.first_hull,"mA",officer); w.run((300 if mode!="before" else 130)-w.clock.tick)
        h.door_act("leave","Enough.","the opt_out tool",final=True); w.run(420-w.clock.tick); d=saved(w)
        for t in (None,119,140,200,299,310):
            for road in ROADS:
                with sinks(("X",150)): g,r=load(d,road,to=t,quiet=True)
                if not g: continue
                s=seating(g,"captain","mX"); g.run(20); d2=saved(g)
                out=[]
                for r2 in ROADS:
                    with sinks(("X",150)): g2,rr=load(d2,r2,quiet=True)
                    if g2: out.append((seating(g2,"captain","mX").ok, [x[:200] for x in rr.words[1:]]))
                print(mode,"to",t,road[:12],"may be seated",s.ok,who(g),"| again:",out)
                print("      says",[x[:300] for x in r.words[1:]])
@scene
def visitors():
    """an officer of ours visiting the X when she goes in the replay; and the X's captain visiting us"""
    from tests.test_between_hulls import _brig_alongside
    w,_v,hull=_brig_alongside(); 
    o=[p for p in w.people.persons.values()] if hasattr(w.people,"persons") else []
    h=seat(w.first_hull,"mA",officer); name=h.agent.person.name if hasattr(h.agent,"person") else str(h.station.person)
    print("person",name)
    e=w.submit(f"send the boat to the X with {name}"); print(e.kind,e.text[:150])
    for _ in range(3000):
        w.run(1)
        if h.visiting: break
    t0=w.clock.tick; print("visiting",h.visiting,t0,who(w)); w.run(400); 
    x=w.vessels.find("X").crew
    e=w.submit(f"send the boat to the X"); w.run(1200); print(who(w)); d=saved(w)
    for at in (t0+100,):
        for road in ROADS:
            with sinks(("X",at)): g,r=load(d,road)
            if g:
                print("   ",ships(g),who(g)); g.run(30); d2=saved(g)
                for r2 in ROADS:
                    with sinks(("X",at)): g2,rr=load(d2,r2); g2 and print("   again",g2.log.digest()==g.log.digest(),who(g2)==who(g))
@scene
def home():
    """our officer visits the X, comes home in play; in the replay she is gone while he is aboard. Another seat keeps the acts' road"""
    from tests.test_between_hulls import _brig_alongside
    w,_v,hull=_brig_alongside(); h=seat(w.first_hull,"mA",officer); seat(hull,"mX",captain,60)
    w.world_order(brig("Y",lon="5 27 W")); w.run(180-w.clock.tick); 
    y=w.vessels.find("Y"); print("Y",y.crew); y.crew and seat(y.crew,"mY",captain,120)
    name=str(h.station.person); e=w.submit(f"send the boat to the X with {name}"); print(e.kind)
    for _ in range(3000):
        w.run(1)
        if h.visiting: break
    t0=w.clock.tick; print("visiting",t0,who(w)); w.run(300); 
    e=w.world_order(f'ship "X": order send the boat to the Amazon with {name}'); print(e.kind,e.text[:200])
    for _ in range(3000):
        w.run(1)
        if not h.visiting: break
    t1=w.clock.tick; print("home",t1,who(w)); w.run(400); d=saved(w)
    print("acts by (ship,station):",{k:sum((a.get("ship"),a.get("station"))==k for a in d["station_acts"]) for k in {(a.get("ship"),a.get("station")) for a in d["station_acts"]}})
    for at in (t0+100,):
        for road in ROADS:
            with sinks(("X",at)): g,r=load(d,road)
            if g:
                print("   ",ships(g),who(g)); g.run(30); d2=saved(g)
                for t in offered(r):
                    with sinks(("X",at)): g3,rr=load(d,road,to=t,quiet=True); print("  offered",t,who(g3))
                for r2 in ROADS:
                    with sinks(("X",at)): g2,rr=load(d2,r2); g2 and print("   again",g2.log.digest()==g.log.digest(),who(g2)==who(g))
    print("## the X lost in PLAY too with him aboard: the ordinary save, for comparison")
@scene
def xvisits():
    """the X's captain aboard us when the X goes in the replay; in play he goes home and goes on"""
    from tests.test_between_hulls import _brig_alongside
    w,_v,hull=_brig_alongside(); h=seat(hull,"mX"); seat(w.first_hull,"mA",officer)
    e=w.world_order('ship "X": order send the boat to the Amazon with the captain'); print(e.kind,e.text[:200])
    for _ in range(3000):
        w.run(1)
        if h.visiting: break
    t0=w.clock.tick; print("visiting",t0,who(w)); w.run(300); name=h.station.person
    e=w.submit(f"send the boat to the X with {name}"); print(e.kind,e.text[:200])
    for _ in range(3000):
        w.run(1)
        if not h.visiting: break
    t1=w.clock.tick; print("home",t1,who(w)); w.run(400); d=saved(w)
    for at in (t0+100,):
        for road in ROADS:
            with sinks(("X",at)): g,r=load(d,road)
            if g:
                print("   ",ships(g),who(g)); g.run(30); d2=saved(g)
                for r2 in ROADS:
                    with sinks(("X",at)): g2,rr=load(d2,r2); g2 and print("   again",g2.log.digest()==g.log.digest(),who(g2)==who(g),who(g2))
@scene
def lostboth_visitor():
    from tests.test_between_hulls import _brig_alongside
    w,_v,hull=_brig_alongside(); h=seat(w.first_hull,"mA",officer)
    e=w.submit(f"send the boat to the X with {h.station.person}")
    for _ in range(3000):
        w.run(1)
        if h.visiting: break
    t0=w.clock.tick
    with sinks(("X",t0+100)): w.run(500)
    d=saved(w)
    for road in ROADS:
        with sinks(("X",t0+100)): g,r=load(d,road); g and print("same",g.log.digest()==w.log.digest())
@scene
def number():
    """the replay makes its ships in another order: the X's number is the Y's, and that one is lost"""
    w=base("X","Y"); seat(w.vessels.find("X").crew,"mX"); seat(w.vessels.find("Y").crew,"mY"); seat(w.first_hull,"mA",officer)
    w.run(420-w.clock.tick); d=saved(w)
    whole=World.world_order
    def order(self,text,*a,**k):
        if 'merchant brig "X"' in str(text) and getattr(self,"_replaying",False) or 'merchant brig "X"' in str(text) and self.__dict__.get("_replaying"):
            text=str(text).replace("a merchant brig","a nonesuch of nowhere")
        return whole(self,text,*a,**k)
    World.world_order=order
    for s in ([],[("Y",150)]):
        for road in ROADS:
            print("--- lost:",s)
            with sinks(*s): g,r=load(d,road)
            g and print(ships(g),who(g))
@scene
def lostagain():
    w=base("X","Y"); seat(w.vessels.find("X").crew,"mX"); seat(w.vessels.find("Y").crew,"mY"); w.run(420-w.clock.tick); d=saved(w)
    print("mX orders",[e["tick"] for e in d["station_acts"] if e.get("ship")=="ship-1" and ("order" in e or "submit" in json.dumps(e))][:20])
    print("inputs X",[(e["tick"],e.get("order")) for e in d["inputs"] if e.get("ship")=="ship-1"])
    with sinks(("X",150)): g,r=load(d,ROADS[1],quiet=True)
    g.run(60); d2=saved(g)
    print("d2 inputs X",[(e["tick"],e.get("order")) for e in d2["inputs"] if e.get("ship")=="ship-1"], d2.get("ships_gone"))
    for road in ROADS:
        with sinks(("X",70)): g2,r2=load(d2,road)
        g2.run(30); d3=saved(g2); print("parts",[(b["id"],b.get("since"),b["acts"],b["inputs"]) for b in d3["left_out"]],d3.get("ships_gone"))
        for by in ROADS:
            with sinks(("X",70)): g3,r3=load(d3,by); print("same",g3.log.digest()==g2.log.digest())
            d4=saved(g3); print("parts",[(b["id"],b.get("since"),b["acts"],b["inputs"]) for b in d4["left_out"]])
def again(g,s,label=""):
    d2=saved(g)
    for r2 in ROADS:
        with sinks(*s): g2,rr=load(d2,r2,quiet=True)
        if not g2: continue
        print("   second load",label,r2[:10],"log same",g2.log.digest()==g.log.digest(),"seats",who(g2)==who(g),[x[:330] for x in rr.words[1:]])
        d3=saved(g2)
        for r3 in ROADS:
            with sinks(*s): g3,rr=load(d3,r3,quiet=True)
            if g3: print("        third",r3[:10],"log same",g3.log.digest()==g.log.digest(),[x[:200] for x in rr.words[1:]])
@scene
def steers():
    """the X's captain does what our log sees before she is lost: he hails us"""
    w=base("X"); seat(w.vessels.find("X").crew,"mX",order="set all plain sail"); seat(w.first_hull,"mA",officer)
    w.vessels.find("X").crew
    w.run(420-w.clock.tick); d=saved(w); s=[("X",350)]
    for road in ROADS:
        with sinks(*s): g,r=load(d,road)
        g.run(30); again(g,s)
        with sinks(*s): g3,_=load(saved(g),road,to=200); print("to 200 of the second:",who(g3))
    print("## the like, lost in play too")
    with sinks(*s):
        w=base("X"); seat(w.vessels.find("X").crew,"mX",order="set all plain sail"); seat(w.first_hull,"mA",officer); w.run(450-w.clock.tick)
    d=saved(w)
    for road in ROADS:
        with sinks(*s): g,r=load(d,road); print("same as play",g.log.digest()==w.log.digest())
@scene
def quiet():
    w=base("X","Y"); seat(w.first_hull,"mA",officer); w.run(420-w.clock.tick); d=saved(w)
    print([ (b["id"],list(b)) for b in d.get("hulls") or []],[b["id"] for b in d.get("hull_logs") or []])
    for road in ROADS:
        with sinks(("X",150)): g,r=load(d,road)
        g and print(ships(g)); g.run(30); again(g,[("X",150)])
@scene
def number2():
    """X never made in the replay; Y has her number; nothing done aboard either till 300; the replay's ship-1 (Y) lost at 150"""
    w=base("X","Y"); seat(w.first_hull,"mA",officer); w.run(300-w.clock.tick); seat(w.vessels.find("X").crew,"mX"); w.run(420-w.clock.tick); d=saved(w)
    whole=World.world_order
    def order(self,text,*a,**k):
        if 'merchant brig "X"' in str(text) and self.__dict__.get("_replaying"): text=str(text).replace("a merchant brig","a nonesuch of nowhere")
        return whole(self,text,*a,**k)
    World.world_order=order
    for road in ROADS:
        with sinks(("Y",150)): g,r=load(d,road)
        g and print(ships(g),who(g),[(b["id"],b.get("name"),b.get("since")) for b in saved(g)["left_out"] or []])
@scene
def home2():
    from tests.test_between_hulls import _brig_alongside
    w,_v,hull=_brig_alongside(); h=seat(w.first_hull,"mA",officer)
    w.world_order(brig("Y",lon="5 27 W")); w.run(180-w.clock.tick); y=w.vessels.find("Y"); y.crew and seat(y.crew,"mY",captain,120)
    name=str(h.station.person); w.submit(f"send the boat to the X with {name}")
    for _ in range(3000):
        w.run(1)
        if h.visiting: break
    t0=w.clock.tick; w.run(300); e=w.vessels.find("X").crew.submit(f"send the boat to the Amazon with {name}"); print(e.kind,e.text[:100])
    for _ in range(3000):
        w.run(1)
        if not h.visiting: break
    t1=w.clock.tick; print("out",t0,"home",t1,who(w)); w.run(400); d=saved(w); s=[("X",t0+100)]
    print({k:sum((a.get("ship"),a.get("station"))==k for a in d["station_acts"]) for k in {(a.get("ship"),a.get("station")) for a in d["station_acts"]}})
    for road in ROADS:
        with sinks(*s): g,r=load(d,road)
        if g: print("   ",ships(g),who(g),[(b["id"],b.get("since"),[(q["station"]["name"],len(q["transcript"])) for q in b["agents"]],{k:len(v) for k,v in b["agent_journals"].items()}) for b in saved(g)["left_out"]]); g.run(30); again(g,s)
@scene
def xvisits2():
    from tests.test_between_hulls import _brig_alongside
    w,_v,hull=_brig_alongside(); seat(w.first_hull,"mA",officer)
    n={"n":0}
    def act(last,turns):
        if "tool_results" in last: return Reply()
        n["n"]+=1
        if n["n"]==3: return Reply(calls=(call("submit_order",text="send the boat to the Amazon with the captain"),))
        if n["n"]>40 and n["n"]%6==0: return Reply(calls=(call("come_aboard"),)) if False else Reply(calls=(call("journal",note=f"back {n['n']}"),))
        return Reply(calls=(call("journal",note=f"mX {n['n']}."),))
    h=Harness(hull,captain(SamplingPolicy.in_lockstep(30,"urgent"),world=hull),Fake([act],loop=True)); h.model_name,h.door,h.save_fn="mX","runner",lambda *_:None; h.start()
    for _ in range(3000):
        w.run(1)
        if h.visiting: break
    t0=w.clock.tick; print("abroad",t0,h.visiting,who(w)); w.run(200); e=hull.submit(f"send the boat to the Amazon"); print(e.kind)
    me=str(getattr(h._home and None,'name',''))
    e=w.world_order("person: Mr Bradley comes aboard the X"); print(e.text[:140]); w.run(3); t1=w.clock.tick; print("home",t1,h.visiting,who(w)); w.run(300); d=saved(w); s=[("X",t0+100)]
    for road in ROADS:
        with sinks(*s): g,r=load(d,road)
        if g: print("   ",ships(g),who(g)); g.run(30); again(g,s)
@scene
def prize():
    import tests.test_prizes as prizes
    ticked=World.tick
    def tick(self,*a,**k):
        done=ticked(self,*a,**k)
        if self.clock.tick==700: prizes.action.strike(self.vessels.find("X").crew,False,"to the frigate")
        return done
    World.tick=tick
    w=prizes._frigate(7); w.submit("set plain sail"); w.submit("heave to")
    w.world_order('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest'); w.world_order('ship "X": intent bound for Brest'); w.run(61)
    w.world_order('ship "X": order heave to for a watch'); w.stations.bind("officer of the watch",prizes.P.prize_master(w,prizes.P._doctrine(w.vessels.own)))
    seat(w,"cap",captain,300); m=seat(w,"master",officer,300); w.run(720); w.submit("take possession of her"); w.run(1500)
    t=w.clock.tick; print("the master went",m.world is not w,t,who(w)); w.run(1000); d=saved(w); s=[("X",t+100)]
    for road in ROADS:
        with sinks(*s): g,r=load(d,road)
        if g: print("   ",ships(g),who(g))
        for u in offered(r):
            with sinks(*s): g3,_=load(d,road,to=u,quiet=True); g3 and print("  offered",u,ships(g3),who(g3))
        if g: g.run(30); again(g,s)
def play_home():
    from tests.test_between_hulls import _brig_alongside
    w,_v,hull=_brig_alongside(); h=seat(w.first_hull,"mA",officer)
    w.world_order(brig("Y",lon="5 27 W")); w.run(180-w.clock.tick); y=w.vessels.find("Y"); y.crew and seat(y.crew,"mY",captain,120)
    name=str(h.station.person); w.submit(f"send the boat to the X with {name}")
    for _ in range(3000):
        w.run(1)
        if h.visiting: break
    t0=w.clock.tick; w.run(300); w.vessels.find("X").crew.submit(f"send the boat to the Amazon with {name}")
    for _ in range(3000):
        w.run(1)
        if not h.visiting: break
    t1=w.clock.tick; w.run(400); return w,t0,t1
@scene
def home3():
    w,t0,t1=play_home(); d=saved(w); print("out",t0,"home",t1,"end",w.clock.tick,who(w))
    acts=[a for a in d["station_acts"] if a.get("ship")=="ship-1" and "officer of the watch"==a.get("station")]
    print("X, plain name:",[(a["tick"],sorted(a)) for a in acts][:8]); print(json.dumps(acts[0])[:600]); print(json.dumps(acts[-1])[:600])
    notes=lambda dd:sorted(set((e["tick"],e["text"]) for e in _all(dd) ))
    def _all(dd):
        out=[]
        def walk(o):
            if isinstance(o,dict):
                if "tick" in o and "text" in o and str(o["text"]).startswith("mA note"): out.append(o)
                [walk(v) for v in o.values()]
            elif isinstance(o,list): [walk(v) for v in o]
        walk(dd); return out
    print("play: mA's notes",len(notes(d)),"after home",len([n for n in notes(d) if n[0]>t1]))
    s=[("X",t0+100)]
    for road in ROADS:
        with sinks(*s): g,r=load(d,road)
        if not g: continue
        g.run(30); d2=saved(g); n=notes(d2)
        print("   next save: mA's notes",len(n),"after home",len([x for x in n if x[0]>t1]),"| 'mA' as a seat in it:",[ (k,(b or {}).get("id")) for k in ("agents","hulls","left_out") for b in d2.get(k) or [] if '"mA"' in json.dumps(b)], "journals",{k:len(v) for k,v in (d2.get("agent_journals") or {}).items()},"agents",[a["station"]["name"] for a in d2.get("agents") or []])
        print("   Amazon's officer's station holder",getattr(g.first_hull.stations.holder("officer of the watch"),"name",None),"seat",[k for k in (g.first_hull.__dict__.get("agents") or {})])
def strip(d,*k): return {a:b for a,b in d.items() if a not in k}
def lad(d,s,road,anyway=False,to=None):
    with sinks(*s): g,r=load(d,road,to=to,anyway=anyway)
    if g:
        me=players_person(g); print("    ",ships(g),who(g),"| player:",me and (me.name,me.hull,me.where,"dead" if getattr(me,"dead",False) else ""),"| followed",g.followed,"| own",g.players.ship.name,"lost" if g.players.ship_lost else "")
    return g,r
@scene
def aboardx():
    """the player's person aboard the X when the replay loses her; aboard to the end, or home before it"""
    from tests.test_between_hulls import _brig_alongside
    for home in (False,True):
        w,_v,x=_brig_alongside(); him=w.people.captain; w.submit(f"send the boat to the X with {him.name}")
        for _ in range(3600):
            w.run(1)
            if him.hull==_v.id: break
        t0=w.clock.tick; w.run(200)
        if home:
            e=w.world_order(f"person: {him.name} comes aboard"); print("home:",e.text[:120])
            if str(him.hull)!="the ship":
                e=w.submit("come aboard"); print(e.text[:120])
                for _ in range(3600):
                    w.run(1)
                    if him.hull=="the ship": break
        w.run(200); d=saved(w); print("######## home before the end:",home,"aboard",t0,"end",w.clock.tick,"player_in",d.get("player_in"),"first_ship_foundered",d.get("first_ship_foundered"))
        s=[("X",t0+90)]
        for road in ROADS[:2]:
            for lab,dd in (("this build's save",d),("without the two fields",strip(d,"player_in","first_ship_foundered"))):
                print("--",lab); g,r=lad(dd,s,road)
                for t in offered(r) if r else []: lad(d,s,road,to=t)
                if not g: g,r=lad(dd,s,road,anyway=True)
                g.run(60); d2=saved(g); print("   next save player_in",d2.get("player_in")); lad(d2,s,road)
@scene
def olderown():
    w=base("X"); seat(w.vessels.find("X").crew,"mX"); seat(w.first_hull,"mA",officer)
    for at in (100,300): w.run(at-w.clock.tick); w.submit("say all is well")
    w.run(420-w.clock.tick); d=strip(saved(w),"player_in","first_ship_foundered")
    for t in (None,155): print("## older save, play lived, replay lost at 150; to",t); lad(d,[("FIRST",150)],ROADS[1],to=t)
    for lost in (150,2000):
        w=base("X"); seat(w.vessels.find("X").crew,"mX"); seat(w.first_hull,"mA",officer)
        with sinks(("FIRST",lost)): w.run(6000-w.clock.tick)
        d=strip(saved(w),"player_in","first_ship_foundered")
        print("## older save, play lost at",lost,"end 6000, replay at 170"); lad(d,[("FIRST",170)],ROADS[1])
@scene
def asleep():
    """the player has taken the Fly and sailed off; the Amazon, first ship, is far: older save"""
    from tests.test_ship_changed import fly_taken_up
    from freesail.world.geo import destination
    w,fly,me,e=fly_taken_up(); t0=w.clock.tick; seat(w.first_hull,"mA",officer); w.run(100)
    v=w.sea_vessels.player_shadow(w) if hasattr(w.sea_vessels,"player_shadow") else None
    n0=len(w.first_hull.log.all()); w.submit("weigh"); w.run(9000); print("Amazon awake",w.first_hull.awake,"lines",n0,len(w.first_hull.log.all()),[ (x.tick,x.kind) for x in w.first_hull.log.all()][-4:])
    d=saved(w); b=d.get("log_end"); print("log_end",b); d=strip(d,"player_in","first_ship_foundered"); lad(d,[("FIRST",t0+300)],ROADS[1])
@scene
def cross_make():
    import os; o=pathlib.Path("..")/sys.argv[2]; o.mkdir(exist_ok=True)
    w=base("X","Y"); seat(w.vessels.find("X").crew,"mX"); seat(w.first_hull,"mA",officer); w.run(420-w.clock.tick); replay.save_to_file(w,o/"plain.json")
    if pathlib.Path("freesail/core/left_out.py").exists() and "since" in open("freesail/core/left_out.py").read():
        with sinks(("X",150)): g,_=load(saved(w),ROADS[0],quiet=True)
        g.run(30); replay.save_to_file(g,o/"since.json")
    with sinks(("FIRST",150)):
        w=base("X"); seat(w.vessels.find("X").crew,"mX"); w.run(420-w.clock.tick); replay.save_to_file(w,o/"foundered.json")
@scene
def cross_load():
    for p in sorted((pathlib.Path("..")/sys.argv[2]).glob("*.json")):
        d=json.loads(p.read_text()); print("====",p.stem,"fields",{k:d.get(k,"-") for k in ("player_in","first_ship_foundered")},"left_out",[(b["id"],b.get("since")) for b in d.get("left_out") or []])
        s=[("X",150)] if p.stem=="since" else [("FIRST",150)] if p.stem=="foundered" else []
        for cp in (True,False):
            q=pathlib.Path(tempfile.mkdtemp())/"g.json"; q.write_text(p.read_text())
            if cp: q.with_suffix(".checkpoint").write_bytes(p.with_suffix(".checkpoint").read_bytes())
            with sinks(*s):
                try: g,r=replay.load_report(q,ship_factory); print("  ",r.how,r.road,who(g),"\n     ","\n      ".join(x[:300] for x in r.words))
                except BaseException as e: print("   ",type(e).__name__,str(e)[:300])
@scene
def observed():
    from tests.test_observer import observed_world
    w,_=observed_world(); w.run(30)
    try: d=saved(w); print("saved; fields",d.get("player_in","-"),d.get("first_ship_foundered","-")); g=replay.replay(d); print("loaded",g.clock.tick)
    except Exception as e: print("save:",type(e).__name__,e); traceback.print_exc(limit=-2,file=sys.stdout)
@scene
def inhome():
    """he was in the X when the replay lost her, and home by the save's end: what game is he handed"""
    from tests.test_between_hulls import _brig_alongside
    w,_v,x=_brig_alongside(); him=w.people.captain; w.submit(f"send the boat to the X with {him.name}")
    for _ in range(3600):
        w.run(1)
        if him.hull==_v.id: break
    t0=w.clock.tick; w.run(200); w.submit("come aboard")
    for _ in range(3600):
        w.run(1)
        if him.hull=="the ship": break
    w.run(100); e=w.submit("set the royals"); print("in play, home:",e.kind,e.text[:120]); w.run(100); d=saved(w); print("player_in",d.get("player_in","-"))
    from freesail.ui.server import Driver
    for road in ROADS[:1]:
        g,r=lad(d,[("X",t0+90)],road)
        print("own",g.own.ship.name,"royals order in the log:",[ (e.tick,e.kind,e.text[:90]) for e in g.log.all() if "royals" in e.text][:4])
        for how in ("world","page"):
            D=Driver(g); D.hold(); D.emit_snapshot=lambda *a,**k:None
            for o in ("where am i","set the royals","heave to","come aboard","go below","send the boat to the Amazon with Captain Bowen","follow Amazon","where am i"):
                try:
                    e=(g.submit if how=="world" else D.submit)(o); print("   ",how,"|",o,"->",getattr(e,"kind",""),str(getattr(e,"text",e))[:170])
                except BaseException as x_: print("   ",how,"|",o,"-> RAISES",type(x_).__name__,str(x_)[:150])
        try: D.snapshot(); print("    the page's snapshot is made")
        except BaseException as x_: print("    snapshot RAISES",type(x_).__name__,str(x_)[:200])
        g.run(120); e=g.world_order(f"person: {him.name} comes aboard"); print("    by the owner's hand:",e.text[:170]); lad(saved(g),[("X",t0+90)],road)
@scene
def dropped():
    from tests.test_between_hulls import _brig_alongside
    w,_v,x=_brig_alongside(); him=w.people.captain; seat(w.first_hull,"mA",officer); w.submit(f"send the boat to the X with {him.name}")
    for _ in range(3600):
        w.run(1)
        if him.hull==_v.id: break
    t0=w.clock.tick; w.run(200); w.submit("say good day"); w.submit("come aboard")
    for _ in range(3600):
        w.run(1)
        if him.hull=="the ship": break
    t1=w.clock.tick
    for o in ("set the royals","say we are home","take in the royals","go below"): w.run(100); print("  play",w.clock.tick,o,w.submit(o).kind)
    w.run(100); d=saved(w); print("lost at",t0+90,"home at",t1,"inputs after home",[(e["tick"],e.get("order"),e.get("ship")) for e in d["inputs"] if e["tick"]>=t0])
    for road in ROADS:
        g,r=lad(d,[("X",t0+90)],road)
        if not g: g,r=lad(d,[("X",t0+90)],road,anyway=True)
        print("   his orders in the game handed over:",[(e.tick,e.kind,e.text[:60]) for e in g.log.all() if e.tick>t1 and ("order." in e.kind or "captain.below" in e.kind or "said" in e.kind)])
        g.run(30); d2=saved(g); print("   next save's inputs:",[(e["tick"],e.get("order")) for e in d2["inputs"] if e["tick"]>=t1])
        for r2 in ROADS: 
            with sinks(("X",t0+90)): g2,rr=load(d2,r2,quiet=True)
            g2 and print("   second load: the same as the game handed over",g2.log.digest()==g.log.digest(),[x[:200] for x in rr.words[1:]])
@scene
def consortgap():
    """a consort sunk at 150, let go at 180: handed over at 160 and played on: what the player and her captain have"""
    w=base("X"); seat(w.vessels.find("X").crew,"mX"); seat(w.first_hull,"mA",officer); w.run(420-w.clock.tick); d=saved(w)
    for road in ROADS:
        with sinks(("X",150)):
            g,r=lad(d,[("X",150)],road,to=160); g.run(60); print("   a minute on:",ships(g),who(g)); d2=saved(g); print("   left_out",d2.get("left_out"),"gone",d2.get("ships_gone"),"mX in the save:",'"mX"' in json.dumps(d2))
        lad(d2,[("X",150)],road)
@scene
def before_seating():
    """carried fault 345: a load to a moment before a model was seated, and the game played on"""
    w=base("X"); seat(w.first_hull,"mA",officer); w.run(200-w.clock.tick); h=seat(w.vessels.find("X").crew,"mX"); w.run(100); h.door_act("leave","Enough.","the opt_out tool",final=True); w.run(420-w.clock.tick); d=saved(w)
    for t in (150,250):
        for road in ROADS:
            g,r=load(d,road,to=t); print("   at once",who(g),"mX may be seated",seating(g,"captain","mX").ok); n=len(g.log.all()); g.run(300); print("   300 s on",who(g),"mX may be seated",seating(g,"captain","mX").ok,"notes after the moment",[e.text for hu in g.hulls.values() for j in [getattr(hu,"agent_journals",None)] if j for v in j.values() for e in getattr(v,"entries",[]) if e.tick>t][:4])
@scene
def seated():
    """the player seated as our officer of the watch goes aboard the X; the X lost in the replay alone; or the Amazon, or a third, Y"""
    from tests.test_between_hulls import _brig_alongside
    from freesail.agents.seat import seat_player
    w,_v,x=_brig_alongside(); w.world_order(brig("Y",lon="5 27 W")); s_=seat_player(w,"officer of the watch"); seat(x,"mX"); man=w.stations.holder("officer of the watch"); print(man.name,w.submit(f"send the boat to the X with {man.name}").kind)
    for _ in range(3600):
        w.run(1)
        if man.hull==_v.id: break
    t0=w.clock.tick; w.run(400); d=saved(w); print("aboard",t0,man.hull,"followed",w.followed,"seat in",s_.world.ship.name,"player_in",d["player_in"])
    for what in ("X","Y","FIRST"):
        for road in ROADS:
            print("##",what,"lost"); 
            with sinks((what,t0+90)): g,r=load(d,road)
            for t in offered(r)[:1]:
                with sinks((what,t0+90)): g,r=load(d,road,to=t,quiet=True); g and print("   at offered",t,ships(g),saved(g)["player_in"])
if __name__=="__main__":
    S[sys.argv[1]]()
