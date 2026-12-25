import sys, json, tempfile, traceback, os
from pathlib import Path
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import officer, captain
from freesail.agents.model import Reply
from freesail.agents.harness import harnesses_of
from freesail.agents.remote import home_harness
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from freesail.world import movement as M
from tests.test_between_hulls import _run_until, _brig_alongside
W="officer of the watch"
def fake(do=()):
    """gives the orders of `do` one a sample, then a note now and then"""
    left=list(do)
    def act(last,turns):
        if "tool_results" in last: return Reply()
        if left:
            when,o=left[0]
            if when in str(last): left.pop(0); return Reply(calls=[call("submit_order",text=o)])
        return Reply(calls=[call("journal",note="Here.")])
    return Fake([act],loop=True)
def seat(hull,make=officer,do=(),name="ONE",every=60):
    h=Harness(hull,make(SamplingPolicy.in_lockstep(every,"notable","urgent"),world=hull),fake(do)); h.model_name,h.door,h.save_fn=name,"mcp",lambda *_:None; h.start(); return h
def again(hull,name,who="TWO",do=()):
    h=home_harness(hull,name)
    if h is None: print("   (no seat there yet: a new one)"); return seat(hull,captain if name=="captain" else officer,do,who)
    h.reseat(fake(do),identity=who,door="mcp"); return h
def letgo(h,how="stand_down"): h.door_act("stand_down","to rest","its own word") if how=="stand_down" else h.door_act("leave","gone","the client gone",final=False)
def st(w):
    return {hid:(h.log.digest(),sorted((n,a.model_name,"let go" if a.agent.released else "held","visiting" if a.visiting else "",a.agent.has_deck) for n,a in h.agents.items()),sorted(h.stations.names()),{n:getattr(h.stations.holder(n),"name",None) for n in h.stations.names()}) for hid,h in w.hulls.items()}
NM=("log","seats","list","bound")
def seats(w): return {h.ship.name:[(n,a.model_name,"let go" if a.agent.released else "HELD",*(["visiting"] if a.visiting else []),*(["deck"] if a.agent.has_deck else [])) for n,a in h.agents.items()] for h in w.hulls.values() if h.agents}
def diff(a,b):
    out=[]
    for k in sorted(set(a)|set(b)):
        if k not in a or k not in b: out.append((k,"missing")); continue
        for n,x,y in zip(NM,a[k],b[k]):
            if x!=y: out.append((k,n)+(() if n=="log" else (str(x)[:260],"!=",str(y)[:260])))
    return out or "SAME"
def firstlog(w,g):
    for hid,h in w.hulls.items():
        if hid in g.hulls:
            A=[(e.tick,e.kind,e.text) for e in h.log.all()]; B=[(e.tick,e.kind,e.text) for e in g.hulls[hid].log.all()]
            for x,y in zip(A+[None]*9,B+[None]*9):
                if x!=y: print("       first other line in",hid,"\n          play  ",str(x)[:230],"\n          replay",str(y)[:230]); break
def loads(data,path,w,deep=2,tag=""):
    a=st(w)
    rs=[]
    if path:
        c,r=replay.load_report(path,ship_factory); print("  ",tag,r.how,diff(a,st(c)),[x[:220] for x in r.words if "build" not in x][:3])
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try: g=replay.replay(json.loads(json.dumps(data)),ship_factory,road=road)
        except Exception as e: print("  ",tag,road,"STOPS",type(e).__name__,e); traceback.print_exc(limit=-3,file=sys.stdout); continue
        d=diff(a,st(g)); print("  ",tag,road,d)
        if d!="SAME": firstlog(w,g); print("       partings",[(f["tick"],str(f["why"])[:90],f.get("station")) for f in g.__dict__.get("replay_partings") or []])
        if deep>1: loads(json.loads(json.dumps(g.save())),None,w,deep-1,tag+" >"+road[:5]+">")
def show(w,t): print(f" [{t}] tick {w.clock.tick}",seats(w))
def moves(w): return [(a["tick"],a.get("ship"),a["station"]) for a in w.station_acts if "with_its_person" in a]
def finish(w,deep=2):
    d=Path(os.environ.get("OUT") or tempfile.mkdtemp()); p=d/(sys.argv[1]+"_"+str(finish.n)+".json"); finish.n+=1
    replay.save_to_file(w,p); print(" acts of the move:",moves(w))
    if not os.environ.get("OUT"): loads(json.loads(p.read_text()),p,w,deep)
    else: (d/(p.stem+".state")).write_text(json.dumps(st(w)))
finish.n=0
S={}
def scene(f): S[f.__name__]=f; return f
def hand(w,t):
    e=w.world_order(t); print("   hand:",t,"->",e.data.get("result"),e.text[:130]); return e
def deck(w,man,ship=None):
    if ship: hand(w,f'ship "{ship}": order {man.name}, you have the deck')
    else: print("   deck:",w.submit("you have the deck").kind)
    w.run(60)
def lynx_out(orders=(("a visitor","go ashore"),)):
    from tests.test_visitor_ashore import at_falmouth
    w,l=at_falmouth(); h=seat(l,do=orders); him=l.stations.holder(W); hand(w,f'ship "Lynx": order send the boat to the Amazon with {him.name}'); return w,l,h,him
