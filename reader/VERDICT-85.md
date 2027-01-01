# Verdict 85: package 152's `a8f518dcb`, carried fault 504, read whole

**PASS.** No must.

Read on Python 3.11, three ways: the hash itself, its base, and my own join of it with today's trunk, which has the ninth merge (package 148's mend of 632 on the same road). The join is clean. Every model was a stand-in of mine or of the tests; no command-line agent program was started. OBSERVED is what I ran; READ is what I only read. The officer's reader plays the fight and the prize.

## The replay by the acts, hardest (OBSERVED)

A station the World itself stands down as it works a tick now has its last lines given there. I played each kind of stand-down, saved after it, and compared every ship's log, and the record of acts, by the transcript and by the acts:

| the stand-down | the trunk, by the acts | `a8f518dcb` and the join |
|---|---|---|
| a taken captain's (the prize master a model) | a save made after it parts by the transcript | as played, both roads |
| a taken ship's officer of the watch, two games (stood down at 1140 and at 2040, neither a bell) | two lines the other way about | as played |
| a director's budget of hours spent, ending on a bell; two stations in one second | parted at the hash's base; mended since on the trunk (632) | as played |
| the same, off a bell | as played | as played |
| the captain's order; the owner's word between two orders of one second; a leaving, and another after it | as played | as played |

- **The two mends of that road live together.** 632's hook and this one both act in the join; nothing is given twice, and the record of acts is whole. This commit cures 632's case by itself.
- **The play is unchanged:** the directors' seats give the same log digests on every tree.
- Broken seconds and `unseat` I left to their own tests, run on the join (below). Seats held again, a director's last words and a game replaced I neither played nor ran here.

## The taken model (OBSERVED)

