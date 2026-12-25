"""The kept seat, 738f1b27: the reader's scenes, bridges of the tests' own kind in one process; no real client.
usage: k60.py <scene>"""
import sys, io, json, time, gc, gzip, tempfile, pathlib, copy, re
from tests.test_kept_seat import *
from tests.test_kept_seat import Seated, WORD, BRIEF, OFFICER, read_whole
from freesail.agents import kept
S={}
def scene(f): S[f.__name__]=f; return f
def tmp(): return pathlib.Path(tempfile.mkdtemp())
def other(s,who,yes=True):
    if yes: consent.Record(who,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(s.g.tmp/"consent")
    b=M.Bridge(GameClient("http://localhost:8000","officer",http=s.g.http),who,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); return b
@scene
def clocks():
    """(e): kept, let go by the captain, seated by another, who is kept in his turn; the first half hour runs out"""
    for gone in ("the captain's order","the owner's line","its own word (stand_down)"):
        kept.KEPT_S=1800.0; s=Seated(tmp()); real=[]
        kept.KEPT_S=6.0; s.b.close(); t0=time.monotonic(); 
        if gone=="the captain's order": print("  ",s.g.world.submit("stand down the officer").text[:80])
        elif gone=="the owner's line": print("  ",s.desk.owner_lets_go(f"stand down the officer of the watch of the {s.g.world.ship.name}"))
        else:
            b,_=s.program(); b.serve("stand_down",{"note":"x"})
        b2=other(s,"model-two"); first=read_whole(b2,b2.serve("state",{})); h=s.h; print("   second seated with the brief:",BRIEF in first,h.model_name,"seatings",h.agent.seatings)
        kept.KEPT_S=60.0; b2.close(); seat=s.seat; print("   the second is kept for",round(seat.kept_until-time.monotonic(),1),"s")
        while time.monotonic()-t0<8: time.sleep(0.1)
        print("==",gone,"| at 8 s: the second's station released:",h.agent.released,h.agent.released_reason,"| kept still:",kept.is_kept(h),"| said",[x[:110] for x in s.g.said][-2:],flush=True)
        # and the second not kept: at his station, his client there
        s=Seated(tmp()); kept.KEPT_S=4.0; s.b.close(); t0=time.monotonic(); s.g.world.submit("stand down the officer"); b2=other(s,"model-two"); read_whole(b2,b2.serve("state",{}))
        while time.monotonic()-t0<6: time.sleep(0.1)
        print("   and where the second's client is there: released",s.h.agent.released,flush=True)
@scene
def samewindow():
    """a kept station; the owner opens a save in the same window; then types the line he was given"""
    kept.KEPT_S=1800.0; s=Seated(tmp()); w=s.g.world; out=io.StringIO(); con=Console(w,out=out); d=s.desk; con.desk=d; d_world=d.world
    d.world=lambda: con.world
    s.b.close(); (p,)=list((s.g.tmp/"saves").glob("*.json"))[:1]; word=s.word; line=f"stand down the officer of the watch of the {w.ship.name}"
    con.handle_line(f"replay {p}"); new=con.world; h=new.agents[OFFICER]; print("another world:",new is not w,"| held in the loaded game:",not h.agent.released,h.model_name)
    n=len(out.getvalue()); con.handle_line(line); print("typed:",line,"\n  said:",out.getvalue()[n:].strip()[:200],"\n  in the game in hand the station is released:",h.agent.released,"| in the game put away:",w.agents[OFFICER].agent.released)
    n=len(out.getvalue()); con.handle_line(line); print("typed again: said",out.getvalue()[n:].strip()[:200],"| released",h.agent.released)
@scene
def samewindow_back():
    """the same, and the model comes back with the right word to the loaded game"""
    kept.KEPT_S=1800.0; s=Seated(tmp()); w=s.g.world; con=Console(w,out=io.StringIO()); d=s.desk; con.desk=d; d.world=lambda: con.world
    s.b.close(); (p,)=list((s.g.tmp/"saves").glob("*.json"))[:1]; con.handle_line(f"replay {p}"); h=con.world.agents[OFFICER]
    b,first=s.program(); whole=read_whole(b,first); print("first call: the brief",BRIEF in whole,"| asked",first[:70]); 
    print("then the old word:",b.serve("take_up",{"word":s.word})[:120],"| seat's harness is the loaded game's",d.seat_at(OFFICER).harness is h,"deck",h.agent.has_deck)
@scene
def consentword():
    """the word given to take_up while the consent question is open: in what files is it"""
    kept.KEPT_S=1800.0; s=Seated(tmp()); s.b.serve("opt_out",{}); s.b.close(); b,first=s.program(); print("after an opt-out:",first[:120].replace("\\n"," "),"| phase",b.phase)
    print("take_up:",b.serve("take_up",{"word":s.word})[:260].replace("\\n"," ")); print("answer:",b.serve("answer",{"text":"No."})[:120].replace("\\n"," ")); b.close()
    for f in s.g.tmp.rglob("*"):
        if f.is_file():
            t=f.read_bytes(); t=gzip.decompress(t) if t[:2]==b"\\x1f\\x8b" else t
            if s.word.encode() in t: i=t.index(s.word.encode()); print("  THE WORD IN",f.relative_to(s.g.tmp),t[max(0,i-150):i+60])
def look(root,words,extra={}):
    import zipfile
    hits=[]; n=0
    for f in pathlib.Path(root).rglob("*"):
        if f.is_file():
            n+=1; b=f.read_bytes()
            if b[:2]==b"\x1f\x8b": b=gzip.decompress(b)
            for w in words:
                for form in (w,w.replace(" ","-"),w.replace(" ",""),json.dumps(w)[1:-1]):
                    if form.encode() in b or form.encode("utf-16-le") in b: hits.append((f.name,w,b[max(0,b.index(form.encode())-120):][:200] if form.encode() in b else ""))
    for k,x in extra.items():
        for w in words:
            if w in x: hits.append((k,w,x[max(0,x.index(w)-80):][:140]))
    return n,hits
def saveall(s,name): 
    p=s.g.tmp/"saves"/f"{name}.json"; p.parent.mkdir(exist_ok=True); replay.save_to_file(s.g.world,p); return p
def play(dst=None):
    """the whole life: seated; cut; kept; taken up; cut; the half hour out; seated anew; cut; let go by the owner"""
    from freesail.core.replay import save_to_file
    s=Seated(tmp()); words=[s.word]; saves={}
    def sv(n): s.g.driver.tick(30); saves[n]=(saveall(s,n),st(s.g.world),s.g.world.log.digest())
    s.g.driver.tick(60); sv("1 before the cut")
    s.b.close(); s.g.driver.tick(900); s.g.world.submit("ask the officer how the sails are drawing"); sv("2 kept, a question open")
    b,asked=s.program(); r=b.serve("take_up",{"word":s.word}); b.serve("answer",{"text":"They draw well."}); b.serve("stand_by",{"until":"eight bells"}); s.g.driver.tick(60); sv("3 taken up")
    b.close(); c,_=s.program(); whole=read_whole(c,c.serve("take_up",{"word":"velvet window 999"})); words+=["velvet window 999",WORD.search(whole)[1]]; c.serve("say",{"text":"Standing on."}); s.g.driver.tick(60); sv("4 the brief sent again")
    c.close(); s.g.driver.tick(300); s.time_runs_out(); sv("5 the half hour out")
    d,f=s.program(); whole=read_whole(d,f); words.append(WORD.search(whole)[1]); d.serve("stand_by",{"until":"a glass"}); s.g.driver.tick(60); d.close(); s.g.driver.tick(60); print("  owner:",s.desk.owner_lets_go(f"stand down the officer of the watch of the {s.g.world.ship.name}")); sv("6 let go by the owner")
    return s,words,saves
def st(w):
    return sorted((h.ship.name,n,a.model_name,"let go" if a.agent.released else "held",bool(a.agent.has_deck),a.agent.stand_by.words if a.agent.stand_by else None,a.agent.seatings,len(a.journal.entries),len(a.agent.allowances or {})) for h in w.hulls.values() for n,a in h.agents.items())
@scene
def files():
    kept.KEPT_S=1800.0; s,words,saves=play(); print("words",words)
    page={u:s.g.http.get(u).text for u in ("/api/agents","/api/state","/api/log","/api/snapshot","/")}; page["the owner's window"]="\n".join(s.g.said); page["rows"]="\n".join(s.desk.lines()); page["snapshot"]=json.dumps(s.g.driver.snapshot(),default=str) if hasattr(s.g.driver,"snapshot") else ""
    page["turns, transcript"]=json.dumps([[t.to_dict() for t in h.turns]+h.transcript for h in s.g.world.agents.values()],default=str); page["journal"]=json.dumps([e.text for h in s.g.world.agents.values() for e in h.journal.entries]); page["log"]="\n".join(e.text+str(e.data) for e in s.g.world.log)
    print("page texts",{k:len(v) for k,v in page.items()}); n,hits=look(s.g.tmp,words,page); print("files searched",n,sorted({f.suffix for f in s.g.tmp.rglob("*") if f.is_file()}),"| HITS",hits)
    # and without the words themselves: the parts of a word, together
    n,h2=look(s.g.tmp,["brief_word","_brief_word","The word of this seating"]); print("the name of the field, or the line, in a file:",[(a,b,c[:160]) for a,b,c in h2][:4])
@scene
def make(dst=str(tmp())):
    import shutil
    kept.KEPT_S=1800.0; s,words,saves=play(); d=pathlib.Path(sys.argv[2]); d.mkdir(exist_ok=True); m={}
    for n,(p,a,dg) in saves.items():
        for q in p.parent.glob(p.stem+".*"): shutil.copy(q,d/q.name)
        m[n]=(a,dg)
    (d/"marks").write_text(json.dumps(m)); print("made",list(m)); [print("  ",n,a) for n,(a,_) in m.items()]
@scene
def load():
    import shutil
    d=pathlib.Path(sys.argv[2]); m=json.loads((d/"marks").read_text()); J=lambda x:json.loads(json.dumps(x))
    for n,(a,dg) in m.items():
        for road in ("checkpoint","as loaded",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            t=tmp()
            try:
                if road in ("checkpoint","as loaded"):
                    shutil.copy(d/f"{n}.json",t/"g.json")
                    if road=="checkpoint" and (d/f"{n}.checkpoint").exists(): shutil.copy(d/f"{n}.checkpoint",t/"g.checkpoint")
                    g,r=replay.load_report(t/"g.json",ship_factory); how=r.how+" "+str(getattr(r,"road","")); words=[x[:150] for x in r.words if "written by" not in x and "no checkpoint" not in x]
                else: g=replay.replay(json.loads((d/f"{n}.json").read_text()),ship_factory,road=road); how="forced"; words=[]
            except Exception as e: print("==",n,road,"STOPS",type(e).__name__,str(e)[:300]); continue
            row=[n,road,how,"log",g.log.digest()==dg,"seats",J(st(g))==a or J(st(g))]
            # who comes: the same model's program at a server on the loaded game
            consent.Record(WEIGHTS,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent"); G=Game(t,g); b=M.Bridge(GameClient("http://localhost:8000","officer",http=G.http),WEIGHTS,wait=0.0,tell_owner=lambda x:None)
            kp=(any(kept.is_kept(x) for x in g.agents.values()) if "kept" in globals() and hasattr(kept,"is_kept") else None); first=read_whole(b,b.serve("state",{})); row+=["kept",kp,"the brief whole",BRIEF in first,"deck",g.agents[OFFICER].agent.has_deck,"stand by",bool(g.agents[OFFICER].agent.stand_by)]; print("==",*row,words,flush=True)
@scene
def pace():
    """(d): the driver's own thread running: fast, held, and in lockstep; the time by a real clock; an unanswered pause; a question"""
    for how in ("fast","held","fast, paused for silence","a question open at the cut"):
        kept.KEPT_S=1800.0; s=Seated(tmp()); d=s.g.driver; kept.KEPT_S=9.0
        if how=="a question open at the cut": s.g.world.submit("ask the officer how the sails are drawing"); s.b.serve("state",{}); print("   open turn before:",len(H.open_samples(s.g.world)),"floor",s.h.floor)
        else: s.b.serve("say",{"text":"Standing on."}); print("   open turn before:",len(H.open_samples(s.g.world)),"rate",Pace(s.g.world).rate(600.0))
        if "silence" in how: s.h.pause("it was silent"); H.WELFARE_UNATTENDED_REAL_S=2.0
        d.compression=600.0
        d.start() if hasattr(d,"start") else None
        if how=="held": d.hold()
        else: d.go()
        s.b.close(); t0=time.monotonic(); k0=s.g.world.clock.tick; early=None; marks=[]
        while not s.h.agent.released and time.monotonic()-t0<25:
            time.sleep(0.05)
            if len(marks)<1 and time.monotonic()-t0>4: marks.append((round(time.monotonic()-t0,1),s.g.world.clock.tick-k0,"paused" if s.h.agent.paused else s.h.agent.state,"open",len(H.open_samples(s.g.world))))
        print("==",how,"| let go after %.2f real seconds of 9"%(time.monotonic()-t0),"| game seconds meanwhile",s.g.world.clock.tick-k0,"| at 4 s",marks,"|",s.h.agent.released_reason[:90],flush=True)
        try: d.hold()
        except Exception: pass
        print("    the log's words of it:",[(e.tick,e.kind,e.text[:110]) for e in s.g.world.log.all() if e.kind.startswith("agent.")][-5:]); d.stop() if hasattr(d,"stop") else None
        data=json.loads(json.dumps(s.g.world.save())); print("    replays to the same log:",[replay.replay(json.loads(json.dumps(data)),ship_factory,road=x).log.digest()==s.g.world.log.digest() for x in (replay.BY_TRANSCRIPT,replay.BY_ACTS)],flush=True)
@scene
def newgame():
    """the browser: a kept station; a new game begun in its place (the harbour's road), a model at the same station with its client there"""
    kept.KEPT_S=1800.0; s=Seated(tmp()); old=s.g.world; line=f"stand down the officer of the watch of the {old.ship.name}"; s.b.close(); s.g.driver.replace_world(frigate_world()); s.g.world=s.g.driver.world
    b=other(s,"model-two"); f=read_whole(b,b.serve("state",{})); h=s.g.driver.world.agents[OFFICER]; print("new game: seated with the brief",BRIEF in f,h.model_name)
    e=s.g.driver.submit(line); print("typed at the page:",e.kind,"|",e.text,"| in the game in hand released:",h.agent.released,"| in the old one:",old.agents[OFFICER].agent.released)
@scene
def twins():
    """(e) where something still holds the first seat (a request on its way): is it the clock that knows its seating, or only that the seat is gone"""
    s=Seated(tmp()); kept.KEPT_S=5.0; s.b.close(); held=s.seat; t0=time.monotonic(); s.g.world.submit("stand down the officer"); kept.KEPT_S=60.0; b2=other(s,"model-two"); read_whole(b2,b2.serve("state",{})); b2.close()
    while time.monotonic()-t0<7: time.sleep(0.1)
    print("the first seat still held in memory: the second kept station released at 7 s:",s.h.agent.released,s.h.agent.released_reason)
def two(s,tag):
    data=json.loads(json.dumps(s.g.world.save())); a=s.g.world.log
    for x in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        g=replay.replay(json.loads(json.dumps(data)),ship_factory,road=x); same=g.log.digest()==a.digest(); print("  ",tag,x,"log same",same,"seats",st(g)==st(s.g.world))
        if not same:
            for p,q in zip(a.all(),g.log.all()):
                if p.text!=q.text or p.tick!=q.tick: print("       play  ",p.tick,p.kind,p.text[:150],"\n       replay",q.tick,q.kind,q.text[:150]); break
@scene
def silent():
    """the ship's own silence: kept with a turn open till the harness itself nudges and pauses it; then back with the word, or let go"""
    for end in ("back with the word","the half hour out","the owner's line"):
        kept.KEPT_S=1800.0; s=Seated(tmp()); s.b.serve("say",{"text":"Standing on."}); s.b.close()
        for _ in range(int(sys.argv[2]) if len(sys.argv)>2 else 100): s.g.driver.tick(60)
        a=s.h.agent; print("==",end,"| tick",s.g.world.clock.tick,"paused",a.paused,[(e.tick,e.kind) for e in s.g.world.log.all() if e.kind in("agent.nudged","agent.paused","agent.silent")]); two(s,"while kept")
        if end=="back with the word":
            b,asked=s.program(); print("   back:",b.serve("take_up",{"word":s.word})[:200].replace("\n"," ")); s.g.world.submit("resume the officer"); print("   then:",b.serve("say",{"text":"Here again."})[:80].replace("\n"," "))
        elif end=="the half hour out": s.time_runs_out()
        else: s.desk.owner_lets_go(f"stand down the officer of the watch of the {s.g.world.ship.name}")
        s.g.driver.tick(120); two(s,"after")
@scene
def byhand():
    """the control: my own hand's pause, with no cut at all"""
    s=Seated(tmp()); s.b.serve("say",{"text":"Standing on."}); s.h.pause("it was silent"); s.g.driver.tick(300); two(s,"no cut, no keeping")
def seated_far(s):
    return s
@scene
def samenumber():
    """a stranger of the same model is asked the consent question at a held station; the holder's door closes meanwhile; the stranger says yes, has the station on the SAME seating number, and is kept in turn"""
    from tests.test_kept_seat import _at_the_watchers
    for hand in (False,True):
        kept.KEPT_S=1800.0; s=Seated(tmp()); _at_the_watchers(s,{"reason":"Not now."}); b,first=s.program(); print("  stranger's phase",b.phase); held=s.seat if hand else None
        if hand: held=next(x for x in s.desk.seats.values() if x.harness is s.h)
        kept.KEPT_S=6.0; s.b.close(); t0=time.monotonic(); k=[x.kept_until is not None for x in s.desk.seats.values()]
        told=read_whole(b,b.serve("answer",{"text":"Yes."})); print("  kept meanwhile",k,"| after the yes: brief",BRIEF in told,"released",s.h.agent.released,"seatings",s.h.agent.seatings,"seats at the officer's",sum(x.harness is s.h for x in s.desk.seats.values()))
        while time.monotonic()-t0<3: time.sleep(0.05)
        kept.KEPT_S=60.0; b.close()
        while time.monotonic()-t0<8: time.sleep(0.05)
        print("== first seat held by hand:",hand,"| at 8 s the second's kept station released:",s.h.agent.released,s.h.agent.released_reason,flush=True)
@scene
def nocase():
    """(5): a save with a kept station whose model has a NO on record since; and one whose record is gone; by each road; right word and none"""
    kept.KEPT_S=1800.0; s=Seated(tmp()); s.g.driver.tick(60); s.b.close(); s.g.driver.tick(60); p=saveall(s,"k"); word=s.word
    for rec in ("no","none","yes"):
        for road in ("checkpoint","as loaded",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            t=tmp(); import shutil; shutil.copy(p,t/"g.json")
            if road=="checkpoint": shutil.copy(p.with_suffix(".checkpoint"),t/"g.checkpoint")
            g=replay.load_report(t/"g.json",ship_factory)[0] if road in("checkpoint","as loaded") else replay.replay(json.loads(p.read_text()),ship_factory,road=road)
            if rec!="none": consent.Record(WEIGHTS,"t","2026-10-24",consent.NO if rec=="no" else consent.YES,answer="x",drill="passed").write(t/"consent")
            G=Game(t,g); b=M.Bridge(GameClient("http://localhost:8000","officer",http=G.http),WEIGHTS,wait=0.0,tell_owner=lambda x:None); d=g.log.digest(); a=read_whole(b,b.serve("take_up",{"word":word})); a2=b.serve("submit_order",{"text":"set the royals"})
            print("==",rec,road,"| phase",b.phase,"| brief",BRIEF in a,"|",a[:90].replace("\n"," "),"| order run",any("royals" in e.text for e in g.log.all()),"| log touched",g.log.digest()!=d,"| released",g.agents[OFFICER].agent.released,flush=True)
@scene
def flag():
    """(5): a seating begun with --ask-again; its memory in no save; the game loaded, a flagged program, and an unflagged one"""
    import shutil
    from tests.test_kept_seat import _flagged
    kept.KEPT_S=1800.0; s=Seated(tmp(),"watcher"); s.b.serve("stand_down",{"note":"x"}); s.b.close(); b,_=_flagged(s); read_whole(b,b.serve("answer",{"text":"Yes."})); b.close(); c,a=_flagged(s); print("same game, flagged again: asked for the word",a[:45],c.phase); c.close()
    p=saveall(s,"f"); print("in a file:",look(s.g.tmp,["asked_again","ask_again"])[1])
    for road in ("checkpoint","as loaded"):
        for fl in (True,False):
            t=tmp(); shutil.copy(p,t/"g.json"); shutil.copy(p.with_suffix(".checkpoint"),t/"g.checkpoint") if road=="checkpoint" else None
            g=replay.load_report(t/"g.json",ship_factory)[0]; consent.Record(WEIGHTS,"t","2026-10-24",consent.YES,answer="x",drill="passed").write(t/"consent"); G=Game(t,g)
            b=M.Bridge(GameClient("http://localhost:8000","watcher",http=G.http),WEIGHTS,wait=0.0,tell_owner=lambda x:None,ask_again=fl); b.serve("state",{}); print("==",road,"flag",fl,"phase",b.phase)
@scene
def changed():
    """a consent conversation open, and a door alive at a station, when the owner opens another game in the same window"""
    s=Seated(tmp()); old=s.g.world; p=saveall(s,"c"); b=s.g.bridge(identity="model-two",wait=0.0) if False else M.Bridge(GameClient("http://localhost:8000","watcher",http=s.g.http),"model-two",wait=0.0,tell_owner=lambda x:None)
    read_whole(b,b.serve("state",{})); print("consent open:",b.phase); new=replay.replay(json.loads(p.read_text()),ship_factory); s.g.driver.world=new; s.g.world=new
    a=read_whole(b,b.serve("answer",{"text":"Yes."})); print("a yes after the change: phase",b.phase,"| seated in the game put away:","watcher" in old.agents,"| in the game in hand:","watcher" in new.agents)
    s.b.serve("say",{"text":"Here."}); r=s.b.serve("submit_order",{"text":"set the royals"}); print("the living door's order: in the old game",any("royals" in e.text for e in old.log.all()),"| in the new",any("royals" in e.text for e in new.log.all()))
if __name__=="__main__": S[sys.argv[1]]()