@scene
def shore():
    for when in ("aboard the Amazon","ashore"):
        for how in ("stand_down","client"):
            print("== the Lynx's officer, let go",when,how,"; home by the hand")
            w,l,h,him=lynx_out()
            if when=="aboard the Amazon": _run_until(w,lambda: him.where=="shore" and not w.dealings.boat.away,3.0) if False else _run_until(w,lambda: h.visiting,3.0)
            else: _run_until(w,lambda: him.where=="shore" and not w.dealings.boat.away,3.0)
            letgo(h,how); show(w,"let go"); print("  ",him.where,him.hull)
            hand(w,f"person: {him.name} comes aboard the Lynx"); w.run(60); show(w,"home"); again(l,W); w.run(60); deck(w,him,"Lynx"); show(w,"taken again"); finish(w)
@scene
def shoreheld():
    print("== HELD, ashore, home by the hand"); w,l,h,him=lynx_out(); _run_until(w,lambda: him.where=="shore" and not w.dealings.boat.away,3.0); show(w,"ashore"); print("  ",him.where,him.hull)
    finish(w,1)
    hand(w,f"person: {him.name} comes aboard the Lynx"); w.run(120); show(w,"home"); deck(w,him,"Lynx"); w.run(60); show(w,"deck"); finish(w)
    letgo(h); w.run(30); again(l,W); w.run(60); show(w,"let go and taken again"); finish(w)
@scene
def ours():
    from tests.test_visitor_ashore import at_falmouth
    for held in (True,False):
        print("== the AMAZON's officer visits the Lynx, ashore there, home by the hand; held",held)
        w,l=at_falmouth(); h=seat(w.first_hull,do=(("a visitor","go ashore"),)); him=w.stations.holder(W); e=w.submit(f"send the boat to the Lynx with {him.name}"); print(e.kind)
        _run_until(w,lambda: him.where=="shore" and not l.dealings.boat.away,3.0); show(w,"ashore"); print("  ",him.where,him.hull)
        if not held: letgo(h)
        hand(w,f"person: {him.name} comes aboard"); w.run(60); show(w,"home"); print("  ",him.where,him.hull,him.aboard)
        if not held: again(w.first_hull,W); w.run(30)
        deck(w,him); show(w,"deck"); finish(w)
@scene
def plainshore():
    """nobody visiting: our officer ashore from his own ship, and aboard again by the hand"""
    from tests.test_visitor_ashore import at_falmouth
    for held in (True,False):
        w,l=at_falmouth(); h=seat(w.first_hull); him=w.stations.holder(W); hand(w,f"person: {him.name} goes ashore"); w.run(60); print("  ",him.where,him.hull,him.aboard)
        if not held: letgo(h)
        hand(w,f"person: {him.name} comes aboard"); w.run(60); print("  ",him.where,him.hull,him.aboard,[e.text[:90] for e in list(w.log)[-4:]]); 
        if not held: again(w.first_hull,W)
        deck(w,him); show(w,"held %s"%held); finish(w)
def brig(): 
    w,b,x=_brig_alongside(); h=seat(w.first_hull); man=w.stations.holder(W); return w,b,x,h,man
def out(w,x,h,man): print("  ",w.submit(f"send the boat to the X with {man.name}").kind); _run_until(w,lambda: str(man.hull)==str(x.id),2.0)
@scene
def bound():
    for held in (False,True):
        print("== another man bound to our watch while the first visits; let go first" if not held else "== the like, the first still HELD, let go after")
        w,b,x,h,man=brig(); out(w,x,h,man); w.run(60)
        if not held: letgo(h); w.run(30)
        other=next(p for p in w.people.people if p is not man and p is not w.people.captain); w.stations.bind(W,other); w.run(30); show(w,"bound "+other.name)
        if held: print("   page asks:",home_harness(w.first_hull,W).agent.released); letgo(h); w.run(30); show(w,"let go")
        g=again(w.first_hull,W); w.run(60); deck(w,other); show(w,"taken again"); print("   holder",w.stations.holder(W).name,"X's list",[n for n in x.stations.names() if "aboard" in n]); finish(w)
        x.submit(f"send the boat to the Amazon with {man.name}"); _run_until(w,lambda: str(man.hull)!=str(x.id),2.0); w.run(60); show(w,"the first home again"); finish(w,1)
@scene
def visithome():
    print("== let go abroad, taken again abroad, home; twice round"); w,b,x,h,man=brig(); out(w,x,h,man); letgo(h); w.run(30); again(w.first_hull,W); w.run(60); show(w,"taken abroad"); finish(w,1)
    letgo(h); x.submit(f"send the boat to the Amazon with {man.name}"); _run_until(w,lambda: str(man.hull)!=str(x.id),2.0); w.run(30); show(w,"home"); again(w.first_hull,W,"THREE"); deck(w,man); show(w,"taken"); finish(w)
def strikes(at):
    import tests.test_prizes as P
    t=World.tick
    def tick(self,*a,**k):
        d=t(self,*a,**k)
        if self.clock.tick==at: P.action.strike(self.vessels.find("X").crew,False,"to the frigate")
        return d
    World.tick=tick; return lambda: setattr(World,"tick",t)
def french():
    import tests.test_prizes as P
    w=P._frigate(7); w.submit("set plain sail"); w.submit("heave to"); w.world_order('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest'); w.world_order('ship "X": intent bound for Brest'); w.run(61)
    w.world_order('ship "X": order heave to for a watch'); w.stations.bind(W,P.P.prize_master(w,P.P._doctrine(w.vessels.own))); return w