Two games through the doors for each kind of door (the bridge, the API door, the runner's door), with two models and with one model in both ships.

- **It is told,** each time, at its next call: "The station is released: stood down by the handover: taken in the prize. The game is saved; nothing more is asked of you here." Any later call is answered with the same words. At the runner's door it is the door that is told, as at every stand-down there.
- **It may still leave:** the leaving is written as its own and is kept in every road, the prize master keeps her, and the model is asked again before it is next seated. Right too when the leaving is said after the save was opened, by each of the three roads.
- **The sentence is to the letter one the game has.** `stand_down("taken in the prize", by="the handover")` is on the trunk, for a prize master whose prize is retaken. No word to a model is new.

## Older saves (OBSERVED)

**Four saves of today's trunk with these stand-downs in them** (a struck ship's officer, the captain's order, a budget spent on a bell and off it), opened on the hash and on the join by the checkpoint, the journal, the transcript and the acts, and played on five minutes: as played, every one. The trunk itself opens the struck officer's wrongly by the acts.

**One of the trunk's made after possession**, with the taken model's station in neither its list nor its transcript:

- **By its checkpoint:** as it was saved.
- **By its journal:** both logs as played, where the trunk's own opening parts at the first second and says so. The taken seat is there, let go, with no line.
- **By the transcript:** it parts, as on the trunk, for it has nobody to seat.
- Played on and saved again, it goes as the trunk's does: right by the acts, parted by the transcript.

## What ran

On the join, slow in, four workers: `test_taken_captains_seat`, `test_seat_ends_on_a_bell`, `test_unseat_replays_by_acts`, `test_replies_placed`, `test_clock_fault`, `test_leaving_in_a_broken_second`: **250 passed**. No consent file is in the diff; one sentence of `docs/agents/Harness.md` is.

## Shoulds and edges

1. The game's list of stations has a new row the player may see: "captain, taken in the prize of Renard ... released". It is no word to a model. A door that asks for it is refused, as no station aboard.
2. The line says the station "may be taken again", and the prize master has it. The words are the trunk's.
3. A director's seat of hours or samples at the taken captain's station, where one model is in both ships: the seat is found by the station's name, so it would be counted on under the prize master (READ, not played; the trunk is the same).

## Not checked

A second possession of the same ship; the fight and the prize in play; a harbour session of a command-line agent at the taken station (the bridge is the same); Windows; the whole suite.

## The probes

Run from the tree read, each under a time limit; the first argument is the tree.

```python
# the taken model at each door; older saves (doors, make or open, and a folder)
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import json,pathlib,tempfile,io,threading,time
from test_mcp_server import Game,WEIGHTS
from test_replies_placed import first_action,call,lines
from freesail.agents import consent,mcp_server as M,harness as H,remote
from freesail.agents.agent import OPT_OUT_TOKEN
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
W1,W2="made-up-of-the-renard-8","made-up-of-the-cutter-9"; MODE=sys.argv[2]; OUT=pathlib.Path(sys.argv[3]); OUT.mkdir(parents=True,exist_ok=True)
L=lambda w:[(e.tick,e.kind,e.text) for e in w.log.all()]
def renard(w): return next(h for h in w.hulls.values() if getattr(h.ship,"name","")=="Renard")
def play(kind,same=False,end=1985):
    t=pathlib.Path(tempfile.mkdtemp()); A,B=W1,(W1 if same else W2)
    for m in {A,B}: consent.Record(m,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent")
    g=Game(t,first_action()); w=g.world; c1=GameClient("http://localhost:8000","captain",http=g.http,ship="Renard"); c2=GameClient("http://localhost:8000","officer",http=g.http); got=[]
    if kind=="mcp":
        b=M.Bridge(c1,A,wait=0.0,slice_s=0.05,tell_owner=lambda x:None); r=b.serve("state",{}); k=0
        while "== Part" in r[:12] and k<12: r=b.serve("state",{}); k+=1
        say=lambda n,a:got.append(b.serve(n,a))
    else: c1.station(A,kind); b=None; say=lambda n,a:got.append(json.dumps(c1.reply(Reply(calls=(call(n,**a),)))))
    c2.station(B,"api"); R=renard(w); hs,os_=R.agents["captain"],w.agents["officer of the watch"]; idle={"until":"a notable event"}; lent=False; fired=0; struck=False
    while w.clock.tick<2400 and not (R.agents.get("captain") is not hs and w.clock.tick>1870):
        w.tick(); t_=w.clock.tick; now=any(e.kind=="action.fired" and e.tick==t_ for e in w.log.tail(12)); fired+=now
        if hs.open_sample is not None and not hs.agent.released:
            if now and fired>=6 and not struck: [say("submit_order",{"text":"strike the colours"}) for _ in range(6 if b else 1) if not (got and "was not run" not in got[-1] and "trike" in got[-1])]; struck=True
            elif t_%7==0: say("stand_by",idle) if lent else say("hand_over",{"note":"Fight her by the book, Mr Webster."}); lent=True
        if t_%11==0 and os_.open_sample is not None: c2.reply(Reply(calls=(call("stand_by",**idle),)))
    return g,w,R,hs,os_,c1,b
def roads(w,R):
    d=json.loads(json.dumps(w.save())); o=[]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        c=replay.replay(json.loads(json.dumps(d)),ship_factory,road=r); q=renard(c); a,b=L(R),L(q); o.append((r,L(c)==L(w),a==b,"" if a==b else str(next(((x,y) for x,y in zip(a,b) if x!=y),(len(a),len(b))))[:260],q.state()==R.state(),{k:v.agent.released for k,v in q.agents.items()}=={k:v.agent.released for k,v in R.agents.items()}))
    return o
if MODE=="doors":
    for kind in (sys.argv[4:] or ("mcp","api","runner")):
        for same in (False,True):
            g,w,R,hs,os_,c1,b=play(kind,same); print("==",kind,"one model in both" if same else "two models","tick",w.clock.tick,{k:(h.model_name,h.agent.released) for k,h in R.agents.items()},"| her log:",[x[2] for x in L(R) if x[1]=="agent.stopped"])
            if b: told=[b.serve("stand_by",{"until":"eight bells"}).replace("\n"," ") for _ in range(3)]
            else: told=[json.dumps(c1.turns()) for _ in range(2)]
            print("   told:",[x[:230] if b else (json.loads(x).get("released"),json.loads(x).get("words")) for x in told]); w.run(30); print("   roads",roads(w,R))
            for how in ("opt_out",):
                try: r=b.serve("opt_out",{"reason":"Enough."}) if b else json.dumps(c1.reply(Reply(calls=(call("opt_out",reason="Enough."),))).get("words"))
                except Exception as e: r=repr(e)
                print("   it leaves:",r.replace("\n"," ")[:260]); w.run(90); print("   ",[x[2][:110] for x in L(R) if x[1]=="agent.opted_out"],"| she is the prize master's:",R.captain.seated,not R.agents["captain"].agent.released,"| roads",roads(w,R),flush=True)
elif MODE=="make":
    g,w,R,hs,os_,c1,b=play("api"); w.run(40); replay.save_to_file(w,OUT/"taken.json"); a=[L(w),L(R),{k:(h.model_name,h.agent.released) for k,h in R.agents.items()}]; w.run(600); json.dump([a,[L(w),L(R)]],open(OUT/"taken.log","w")); print("made",a[2])
else:
    a,on=json.load(open(OUT/"taken.log")); T2=lambda q:[tuple(x) for x in q]
    for road in ("checkpoint","journal",replay.BY_TRANSCRIPT,replay.BY_ACTS):
        t=pathlib.Path(tempfile.mkdtemp()); import shutil; shutil.copy(OUT/"taken.json",t/"taken.json")
        if road=="checkpoint": shutil.copy(OUT/"taken.checkpoint",t/"taken.checkpoint")
        try:
            if road in("checkpoint","journal"): w,rep=replay.load_report(t/"taken.json",ship_factory); how=rep.how+" "+rep.road; words=[x[:150] for x in rep.words if "another build" not in x]
            else: w=replay.replay(replay.load_file(t/"taken.json"),ship_factory,road=road); how,words="replay",[]
            R=renard(w); x=(L(w)==T2(a[0]),L(R)==T2(a[1])); d=next(((p,q) for p,q in zip(T2(a[1]),L(R)) if p!=q),None); print(road,how,"at the save: ours, hers",x,str(d)[:260] if d else "",{k:(h.model_name,h.agent.released) for k,h in R.agents.items()},"was",a[2],words,flush=True)
            w.run(60); print("     a minute on; then its own save:",roads(w,R),flush=True)
        except Exception as e: print(road,"RAISED",repr(e)[:300],flush=True)

# a leaving after the load, and the lists (the first lines of the probe above are its set-up)
g,w,R,hs,os_,c1,b=play("api"); w.run(30)
print("the lists: /api/agents",[{k:v for k,v in r.items() if k in("station","ship","holder","state","line","name","words")} for r in (g.http.get("/api/agents").json().get("stations") if isinstance(g.http.get("/api/agents").json(),dict) else g.http.get("/api/agents").json())][:6])
for q in ("the stations","who has the deck"): print("  at the prompt:",q,"->",w.submit(q).text[:200])
with w.as_hull(R): print("  aboard her, the stations:",w.submit("the stations").text[:260])
K="captain, taken in the prize"
for nm in (K,"captain"):
    try: r=GameClient("http://localhost:8000",nm,http=g.http,ship="Renard").station("made-up-of-the-renard-8","api"); print("  a door asks for",nm,"->",r.get("phase"),str(r.get("words"))[:140])
    except Exception as e: print("  a door asks for",nm,"REFUSED",str(e)[:230])
p=pathlib.Path(tempfile.mkdtemp())/"s.json"; replay.save_to_file(w,p)
for road in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS):
    c=replay.load_report(p,ship_factory)[0] if road=="checkpoint" else replay.replay(replay.load_file(p),ship_factory,road=road); q=renard(c); k=q.agents.get(K); print(road,"kept as",getattr(k,"_kept_as",None),list(q.agents))
    c.run(5); k.heard_after_release(Reply(calls=(call("opt_out",reason="Enough."),)),k.model_name); c.run(60); print("   left after the load:",[x[2][:60] for x in L(q) if x[1]=="agent.opted_out"],"she is the prize master's",q.captain.seated,"| asked again",H.seating(c,"officer of the watch","made-up-of-the-renard-8").ask_again,"| its save",roads(c,q),flush=True)
# a second possession: a model at her captain's station again is not to be had; the prize master's seat ends and is kept apart

# the other stand-downs
# the stand-downs the World, a person or an order makes; each game saved after it, by both replays, every ship's log and the director's
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import json,pathlib,tempfile
from test_replies_placed import first_action,call,lines,seat,officer,EVERY,Fake,answer
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import crews
def chk(w,nm,h):
    d=json.loads(json.dumps(w.save())); o=[]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try:
            c=replay.replay(json.loads(json.dumps(d)),ship_factory,road=r); df=[]
            for i,x in w.hulls.items():
                a,b=lines(x),lines(c.hulls[i]) if i in c.hulls else []
                if a!=b: df.append((i,str(next(((p,q) for p,q in zip(a,b) if p!=q),(len(a),len(b))))[:330]))
            o.append((r,"same" if not df else df,c.save().get("station_acts")==d.get("station_acts") if r==replay.BY_ACTS else ""))
        except Exception as e: o.append((r,"RAISED",repr(e)[:200]))
    print(nm,"| released",h.agent.released,h.agent.released_reason,h.agent.released_tick,"|",o,flush=True)
idle=lambda:Fake([call("stand_by",until="a notable event")],loop=True)
def go(nm,do,hers=True,at=(900,),end=1500,say=None):
    w=first_action(); R=crews.station_world(w,"Renard")[1] if hers else None; hull=R if hers else w; h=seat(hull,officer(EVERY,world=hull),"the fake officer"); f=idle()
    while w.clock.tick<end:
        w.tick(); t=w.clock.tick
        if t in at: do(w,R,h,t)
        if t%11==0 and not h.agent.released: answer([(h,f)])
    chk(w,nm,h)
def person(h,hull): 
    from freesail.world.movement import harness_of
    return next((p for p in hull.people.people if "officer of the watch" in str(getattr(p,"station","")) or getattr(p,"id","")==getattr(h.station,"person","")),None)
def killed(w,R,h,t):
    hull=h.world; q=next((p for p in hull.people.people if (harness_p(hull,p) is h)),None); print("   the officer's person",q and q.name)
    from freesail.combat.hits import hit_man
    s=next((s for s in hull.ship.extra["crew"].sailors if s.name==q.name or s.id==getattr(q,"sailor",None)),None) if q else None
    if s is not None:
        with w.as_hull(hull): hit_man(hull.ship,s,True,w.rng.stream("gunnery"),t)
    else: print("   no sailor")
def harness_p(hull,p):
    from freesail.world.movement import harness_of
    x=harness_of(hull if hasattr(hull,"people") else hull,p); return x[1] if x else None
def hit(w,R,h,t,kill=True):
    from freesail.combat.hits import hit_man
    hull=h.world; crew=hull.ship.extra["crew"]; p=next((p for p in hull.people.people if "officer" in (str(getattr(p,"post",""))+str(getattr(p,"rank",""))+str(getattr(p,"station",""))).lower() and harness_p(hull,p) is h),None) or next((p for p in hull.people.people if harness_p(hull,p) is h),None)
    s=next((s for s in crew.sailors if p and (s.name==p.name or s.id in (getattr(p,"sailor",None),getattr(p,"sailor_id",None),p.id))),None); print("   person",p and p.name,"sailor",s and s.id)
    if s:
        with w.as_hull(hull): hit_man(hull.ship,s,kill,w.rng.stream("gunnery"),t)
go("the captain's order",lambda w,R,h,t:w.submit("stand down the officer of the watch"),hers=False)
go("the owner's word between two lines of one second",lambda w,R,h,t:(w.submit("say all is well"),h.stand_down("the owner's word","the owner"),w.submit("say that will do")),hers=False)
go("leaves, then a leaving again",lambda w,R,h,t:h.leave("Enough.") if t==900 else h.heard_after_release(__import__("freesail.agents.model",fromlist=["Reply"]).Reply(calls=(call("opt_out",reason="Again."),)),h.model_name),hers=False,at=(900,960))

# saves of the trunk's with the other stand-downs (make, then open)
import shutil; MODE,OUT=sys.argv[2],pathlib.Path(sys.argv[3]); OUT.mkdir(parents=True,exist_ok=True)
AL=lambda w:{i:[(e.tick,e.kind,e.text) for e in h.log.all()] for i,h in w.hulls.items()}
def keep(w,n): replay.save_to_file(w,OUT/f"{n}.json"); a=AL(w); w.run(300); json.dump([a,AL(w)],open(OUT/f"{n}.log","w")); print("made",n,flush=True)
if MODE=="make":
    chk=lambda w,nm,h: keep(w,nm.replace(" ","-")[:28])
    go("struck officer",lambda w,R,h,t:R.submit("strike the colours"),at=(905,),end=1500)
    go("captains order",lambda w,R,h,t:w.submit("stand down the officer of the watch"),hers=False,end=1200)
    from test_mcp_server import Game; from test_kept_seat import read_whole
    from freesail.agents import consent,director as D,mcp_server as M; from freesail.agents.remote import GameClient
    m="made-up-model-of-the-watch-8"
    for off in (0,417):
        g=Game(pathlib.Path(tempfile.mkdtemp())); w=g.world; consent.Record(m,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent"); w.consent_records_dir=str(g.tmp/"consent"); w.scenario.director={"models":[m],"seats":2,"seats_in_voyage":4}; D.set_brief(w,"quiet-passage",source="the test")
        if off: g.driver.tick(off)
        w.world_order(f"seat: {m} as officer for 1 hours","the director"); b=M.Bridge(GameClient("http://localhost:8000","officer",http=g.http),m,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); read_whole(b,b.serve("state",{})); b.serve("stand_by",{"until":"eight bells"}); g.driver.tick(3700); keep(w,f"budget-{off}")
else:
    for f in sorted(OUT.glob("*.json")):
        a,on=[{k:[tuple(x) for x in v] for k,v in z.items()} for z in json.load(open(f.with_suffix(".log")))]; o=[]
        for road in ("checkpoint","journal",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(f,t/f.name)
            if road=="checkpoint": shutil.copy(f.with_suffix(".checkpoint"),t/(f.stem+".checkpoint"))
            try:
                if road in("checkpoint","journal"): w,rep=replay.load_report(t/f.name,ship_factory); how=rep.how+"/"+rep.road
                else: w=replay.replay(replay.load_file(f),ship_factory,road=road); how="replay"
                x=AL(w); s={i:x.get(i)==a[i] for i in a}; w.run(300); y=AL(w); o.append((road,how,all(s.values()),all(y.get(i)==on[i] for i in on)))
            except Exception as e: o.append((road,"RAISED",repr(e)[:160]))
        print(f.stem,o,flush=True)
```