def prize(when):
    print("== our officer made her prize master; his seat:",when); undo=strikes(700)
    try:
        w=french(); h=seat(w,officer); man=w.stations.holder(W)
        if when=="let go before": w.run(300); letgo(h)
        w.run(720-w.clock.tick); x=w.vessels.find("X").crew
        print("  ",w.submit("take possession of her").text[:100]); _run_until(w,lambda: str(man.hull)==str(x.id),2.0); w.run(120); show(w,"he has her"); print("   home",man.home,"X's captain",getattr(x.stations.holder("captain"),"name",None),"our watch",getattr(w.stations.holder(W),"name",None))
        if when=="let go after": letgo(h); w.run(30); show(w,"let go")
        if when!="held":
            try: g=again(w.first_hull,W); w.run(60); show(w,"OUR watch taken again"); deck(w,None); show(w,"deck")
            except Exception as e: print("   our watch:",type(e).__name__,str(e)[:200])
        else:
            hh=home_harness(w.first_hull,W); print("   our watch's harness:",hh)
        finish(w)
        c=home_harness(x,"captain"); print("   her captain's harness",c and (c.station.name,c.agent.released))
        if when=="let go after" and c and c.agent.released: again(x,"captain","THREE"); w.run(60); show(w,"her captain taken again"); finish(w,1)
    finally: undo()
@scene
def prize1(): prize("let go before")
@scene
def prize2(): prize("let go after")
@scene
def prize3(): prize("held")
def visitprize(when):
    print("== aboard her on a visit when she is made a prize; his seat:",when); undo=strikes(1100)
    try:
        w=french(); h=seat(w,officer); man=w.stations.holder(W); x=w.vessels.find("X").crew
        e=w.submit(f"send the boat to the X with {man.name}"); print("  ",e.text[:120]); _run_until(w,lambda: str(man.hull)==str(x.id),0.3); w.run(5); show(w,"visiting")
        if when=="let go before": letgo(h)
        w.run(1110-w.clock.tick)
        for _ in range(40):
            e=w.submit("take possession of her")
            if e.kind!="order.rejected": break
            w.run(60)
        print("  ",w.clock.tick,e.text[:200]); w.run(900); show(w,"possession"); rec=getattr(w.vessels.find("X"),"prize",None); print("   master",(rec or {}).get("master"),"| he",man.name,"home",man.home,"in",man.hull,"| our watch",getattr(w.stations.holder(W),"name",None),"| X's captain",getattr(x.stations.holder("captain"),"name",None),"X's list",[n for n in x.stations.names() if "aboard" in n])
        finish(w,1)
        if when=="let go after" and not h.agent.released: letgo(h); w.run(30); show(w,"let go")
        if when!="held":
            g=again(w.first_hull,W); w.run(60); show(w,"OUR watch taken again"); deck(w,None); show(w,"deck"); print("   X's list",[n for n in x.stations.names() if "aboard" in n]); finish(w)
    finally: undo()
@scene
def vprize1(): visitprize("let go before")
@scene
def vprize2(): visitprize("let go after")
@scene
def vprize3(): visitprize("held")
@scene
def prize4():
    """her prize master's seat let go, and the PRIZE's captain's station asked for first"""
    undo=strikes(700)
    try:
        w=french(); h=seat(w,officer); man=w.stations.holder(W); w.run(720-w.clock.tick); x=w.vessels.find("X").crew
        w.submit("take possession of her"); _run_until(w,lambda: str(man.hull)==str(x.id),2.0); w.run(120); show(w,"he has her"); letgo(h); w.run(30); show(w,"let go")
        g=again(x,"captain","TWO"); print("   asked for the X's captain's station; the seat given is",g.station.name,"in",g.world.ship.name); w.run(60); show(w,"taken again")
        from freesail.agents import tools
        for o in ("where am i","heave to","you have the deck"): print("     ",o,"->",str(tools.call(g.world,g.station.name,"submit_order",{"text":o}))[:200])
        print("   holders: our watch",getattr(w.first_hull.stations.holder(W),"name",None),"| X's captain",getattr(x.stations.holder("captain"),"name",None),man.name)
        w.run(60); finish(w,1)
    finally: undo()
@scene
def door4():
    """the same by the harbour's own door"""
    sys.argv=[sys.argv[0],"none"]; sys.path.insert(0,"..")
    undo=strikes(700)
    try:
        import seat27 as Q
        from pathlib import Path as P_
        w=french(); 
        class G2(Q.G):
            def __init__(s): 
                s.w=w; s.b=w.vessels.find("X"); s.x=s.b.crew; Q.Game.__init__(s,P_(tempfile.mkdtemp()),world=w)
                for i in ("ONE","TWO","THREE"): Q.yes_on_record(s.records,i)
        g=G2(); a=Q.ask(g,W,"ONE",""); w.run(720-w.clock.tick); h=w.agents[W]; man=w.stations.holder(W)
        w.submit("take possession of her"); _run_until(w,lambda: str(man.hull)==str(g.x.id),2.0); w.run(120); show(w,"he has her")
        print("  page:",[(d.get("ship") or "ours",d["station"],d["state"],d["model_name"]) for d in g.desk.stations()])
        print("   release:",[r.status_code for r in [g.http.post(a.path+"/release",json={"reason":"the client disconnected","key":a.key,"ship":a.ship})]],h.agent.released)
        if not h.agent.released: letgo(h)
        w.run(30); print("  page:",[(d.get("ship") or "ours",d["station"],d["state"],d["model_name"]) for d in g.desk.stations()])
        b=Q.ask(g,"captain","TWO","X"); show(w,"asked at the door for the X's captain")
        print("  page:",[(d.get("ship") or "ours",d["station"],d["state"],d["model_name"]) for d in g.desk.stations()])
        try: print("  orders:",Q.order(b,"where am i","heave to"))
        except Exception as e: print("  order",type(e).__name__,e)
        c=Q.ask(g,"captain","THREE","X"); show(w,"asked again")
        c=Q.ask(g,W,"THREE",""); w.run(30); show(w,"OUR watch asked"); print("  page:",[(d.get("ship") or "ours",d["station"],d["state"],d["model_name"]) for d in g.desk.stations()])
        w.run(60); finish(w,1)
    finally: undo()
@scene
def visithome2():
    w,b,x,h,man=brig(); out(w,x,h,man); letgo(h); w.run(30); again(w.first_hull,W); w.run(60); letgo(h); x.submit(f"send the boat to the Amazon with {man.name}"); _run_until(w,lambda: str(man.hull)=="the ship",2.0); w.run(30); show(w,"home"); again(w.first_hull,W,"THREE"); deck(w,man); show(w,"taken"); finish(w,1)
@scene
def plain2():
    """our officer, seat let go at home, sent ashore from his own ship and back, by the hand"""
    from tests.test_visitor_ashore import at_falmouth
    w,l=at_falmouth(); h=seat(w.first_hull); him=w.stations.holder(W); w.run(60); letgo(h); hand(w,f"person: {him.name} goes ashore"); w.run(60); print("  ",him.where,him.hull,him.aboard); show(w,"ashore")
    hand(w,f"person: {him.name} comes aboard"); w.run(60); print("  ",him.where,him.hull,him.aboard); again(w.first_hull,W); deck(w,him); show(w,"back"); finish(w,1)
def mastered(at,name):
    """at that tick, in play and replay alike, the man named is made the X's prize master by the prizes' own function"""
    import tests.test_prizes as P
    t=World.tick
    def tick(self,*a,**k):
        d=t(self,*a,**k)
        if self.clock.tick==at:
            x=self.vessels.find("X").crew; man=next(p for p in self.registry.persons() if p.name==name)
            P.P._put_master(self,man,self.first_hull,x,{})
        return d
    World.tick=tick; return lambda: setattr(World,"tick",t)
def midvisit(when):
    print("== made the X's master FROM the visit; his seat:",when)
    w,b,x,h,man=brig(); out(w,x,h,man); w.run(30); show(w,"visiting"); undo=mastered(w.clock.tick+100,man.name)
    try:
        if when=="let go before": letgo(h)
        w.run(160); show(w,"made master"); print("   home",man.home,"in",man.hull,"| our watch",getattr(w.stations.holder(W),"name",None),"| X's captain",getattr(x.stations.holder("captain"),"name",None),"| X's list",[n for n in x.stations.names() if "aboard" in n]); finish(w,1)
        if when=="held": 
            hh=home_harness(w.first_hull,W); print("   our watch's harness:",hh and (hh.world.ship.name,hh.station.name,"let go" if hh.agent.released else "HELD")); return
        if when=="let go after": letgo(h); w.run(30); show(w,"let go")
        again(w.first_hull,W); w.run(60); w.submit("you have the deck"); w.run(60); show(w,"OUR watch taken again"); print("   X's list",[n for n in x.stations.names() if "aboard" in n]); finish(w)
    finally: undo()
@scene
def mid1(): midvisit("let go before")
@scene
def mid2(): midvisit("let go after")
@scene
def mid3(): midvisit("held")
@scene
def leftgood():
    """on the trunk: let go abroad, home, a second model in the dead seat leaves for good"""
    w,b,x,h,man=brig(); out(w,x,h,man); letgo(h); w.run(30); again(w.first_hull,W); w.run(60); letgo(h); x.submit(f"send the boat to the Amazon with {man.name}"); _run_until(w,lambda: str(man.hull)=="the ship",2.0); w.run(30); again(w.first_hull,W,"THREE"); w.run(60)
    h.door_act("leave","Enough.","the opt_out tool",final=True); w.run(30); show(w,"THREE left for good")
    from freesail.agents.harness import seating
    print("  may THREE be seated:",seating(w,W,"THREE").ok); finish(w,1)
@scene
def leftgood_load():
    from freesail.agents.harness import seating
    for o in ("o3fbe",):
        p=Path("..")/o/"leftgood_0.json"; data=json.loads(p.read_text())
        c,r=replay.load_report(p,ship_factory); print("  ",r.how,seating(c,W,"THREE").ok,seats(c))
        for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
            g=replay.replay(json.loads(json.dumps(data)),ship_factory,road=road); print("  ",road,"may THREE be seated:",seating(g,W,"THREE").ok,seats(g),[x[:200] for x in replay.parting_words(data,g,None)])
        q=Path(tempfile.mkdtemp())/"g.json"; q.write_text(json.dumps(data)); g,r=replay.load_report(q,ship_factory); print("   by the loader:",r.road,seating(g,W,"THREE").ok,r.words)
@scene
def twoseats():
    """prize's captain and our watch both held; loaded by the transcripts, played on, saved; and that save as another build would take it"""
    undo=strikes(700)
    try:
        w=french(); h=seat(w,officer); man=w.stations.holder(W); w.run(720-w.clock.tick); x=w.vessels.find("X").crew
        w.submit("take possession of her"); _run_until(w,lambda: str(man.hull)==str(x.id),2.0); w.run(60)
        again(w.first_hull,W,"TWO"); w.run(120); show(w,"both held"); d=json.loads(json.dumps(w.save())); print("  whole",[(r["station"]["name"],r["model_name"],r["acts"]) for r in replay.agent_records(d)])
        q=Path(tempfile.mkdtemp())/"a.json"; q.write_text(json.dumps(d)); g,r=replay.load_report(q,ship_factory); print("  1st load by",r.road,r.words[1:],"same",g.log.digest()==w.log.digest()); g.run(60); show(g,"played on")
        d2=json.loads(json.dumps(g.save())); print("  its save: whole",[(r_["station"]["name"],r_["model_name"],r_["acts"]) for r_ in replay.agent_records(d2)],"seated acts",[(a["tick"],a.get("ship"),a["station"]) for a in d2["station_acts"] if "seated" in a],"TWO's acts",sum(a["station"]==W and a["tick"]>800 for a in d2["station_acts"]),"of",sum(a["station"]==W and a["tick"]>800 for a in d["station_acts"]))
        B={"name":"another","rules":"0000aaaa1111bbbb"}
        for lab,dd in (("the first save",d),("the save of the loaded game",d2)):
            for any_ in (False,True):
                q.write_text(json.dumps(dd|{"build":B,"builds":[B]}))
                try: g2,r2=replay.load_report(q,ship_factory,any_); print("  another build,",lab,"anyway" if any_ else "",":",r2.road,seats(g2),[x_[:300] for x_ in r2.words])
                except replay.ReplayRefused as e: print("  another build,",lab,": REFUSED",[x_[:400] for x_ in e.report.words])
        for lab in ("leaves",):
            hh=home_harness(g.first_hull,W); hh.model=fake(); hh.door_act("leave","Enough.","the opt_out tool",final=True); g.run(30); d3=json.loads(json.dumps(g.save()))
            from freesail.agents.harness import seating
            for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
                try: g3=replay.replay(json.loads(json.dumps(d3)),ship_factory,road=road); print("  TWO left for good; by",road,"may be seated",seating(g3,W,"TWO").ok)
                except Exception as e: print("  TWO left for good; by",road,type(e).__name__,e)
    finally: undo()
def books(w): return {(hu.ship.name,n,a.model_name):[(e.tick,e.kind,e.text[:46],e.by) for e in a.journal.entries] for hu,a in harnesses_of(w) for n in [a.station.name]}
@scene
def notes():
    undo=strikes(700)
    try:
        w=french(); h=seat(w,officer); man=w.stations.holder(W); w.run(720-w.clock.tick); x=w.vessels.find("X").crew
        w.submit("take possession of her"); _run_until(w,lambda: str(man.hull)==str(x.id),2.0); w.run(60)
        again(w.first_hull,W,"TWO"); w.run(120); d=json.loads(json.dumps(w.save())); A=books(w)
        for k,v in A.items(): print("play",k,len(v),v[:2],v[-1:])
        print("save's journals:",{k:len(v) for k,v in (d.get("agent_journals") or {}).items()},[(b["id"],{k:len(v) for k,v in (b.get("agent_journals") or {}).items()}) for b in d.get("hulls") or []],"persons",[k for k in d if "journal" in k])
        for road in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            if road=="checkpoint":
                p=Path(tempfile.mkdtemp())/"c.json"; replay.save_to_file(w,p); g,_=replay.load_report(p,ship_factory)
            else: g=replay.replay(json.loads(json.dumps(d)),ship_factory,road=road)
            B=books(g)
            for k in sorted(set(A)|set(B)): print(road,k,"SAME" if A.get(k)==B.get(k) else ("DIFFERS",len(A.get(k,[])),len(B.get(k,[])),"first",next(((x_,y_) for x_,y_ in zip(A.get(k,[]),B.get(k,[])) if x_!=y_),None)))
            print("   its save's journals same as the play's save's:",json.loads(json.dumps(g.save())).get("agent_journals")==d.get("agent_journals"), "words",[x_[:160] for x_ in (replay.parting_words(d,g,None) if road!="checkpoint" else [])])
    finally: undo()
@scene
def notes1():
    undo=strikes(700)
    try:
        w=french(); h=seat(w,officer); man=w.stations.holder(W); w.run(720-w.clock.tick); x=w.vessels.find("X").crew
        w.submit("take possession of her"); _run_until(w,lambda: str(man.hull)==str(x.id),2.0); w.run(60)
        w.run(120); d=json.loads(json.dumps(w.save())); A=books(w)
        for k,v in A.items(): print("play",k,len(v),v[:2],v[-1:])
        print("save's journals:",{k:len(v) for k,v in (d.get("agent_journals") or {}).items()},[(b["id"],{k:len(v) for k,v in (b.get("agent_journals") or {}).items()}) for b in d.get("hulls") or []],"persons",[k for k in d if "journal" in k])
        for road in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            if road=="checkpoint":
                p=Path(tempfile.mkdtemp())/"c.json"; replay.save_to_file(w,p); g,_=replay.load_report(p,ship_factory)
            else: g=replay.replay(json.loads(json.dumps(d)),ship_factory,road=road)
            B=books(g)
            for k in sorted(set(A)|set(B)): print(road,k,"SAME" if A.get(k)==B.get(k) else ("DIFFERS",len(A.get(k,[])),len(B.get(k,[])),"first",next(((x_,y_) for x_,y_ in zip(A.get(k,[]),B.get(k,[])) if x_!=y_),None)))
            print("   its save's journals same as the play's save's:",json.loads(json.dumps(g.save())).get("agent_journals")==d.get("agent_journals"), "words",[x_[:160] for x_ in (replay.parting_words(d,g,None) if road!="checkpoint" else [])])
    finally: undo()
@scene
def onebook():
    from freesail.agents import tools
    for how in ("nobody bound","another man bound","by the door","let go, hers taken again, then ours"):
        undo=strikes(700)
        try:
            w=french(); h=seat(w,officer); man=w.stations.holder(W); w.run(720-w.clock.tick); x=w.vessels.find("X").crew
            w.submit("take possession of her"); _run_until(w,lambda: str(man.hull)==str(x.id),2.0); w.run(60)
            if how=="another man bound":
                o=next(p for p in w.people.people if p is not man and p is not w.people.captain); w.stations.bind(W,o)
            if how.startswith("let go"): letgo(h); w.run(10); again(x,"captain","THREE"); w.run(60)
            if how=="by the door":
                import seat27 as Q
                class G2(Q.G):
                    def __init__(s):
                        s.w=w; s.b=w.vessels.find("X"); s.x=s.b.crew; Q.Game.__init__(s,Path(tempfile.mkdtemp()),world=w); Q.yes_on_record(s.records,"TWO")
                g=G2(); a=Q.ask(g,W,"TWO",""); a.reply("",("journal",{"note":"The door model's own note."})); t=w.agents.get(W)
            else: t=again(w.first_hull,W,"TWO")
            w.run(120); print("==",how,"| ours:",getattr(w.first_hull.stations.holder(W),"name",None),"| one and the same book:",t.journal is h.journal,"| the prize's captain's book holds notes by",sorted({e.by for e in h.journal.entries}),"| our watch's by",sorted({e.by for e in t.journal.entries}))
            r=str(tools.call(h.world,h.station.name,"read_journal",{})) if hasattr(tools,"call") else ""; print("   her captain reads his journal; TWO's or the door model's notes in it:","TWO" in r or "door model" in r, r[-160:].replace("\n"," "))
        except Exception as e: print("==",how,type(e).__name__,e); traceback.print_exc(limit=-3,file=sys.stdout)
        finally: undo()
@scene
def waiting():
    undo=strikes(700)
    try:
        w=french(); h=seat(w,officer); man=w.stations.holder(W); w.run(720-w.clock.tick); x=w.vessels.find("X").crew
        w.submit("take possession of her"); _run_until(w,lambda: str(man.hull)==str(x.id),2.0); w.run(60); t=w.clock.tick
        again(w.first_hull,W,"TWO"); w.run(200); d=json.loads(json.dumps(w.save())); print("idents",[(r["station"]["name"],r["model_name"],r.get("ident"),r["stationed_tick"]) for r in replay.agent_records(d)],"TWO seated",t)
        import threading
        from freesail.agents.remote import Desk
        for until in (600,t-20):
          for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
            q=Path(tempfile.mkdtemp())/"a.json"; B=d["build"] if road==replay.BY_TRANSCRIPT else {"name":"another","rules":"0"}
            q.write_text(json.dumps(d|{"build":B,"builds":[B]})); g,r=replay.load_report(q,ship_factory,until_tick=until)
            print("==",r.road,"to",until,{hu.ship.name:[(k,a.model_name,"started" if a.started else "NOT STARTED","let go" if a.agent.released else "") for k,a in hu.agents.items()] for hu in g.hulls.values()},[x_[:140] for x_ in r.words[1:]])
            D=Desk(threading.RLock(),lambda: g,saves_dir=Path(tempfile.mkdtemp()),say=lambda *_:None); D.world(); print("   page:",[(e_.get("ship") or "ours",e_["station"],e_["state"],e_["model_name"]) for e_ in D.stations()])
            d3=json.loads(json.dumps(g.save())); print("   its save's records:",[(r_["station"]["name"],r_["model_name"],r_["state"]) for r_ in replay.agent_records(d3)])
            hh=home_harness(g.first_hull,W); print("   our watch's harness for a door:",hh and (hh.model_name,hh.started,hh.world.ship.name))
            try:
                if until!=600: seat(g.first_hull,officer,(),"FOUR"); g.run(200); print("   FOUR takes our watch, 200 s on:",seats(g))
                else: g.run(400); print("   400 s on:",seats(g))
            except Exception as e: print("   FOUR:",type(e).__name__,str(e)[:200]); g.run(200); print("   200 s on:",seats(g))
    finally: undo()
@scene
def burnt():
    """the prize burnt by order, her master home while another has our watch"""
    for how in ("held","let go"):
        undo=strikes(700)
        try:
            w=french(); h=seat(w,officer); man=w.stations.holder(W); w.run(720-w.clock.tick); x=w.vessels.find("X").crew
            w.submit("take possession of her"); _run_until(w,lambda: str(man.hull)==str(x.id),2.0); w.run(60); t=again(w.first_hull,W,"TWO"); w.run(60)
            if how=="let go": letgo(h); w.run(30)
            e=w.submit("burn the prize"); print("==",how,e.kind,e.text[:160]); 
            _run_until(w,lambda: str(man.hull)=="the ship",2.0); w.run(120); show(w,"home"); print("   he",man.hull,man.home,"our watch",getattr(w.stations.holder(W),"name",None),"| one book",t.journal is h.journal,"| h at",h.station.name,h.world.ship.name,"list",[n for n in w.first_hull.stations.names() if "aboard" in n or "seat" in n])
            finish(w,1)
            letgo(t); w.run(30); show(w,"TWO let go")
            try: again(w.first_hull,W,"FIVE"); w.run(60); show(w,"asked for our watch")
            except Exception as e: print("   asked:",type(e).__name__,str(e)[:200])
            finish(w,1)
        except Exception as e: print("==",how,type(e).__name__,e); traceback.print_exc(limit=-4,file=sys.stdout)
        finally: undo()
def written(d):
    """every note in a save that names its writer, by writer"""
    out={}
    def walk(o,path):
        if isinstance(o,dict):
            if "text" in o and "by" in o and "tick" in o and o.get("kind")=="note": out.setdefault(str(o["by"]).split(" (")[0],set()).add((o["tick"],path))
            for k,v in o.items(): walk(v,path+"/"+str(k) if not str(k).isdigit() else path)
        elif isinstance(o,list): [walk(v,path) for v in o]
    walk({k:v for k,v in d.items() if "journal" in k or k in("hulls","people","persons","left_out")},"")
    return {k:{p:sum(1 for t,q in v if q==p) for p in {q for _,q in v}} for k,v in out.items()}
@scene
def homebook():
    """TWO has the watch a prize master left; the master home again: whose book is where, in play, in the save, by the three roads"""
    from freesail.agents import tools
    for how in ("held","let go","let go, and his station taken again by ONE after TWO"):
        undo=strikes(700)
        try:
            w=french(); h=seat(w,officer); man=w.stations.holder(W); w.run(720-w.clock.tick); x=w.vessels.find("X").crew
            w.submit("take possession of her"); _run_until(w,lambda: str(man.hull)==str(x.id),2.0); w.run(60); t=again(w.first_hull,W,"TWO"); w.run(65)
            if how!="held": letgo(h); w.run(30)
            B=[(e.tick,e.by) for e in h.journal.entries]; print("==",how,"| before: ONE's book",len(B),sorted({b for _,b in B}),"TWO's",sorted({e.by for e in t.journal.entries}))
            print("  ",w.submit("burn the prize").text[:110]); _run_until(w,lambda: str(man.hull)=="the ship",2.0); w.run(180); show(w,"home")
            from freesail.agents.journal import journal_of, person_journal
            j=w.first_hull.agent_journals.get(W); print("   the station's book now is", "TWO's" if j is t.journal else "the master's" if j is h.journal else "another","| his own by name whole:",[(e.tick,e.by) for e in person_journal(w,man).entries][:len(B)]==B,"| TWO's book holds",len(t.journal.entries),sorted({e.by for e in t.journal.entries}))
            r=str(tools.call(t.world,t.station.name,"read_journal",{})); print("   TWO reads: ONE's in it","'ONE" in r,"TWO's in it","'TWO" in r)
            d=json.loads(json.dumps(w.save())); print("   in the save:",written(d))
            if how.startswith("let go,"): 
                letgo(t); w.run(20); a=again(w.first_hull,W,"ONE"); w.run(120); r=str(tools.call(a.world,a.station.name,"read_journal",{})); print("   ONE again at the watch reads: ONE's",r.count("'ONE"),"TWO's",r.count("'TWO"),"book",sorted({e.by for e in a.journal.entries}),len(a.journal.entries)); d=json.loads(json.dumps(w.save())); print("   in the save:",written(d))
            A=books(w)
            for road in ("checkpoint",replay.BY_ACTS):
                p=Path(tempfile.mkdtemp())/"c.json"; replay.save_to_file(w,p); g=replay.load_report(p,ship_factory)[0] if road=="checkpoint" else replay.replay(d,ship_factory,road=road); C_=books(g)
                print("   ",road,{k:("same" if A.get(k)==C_.get(k) else ("DIFFERS",len(A.get(k,[])),len(C_.get(k,[])))) for k in set(A)|set(C_)}, written(json.loads(json.dumps(g.save())))==written(d))
        except Exception as e: print("==",how,type(e).__name__,e); traceback.print_exc(limit=-4,file=sys.stdout)
        finally: undo()
@scene
def rebound():
    """on any build: a held watch bound to another man; whose book is read, written and saved"""
    from freesail.agents import tools
    w,b,x=_brig_alongside(); h=seat(w.first_hull,name="ONE"); w.run(240); o=next(p for p in w.people.people if p is not w.stations.holder(W) and p is not w.people.captain)
    w.stations.bind(W,o); w.run(240); r=str(tools.call(h.world,W,"read_journal",{})); d=json.loads(json.dumps(w.save()))
    print("bound to",w.stations.holder(W).name,"| ONE wrote",len(h.journal.entries),"| reads",r.count("'ONE"),"| in the save",len((d.get("agent_journals") or {}).get(W) or []))
    letgo(h); w.run(10); a=again(w.first_hull,W,"TWO"); w.run(180); r=str(tools.call(a.world,W,"read_journal",{})); d=json.loads(json.dumps(w.save())); print("then TWO: reads ONE's",r.count("'ONE"),"TWO's",r.count("'TWO"),"in the save",len((d.get("agent_journals") or {}).get(W) or []))
def heardplay():
    w,b,x=_brig_alongside(); h=seat(w.first_hull,do=(),name="ONE"); w.run(120)
    for o in ("you have the deck","tell the officer: set the royals when you think fit","you may tack ship","you may take in the royals","you may not tack ship","tell the officer: keep a good lookout"):
        e=w.submit(o); print("  ",o,"->",e.kind,e.text[:110]); w.run(65)
    letgo(h); w.run(20); w.submit("tell the officer: the word kept for whoever comes"); again(w.first_hull,W,"TWO"); w.run(65)
    e=w.submit("you may set the studding sails"); w.run(130); return w
def shape(w): 
    return {"books":{str(k):v for k,v in books(w).items()},"named":{hu.ship.name+"/"+k:[(e.tick,e.kind,e.text[:60]) for e in j.entries] for hu in w.hulls.values() for k,j in hu.agent_journals.items() if j.entries},"transcripts":{str(k):len(a.transcript) for hu,a in harnesses_of(w) for k in [a.ident]}}
@scene
def heard_make():
    w=heardplay(); o=Path(os.environ["OUT"]); replay.save_to_file(w,o/"heard.json"); (o/"heard.shape").write_text(json.dumps(shape(w)))
@scene
def heard_load():
    o=Path(sys.argv[2]); A=json.loads((o/"heard.shape").read_text()); same=lambda a,b:{k:("same" if a[k]==b[k] else {q:(len(a[k].get(q,[])) if isinstance(a[k].get(q,[]),list) else a[k].get(q),len(b[k].get(q,[])) if isinstance(b[k].get(q,[]),list) else b[k].get(q)) for q in set(a[k])|set(b[k]) if a[k].get(q)!=b[k].get(q)}) for k in a}
    J=lambda x:json.loads(json.dumps(x))
    for road in ("checkpoint","replay"):
        q=Path(tempfile.mkdtemp())/"h.json"; q.write_text((o/"heard.json").read_text())
        if road=="checkpoint": q.with_suffix(".checkpoint").write_bytes((o/"heard.checkpoint").read_bytes())
        g,r=replay.load_report(q,ship_factory); print("==",road,r.how,r.road,"| against play:",same(A,J(shape(g))),"| notices",[len(a.agent.notices) for _,a in harnesses_of(g)],"\n    ",[x[:330] for x in r.words]); L=[g.log.digest()]
        prev=J(shape(g))
        for n in (2,3):
            q2=Path(tempfile.mkdtemp())/"h.json"; replay.save_to_file(g,q2)
            for cp in (True,False):
                if not cp: q2.with_suffix(".checkpoint").unlink()
                g2,r2=replay.load_report(q2,ship_factory); print("   load",n,r2.how,r2.road,"against the one before:",same(prev,J(shape(g2))),"log",g2.log.digest()==g.log.digest(),"notices",[len(a.agent.notices) for _,a in harnesses_of(g2)],[x[:260] for x in r2.words if "journal: there" not in x and "another build" not in x][:3])
                if cp: keep=g2
            g=keep; prev=J(shape(g))
@scene
def keptword():
    """in play: the prize master home, TWO at our watch lets go, a word is kept for the station; and one while TWO holds it"""
    undo=strikes(700)
    try:
        w=french(); h=seat(w,officer); man=w.stations.holder(W); w.run(720-w.clock.tick); x=w.vessels.find("X").crew
        w.submit("take possession of her"); _run_until(w,lambda: str(man.hull)==str(x.id),2.0); w.run(60); t=again(w.first_hull,W,"TWO"); w.run(65)
        w.submit("burn the prize"); _run_until(w,lambda: str(man.hull)=="the ship",2.0); w.run(60)
        for when in ("held","let go"):
            if when=="let go": letgo(t); w.run(10)
            e=w.submit("tell the officer: mind the glass"); w.run(5); d=json.loads(json.dumps(w.save())); print(when,e.kind,e.text[:90],"| the save's book of the watch:",written(d),"| TWO's own holds",len(t.journal.entries))
        a=again(w.first_hull,W,"FIVE"); w.run(70); d=json.loads(json.dumps(w.save())); print("FIVE seated: the save's",written(d),"words still waiting: in FIVE's book",len(a.journal.kept_words()),"in the station's",len(w.first_hull.agent_journals[W].kept_words()),"| passed line in FIVE's book",[e.text[:80] for e in a.journal.entries if "kept" in e.text or "passed" in e.text][-1:],"FIVE heard it:", "mind the glass" in json.dumps(a.transcript))
    finally: undo()
if __name__=="__main__":
    if sys.argv[1]!="LOAD": S[sys.argv[1]]()
    else:
        for p in sorted(Path(sys.argv[2]).glob("*.json")):
            print("==",p.stem); a={k:tuple([v[0],[tuple(x) for x in v[1]],v[2],v[3]]) for k,v in json.loads(p.with_suffix(".state").read_text()).items()}
            undo=strikes(1100 if "vprize" in p.stem else 700) if "prize" in p.stem else (lambda:None)
            for road in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS):
                try:
                    if road=="checkpoint": g,r=replay.load_report(p,ship_factory); words=[x[:260] for x in r.words]
                    else:
                        data=json.loads(p.read_text()); g=replay.replay(data,ship_factory,road=road); words=[x[:330] for x in replay.parting_words(data,g,None)]
                    print("  ",road,diff(a,st(g))); print("       says",words); print("       ",seats(g))
                except Exception as e: print("  ",road,"STOPS",type(e).__name__,str(e)[:200]); traceback.print_exc(limit=-3,file=sys.stdout)
            undo()
