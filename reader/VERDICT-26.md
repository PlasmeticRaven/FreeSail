# The reader's twenty-sixth verdict: the sleeper woken (carried fault 314, ca08150a)

Read on Python 3.11.18 at two tips. The whole was read and played at 87dfbf87 (stage d99a00f7, tree f8db8e28), beside 1aa389dc and the trunk 7afeecb5. The two commits above it, 7b73af9c and 896f9194, were read and played on the stage 33a2b383 (tree f293c1b4). A line marked **[tip]** was seen at 896f9194. OBSERVED unless I say READ or INFERRED. Every model was a stand-in, and no agent program was started.

**Brought up to ca08150a**, one commit above 896f9194: four lines in `freesail/core/extra_stores.py` and nothing else. **The row is true:** the mark is there while the order is carried out and gone after it, for two orders obeyed and two refused. On ca08150a itself: `tests/test_extra_stores.py`, 15 passed; `tests/test_stays_below.py`, 48 passed. What follows holds unchanged.

**PASS WITH FINDINGS: no must, three shoulds, four mays.** My three musts and my should of the last reading are closed, each by the scene that found it.

## 0. The two questions on the last commit

**Does `_before_314` keep the older rule for exactly the ticks an older save played?** For waking, yes. In those ticks:

- every waking takes the sleeper back where they turned in from (`wake`);
- a call does not rouse a player (`roused`);
- no order is given from the cot (`heard_order`).

From the next tick the new rule holds, and a later save replays both. Two things to know:

- **One thing is not kept to those ticks: the captain nobody plays, who comes on deck unasked** (S2).
- **The tick of the save itself counts as older**, and it must, since orders were given in it. So the first order after opening an older save, before the clock runs, goes by the old rule. *[tip]* A captain who had said "go below", then "sleep": "set the jib" is refused from the cabin at once, and obeyed one second later. A replay does the same.

**Does any changed test give up what it protected?** No.

- `test_friend_and_foe_136`: "asleep" and "sent for at the hail" became "not called, and on the quarterdeck", since the private signal has woken the captain first. A sleeper gone below first is added. That one who is only *below* is sent for at the hail is still asked (the kept "below" cases). What nothing there asks now is a sleeper sent for *at the hail*, which can no longer happen in that scene; the sending for a sleeper is asked in `test_stays_below`. The chosen tests: 20 passed *[tip]*.
- `test_stays_below`: each changed test is the old one, asked twice, slept from the deck and from the cabin. 48 passed *[tip]*.

## 1. My musts of the last reading

| | the scene | now |
|---|---|---|
| M1 | the player asleep, turned in from the deck; an urgent line; ten minutes on, "wear ship" (frigate and schooner) | awake at once, "You wake, on the quarterdeck.", and the order is accepted |
| M1 | a person at the officer's seat asleep; an urgent line | awake and on the quarterdeck |
| M2 | a model officer that woke rested, came up and stands by for four hours; saved and opened by the transcript and by the acts, played on 20 minutes | not woken again; the same game by both |
| M3 | a trunk save, the player's sleep and then "wear ship" and "steer west", with no checkpoint | both carried out; nobody left in the cabin |
| M3 | a trunk save, a model captain that woke rested and ordered the jib and the course | both carried out; it is on the quarterdeck |
| M3 | the owner's save at tick 138464 | Mr Pearce on the quarterdeck; the log's digest is the trunk's own (5d4d6f646cb8) |
| | the owner's save at tick 120942 | the trunk's digest (4a118d2db7e6) |
| S1 | "done with the writing", said to a small vessel's captain in the cabin | heard |

I did not run the owner's third save (tick 80824).

## 2. `wakes_below_from`

"By the roads" means by checkpoint, by the acts and by the transcript, then played on 30 minutes.

- **A save of the stage: the same game by every road.** Seven games, three moments of each, 21 saves. Further: the player's order obeyed from the cot and a second sleep; a person at the officer's seat asleep, awake below and rested; a consort's captain left below, before and after coming up. All the same, and all went on as played.
- **A trunk save: the same where people sleep and wake.** The player's sleep, and four games of models asleep, called and rested, are the same by the three roads. A captain below for a letter or for noon is not: the fault itself was in those games. There an order that was refused in play ("You are in the cabin", after "You are on the quarterdeck already") is carried out by the replay. The load says that its replay parted.
- **A save of 1aa389dc: the same by its checkpoint, not by the replays.** See May 1.
- **A model that woke rested is not woken again by the load**, saved at the second it woke and one and two seconds after.

## 3. The rule taken out, in copies (`tests/test_stays_below.py`, 35 tests)

| taken out | |
|---|---|
| the mark not read by a replay | caught, 3 fail |
| the mark not read by the checkpoint | caught, 1 fails |
| the mark not written in the save | caught, 6 fail |
| the mark written as nought | caught, 2 fail |
| `wake` does not ask it | caught, 3 fail |
| `roused` does not ask it | caught, 1 fails |
| the mark read one tick late | not caught; one second's difference |
| what is left due stays after a load | caught |
| the needs at turning in not kept | caught, 2 fail |
| the order from the cot refused | caught |
| an urgent line does not rouse | caught |
| `report.called` not named in `roused` | not caught, and harmless: that kind is loud already |
| the room of the one who wrote told as "below" | caught |
| a captain's station taken again, still comes up | caught |
| the same, for a station started and not taken again | not caught |
| **a person at the officer's seat not roused** | **not caught** |
| **a replay takes every waking for a call** (`acts.py:412`) | **not caught** |
| **a model's own word not marked as no call** (`harness.py:4892`) | **not caught** |

So the mark's three places (the save, the load by replay, the load by checkpoint) each have a test that tells.

**In copies of the tip** (48 tests):

| taken out | |
|---|---|
| in older ticks, an order from the cot obeyed | caught, 2 fail |
| the surgeon's bar | caught |
| the prisoner's bar | caught |
| the bar for one not aboard | not caught; one ashore is left there without it, for the shore is not "below" |
| in older ticks, a call takes the sleeper to the quarterdeck | **not caught**, see S3 |
| one whose wound is dressed is held all the same | caught |

## SHOULD

**S1. A captain nobody plays any more comes on deck asleep.** *[tip]* A consort's model captain turned in at twenty hours awake and was stood down. At the change of the watch: "Mr Bradley came on deck." The captain is on the quarterdeck and asleep, and was still so ten minutes later when I stopped looking. A sleeper is long asleep, so a model that leaves then is a common case. `movement.comes_up_by_himself` asks only whether the captain's place is below. I found no harm beyond the place and the line, for the rules command the ship wherever its captain is. The surgeon's hands are not asked either (READ), though your ruling keeps the wounded there when called. A captain with a grave wound did come up from the cockpit, but was dressed by the time I looked. *Least mend:* when it falls due, not while asleep and not while with the surgeon; wait for the next watch.

**S2. The same coming on deck is played into older games.** *[tip]* A trunk save: a consort's model captain went below and was stood down; five hours were played. In play the captain stayed in the cabin until the day's work was done, tick 9000. Replayed by the transcript, the log has "Mr Bradley came on deck." at tick 7200, which the game never had. The older rule's mark is not asked here. By the acts I saw no such line, and by the checkpoint the played ticks are not played again. *Least mend:* `comes_up_by_himself` does nothing in ticks before `wakes_below_from`.

**S3. Four plants change what the game does and have no test**: three at 87dfbf87, to which the last commits add none, and one at the tip. The one at the tip: a trunk save whose model officer went below first, slept and was called. The officer wakes in the gunroom, and the tip replays it so by both roads, the same log *[tip]*; the code is right, and only a test is wanting. The seated person is the easy one: the urgent-line test asked again with `seat_player`. The other two were in my last reading's table. The scene is a model asleep below that speaks its own word (`door_act("speak", ...)`): it wakes in the gunroom, but loaded by its acts, under either plant, it is on the quarterdeck and the game parts later. Without the plants it is the same by every road.

Against the trunk: S1 and S2 come with this change, which first brings that captain up. S3 is tests alone. None is grave.

## MAY

1. **A save of 1aa389dc without its checkpoint is read as an older one.** It has no mark, so whoever woke below is on the quarterdeck by both replays, and the player's later log parts. Only trial branches carry that build.
2. A letter in any older save now makes its load say "another game's from the same beginning", because the line gained ", in the cabin". For a frigate it was the only difference I saw.
3. A test for a station started, and not only taken again, while its captain is due on deck.
4. One in the surgeon's hands who is called wakes in the cockpit, and "wear ship" is refused with "go on deck to give the helm an order" *[tip]*. That is as you ruled; the words send a wounded captain up.

What I had written here as a should at 87dfbf87 (go below, sleep, an alarm, the next order refused) is mended: carried to the quarterdeck, and "wear ship" accepted *[tip]*.

## Not checked

The owner's own case and the moved truth 7-897 (the play's reader has them); the owner's save at tick 80824; a whole suite; Windows; a captive or a visitor asleep in another ship. No consent file is touched. `tests/test_stays_below.py` whole: 35 passed at 87dfbf87, 48 at the tip. Seen again at the tip: the first two scenes of the table, both of M3's, a trunk save's sleeping player by three roads, tick 138464, and a night slept twice by three roads. The rest of section 2 was not run again; the two commits touch only `needs.py`.

## The probes

```python
# ---- p20.py
import os,sys; R=os.environ["TREE"]; sys.path.insert(0,R)
from datetime import datetime
from freesail.api.session import make_world, ship_factory
from freesail.core import replay
from freesail.core.world import Scenario
from tests.test_knowledge import OFF_THE_LIZARD
def at_sea(ship,hour=10,minute=0,**k):
    w=make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,10,hour,minute),wind_from_deg=225.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,ship_heading_deg=250.0,position=OFF_THE_LIZARD,chart="channel-west",glass=True,**k)); w.run(60); return w
def say(w,t): e=w.submit(t); return f"[{w.clock.stamp()}] {t} -> {e.kind}: {e.text[:170]}"
def tail(w,n): return [(e.kind,e.text[:140]) for e in list(w.log)[n:]]
if __name__=="__main__":
    print("### noon, captain below, wants to come up")
    w=at_sea("topsail-schooner",11,30); print(say(w,"go below")); w.run(1200); c=w.people.captain
    print("task",c.task,"where",c.where,c.place); 
    for t in ("go on deck","come on deck","set the jib","helm a-lee"): print("  ",say(w,t))
    n=0
    while c.occupied and n<20000: w.run(60); n+=60
    print("  free after",n,"s more; where",c.where,say(w,"go on deck"))
    print("### noon on deck, then go below in the work"); w=at_sea("topsail-schooner",11,30); w.run(2400); c=w.people.captain; print(c.task,c.where,say(w,"go below"),say(w,"set the jib"))
    print("### lunar/time sight below")
    w=at_sea("topsail-schooner",9,0); print(say(w,"go below")); 
    for t in ("take a time sight","observe the sun for the time","take a lunar"): print("  ",say(w,t))
    c=w.people.captain; w.run(120); print(c.task,c.where,say(w,"go on deck")); n=0
    while c.occupied and n<20000: w.run(60); n+=60
    print("  free after",n,"s")
    print("### asleep, urgent line"); w=at_sea("topsail-schooner",22,0); c=w.people.captain
    print(say(w,"sleep"),c.where); c.needs and print("awake_h",c.needs.awake_h); w.run(600); m=len(w.log); w.record("urgent" if False else __import__("freesail.core.events",fromlist=["Severity"]).Severity.URGENT,"test.urgent","Breakers ahead!"); w.run(2); print("asleep:",c.needs.asleep,"where",c.where,tail(w,m)); print(say(w,"helm a-lee"),"|",c.where); print(say(w,"come on deck"))
    print("### asleep, own order"); w=at_sea("topsail-schooner",22,0); c=w.people.captain; print(say(w,"sleep")); w.run(600); print(say(w,"wear ship"),c.where)
# ---- sv20.py
from p20 import *
from freesail.core.events import Severity
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply,tools
from freesail.agents.agent import captain,officer
import pathlib,shutil,json,io,contextlib
SL=[reply("",call("stand_by",until="asleep below until called"))]
def seat(w,mk,script,awake=20.0,inb=("notable","urgent")):
    H=Harness(w,mk(SamplingPolicy.in_lockstep(600,*inb),world=w),Fake(script),save=lambda *a:None); H.model_name,H.door="the fake","runner"; p=w.stations.holder(H.station.name)
    if awake: w.needs.take_in_hand(p); p.needs.awake_h=awake
    H.start(); w.run(3); return H,p
o=lambda t:reply("",call("submit_order",text=t))
def s_player_sleep(sv):
    w=at_sea("topsail-schooner",20,0); w.run(3600*0+60); c=w.people.captain; w.needs.take_in_hand(c); w.run(3600*3); w.submit("sleep"); w.run(300); sv(w,"asleep"); w.submit("how am i"); w.run(60); sv(w,"woken by order"); w.submit("come on deck"); w.run(60); w.submit("sleep"); w.run(4*3600); sv(w,"rested")
def s_writing(sv):
    w=at_sea("topsail-schooner",10,0); w.submit("write a letter to Mr Hale: all is well"); w.run(60); sv(w,"writing"); w.run(900); sv(w,"written"); w.run(3600*2); sv(w,"after noon")
def s_below_noon(sv):
    w=at_sea("cutter",11,30); w.submit("go below"); w.run(1200); sv(w,"at the sight"); w.run(1500); sv(w,"at the day's work"); w.run(3600); sv(w,"done")
def mk(ship,who,h):
    def f(sv):
        w=at_sea(ship,h,0); w.run(3*3600); H,p=seat(w,who,SL+["Aye.",""]*400,awake=0); w.run(300); sv(w,"asleep" if p.needs.asleep else "NOT asleep"); 
        w.submit("tell the officer the wind is backing") if who is officer else w.record(Severity.URGENT,"test.x","x") if False else w.submit("say to the captain the wind is backing")
        w.run(3); sv(w,"just called "+p.where); w.run(900); sv(w,"later")
    return f
def rested(sv):
    w=at_sea("frigate-36",16,0); w.run(2*3600); H,p=seat(w,officer,SL+[reply("",call("stand_by",until="a glass"))]*400,awake=0); w.run(300); sv(w,"asleep" if p.needs.asleep else "NOT"); n=0
    while p.needs.asleep and n<9*3600: w.run(60); n+=60
    w.run(30); sv(w,"rested "+p.where); w.run(1800); sv(w,"half an hour on")
SC={"player sleeps":s_player_sleep,"writing":s_writing,"below at noon":s_below_noon,"officer frigate called":mk("frigate-36",officer,16),"captain frigate called":mk("frigate-36",captain,16),"captain schooner called":mk("topsail-schooner",captain,16),"officer rested":rested}
W=lambda w:sorted((p.name,p.where,p.place,p.task,(p.needs.asleep if p.needs else "")) for p in w.people.people)
if __name__=="__main__":
    mode,pre=sys.argv[1:3]
    for i,(k,f) in enumerate(SC.items()):
        j=[0]
        def sv(w,lab):
            p=pathlib.Path(f"{pre}-{i}-{j[0]}.json"); j[0]+=1
            if mode=="make": replay.save_to_file(w,p); json.dump([lab,w.log.digest(),W(w)],open(str(p)+".truth","w"))
        if mode=="make":
            try: f(sv)
            except Exception as e: print("MAKE",k,type(e).__name__,str(e)[:200])
        else:
            for p in sorted(pathlib.Path(pre).parent.glob(pathlib.Path(pre).name+f"-{i}-?.json")):
                lab,dig,truth=json.load(open(str(p)+".truth")); truth=[tuple(x) for x in truth]; res={}; data=json.load(open(p))
                for road in ("checkpoint","acts","transcript"):
                    try:
                        with contextlib.redirect_stdout(io.StringIO()):
                            if road=="checkpoint": w,r=replay.load_report(p,ship_factory)
                            else: w=replay.replay(data,ship_factory,road=replay.BY_ACTS if road=="acts" else replay.BY_TRANSCRIPT)
                        d=[(x,y) for x,y in zip(truth,W(w)) if x!=y]; d0=w.log.digest(); w.run(1800); res[road]=(d0==dig,d[:2],w.log.digest()[:8],[x for x in W(w)])
                    except Exception as e: res[road]=(type(e).__name__,str(e)[:230],None,None)
                ends={v[2] for v in res.values()}; print(k,"|",lab,"|",{r:(v[0],v[1]) for r,v in res.items()},"| after 30 min","same" if len(ends)==1 and len({str(v[3]) for v in res.values()})==1 else {r:v[2] for r,v in res.items()})
# ---- a26.py
from p20 import *
from sv20 import seat,SL,o,W
from freesail.core.events import Severity
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply,tools
from freesail.agents.agent import captain,officer
from freesail.agents.seat import seat_player
import json,tempfile,pathlib,traceback
N=[0]
def roads(w,lab,after=1800,strip=False):
    N[0]+=1; p=pathlib.Path(tempfile.mkdtemp())/"g.json"; replay.save_to_file(w,p); data=json.load(open(p)); t=W(w); dg=w.log.digest(); res=[]
    out={}
    for road in ("checkpoint","acts","transcript"):
        try:
            if road=="checkpoint": c,r=replay.load_report(p,ship_factory); how=r.how
            else: c=replay.replay(json.loads(json.dumps(data)),ship_factory,road=replay.BY_ACTS if road=="acts" else replay.BY_TRANSCRIPT); how="replay"
            same=c.log.digest()==dg; d=[(x,y) for x,y in zip(t,W(c)) if x!=y][:2]; c.run(after); out[road]=(how,same,d,c.log.digest(),W(c))
        except Exception as e: out[road]=("ERR",type(e).__name__,str(e)[:200],None,None)
    w.run(after); mine=(w.log.digest(),W(w)); print("ROADS",lab,{k:(v[0],v[1],v[2],"goes on as played" if v[3:]==mine else "PARTS LATER") for k,v in out.items()},flush=True)
def sec(f):
    try: print("###",f.__doc__,flush=True); f()
    except Exception: traceback.print_exc(limit=4)
def a():
    "turned in from the cabin itself; urgent line; first order"
    for ship in ("frigate-36","topsail-schooner"):
        w=at_sea(ship,20); w.submit("how am i"); w.run(3*3600); told=[]; w.needs.listeners.append(lambda e: told.append(e.text)); print(say(w,"go below")); w.run(60); print(say(w,"sleep")); w.run(600); w.record(Severity.URGENT,"danger.land","Land close ahead!"); w.run(5); print(told[-1:],w.people.captain.where); print(say(w,"wear ship"))
def b():
    "a person at the officer's seat sleeps at night; three roads"
    w=at_sea("frigate-36",20); s=seat_player(w,"officer"); w.run(3*3600); w.needs.listeners.append(lambda e:None); e=s.route("sleep"); print(e.text[:60]); w.run(600); roads(w,"seat asleep",60)
    e=s.route("how am I"); p=w.stations.holder("officer of the watch"); print(e.text[:80],p.where,p.needs.asleep); w.run(60); roads(w,"seat awake below",60); e=s.route("sleep"); print(e.text[:90]); w.run(5*3600); print("rested?",p.needs.asleep,p.where); roads(w,"seat rested",60)
def c():
    "the player at the prompt: a night, twice, each moment, three roads; page listens"
    w=at_sea("frigate-36",22); w.needs.listeners.append(lambda e:None); w.run(3*3600); print(say(w,"sleep")); w.run(1200); print(say(w,"wear ship")); roads(w,"obeyed from the cot",60); w.run(3600); print(say(w,"sleep")); w.run(900); w.record(Severity.URGENT,"danger.land","Land close ahead!") if False else None; w.run(8*3600); print(w.people.captain.where,w.people.captain.needs.asleep); roads(w,"rested",600)
def d():
    "the due waking caught at the very tick: model officer rested, saved between the waking and the look; by each road"
    w=at_sea("frigate-36",16); w.run(2*3600); H,q=seat(w,officer,SL+[o("come on deck")]+[reply("",call("stand_by",until="four hours"))]*50,awake=0,inb=("urgent",)); w.run(300); n=0
    while q.needs.asleep and n<9*3600: w.run(1); n+=1
    print("woke at",w.clock.stamp(),"due",H._stand_by_due,H.agent.stand_by and H.agent.stand_by.words)
    for k in range(3): roads(w,f"tick +{k} due={H._stand_by_due}",0); w.run(1)
    for road in (replay.BY_ACTS,replay.BY_TRANSCRIPT): pass
def d2():
    "the same moment, played on 20 min from each road (state left due must not be lost)"
    import copy
    for k in range(3):
        w=at_sea("frigate-36",16); w.run(2*3600); H,q=seat(w,officer,SL+[o("come on deck")]+[reply("",call("stand_by",until="four hours"))]*50,awake=0,inb=("urgent",)); w.run(300); n=0
        while q.needs.asleep and n<9*3600: w.run(1); n+=1
        w.run(k); data=json.loads(json.dumps(w.save())); 
        for road in (replay.BY_ACTS,replay.BY_TRANSCRIPT):
            g=replay.replay(json.loads(json.dumps(data)),ship_factory,road=road); m=len(g.log); h=g.agents[H.station.name]; dd=h._stand_by_due; st=h.agent.state; g.run(5); print(k,"play due",H._stand_by_due,H.agent.state,"|",road,"due",dd,st,"->",h.agent.state,[e.text[:80] for e in list(g.log)[m:]])
if __name__=="__main__":
  for f in (a,b,c,d2): sec(f)
# ---- b26.py
from a26 import roads,sec
from p20 import *
from sv20 import W
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply,tools
from freesail.agents.agent import captain
from tests.test_between_hulls import _brig_alongside
def st():
    w,_b,hull=_brig_alongside(); h=Harness(hull,captain(SamplingPolicy.in_lockstep(600,"notable","urgent"),3600,world=hull),Fake([reply("")],loop=True)); h.start(); return w,hull,h,hull.stations.holder("captain")
def went():
    "consort's captain went below, stood down, saved before and after he comes up"
    w,hull,h,him=st(); print(str(tools.call(hull,"captain","submit_order",{"text":"go below"}))[:150]); w.run(60); print(him.where); h.stand_down("enough",by="its own word"); w.run(60); print(him.where,him.pending,w.clock.stamp()); roads(w,"left below",4*3600+120); print(him.where,[(e.tick,e.text) for e in hull.log if e.kind=="person.came"][-2:]); roads(w,"come up",60)
def hurt():
    "consort's captain lies wounded in the cockpit, stood down: does he walk on deck?"
    w,hull,h,him=st(); him.where="cockpit"; 
    try: him.wounded="grave"
    except Exception as e: print(e)
    h.stand_down("enough",by="its own word"); print(him.pending); w.run(5*3600); print(him.where)
def asleep():
    "consort's captain asleep below, stood down"
    w=None
    from sv20 import SL
    w,_b,hull=_brig_alongside(); h=Harness(hull,captain(SamplingPolicy.in_lockstep(600,"notable","urgent"),3600,world=hull),Fake(SL+[reply("")]*200)); him=hull.stations.holder("captain"); hull.needs.take_in_hand(him); him.needs.awake_h=20.0; h.start(); w.run(300); print(him.where,him.needs.asleep); h.stand_down("enough",by="its own word"); w.run(60); print("after:",him.where,repr(him.needs.asleep),him.needs.by_hand,him.pending); w.run(5*3600); print("5 h:",him.where,repr(him.needs.asleep),[(e.text) for e in hull.log if e.kind=="person.came"])
for f in (went,hurt,asleep): sec(f)
# ---- e26.py
from p20 import *
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply
from freesail.agents.agent import captain
from tests.test_between_hulls import _brig_alongside
from sv20 import SL
w,_b,hull=_brig_alongside(); h=Harness(hull,captain(SamplingPolicy.in_lockstep(600,"notable","urgent"),3600,world=hull),Fake(SL+[reply("")]*200)); him=hull.stations.holder("captain"); hull.needs.take_in_hand(him); him.needs.awake_h=20.0; h.start(); w.run(300); h.stand_down("enough",by="its own word"); w.run(6900)
for i in range(6): print(w.clock.stamp(),him.where,repr(him.needs.asleep),him.needs.by_hand,round(him.needs.awake_h,1)); w.run(120)
print("-- a real grave wound, collapse, stood down below")
w,_b,hull=_brig_alongside(); h=Harness(hull,captain(SamplingPolicy.in_lockstep(600,"notable","urgent"),3600,world=hull),Fake([reply("")]*400)); h.start(); w.run(60); him=hull.stations.holder("captain")
hc=getattr(hull,"health",None); cr=getattr(hull,"crew",None); print(type(hc).__name__,him.sailor_id, hc and [m for m in dir(hc) if not m.startswith("_")])
s=cr.by_id.get(him.sailor_id) if cr and him.sailor_id else None
if s is None: print("no hand of hers is he: no wound can come to him by the crew's")
else:
    s.hurt="wounded"; s.wound="grave"; s.fit=False; s.hurt_tick=w.clock.tick; s.hurt_how="by a splinter"; s.dressed=False; hc.collapse(him,h,s); print(him.where,h.agent.stand_by); h.stand_down("hurt",by="the lead"); w.run(3*3600); print(him.where,s.hurt,s.wound,s.dressed,[e.text for e in hull.log if e.kind=="person.came"])
# ---- f26.py
from p20 import *
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply
from freesail.agents.agent import captain
from tests.test_between_hulls import _brig_alongside
w,_b,hull=_brig_alongside(); h=Harness(hull,captain(SamplingPolicy.in_lockstep(600,"notable","urgent"),3600,world=hull),Fake([reply("")]*400)); h.start(); w.run(60); him=hull.stations.holder("captain")
hc=hull.health; cr=hc.crew; print(type(cr).__name__,him.name,him.sailor_id,list(cr.by_id)[:5] if cr else None)
s=cr.by_id.get(him.sailor_id) if cr else None; print(s)
if s:
    s.hurt="wounded"; s.wound="grave"; s.fit=False; s.hurt_tick=w.clock.tick; s.hurt_how="by a splinter"; s.dressed=False; hc.collapse(him,h,s); print(him.where,h.agent.stand_by); w.run(600); h.stand_down("hurt",by="the lead"); w.run(3*3600); print(him.where,s.hurt,s.wound,s.dressed,[(e.kind,e.text) for e in hull.log if e.kind.startswith("person.")])
# ---- c26.py
from p20 import *
import json,pathlib
def play(ship):
    w=at_sea(ship,10); print(say(w,"write a letter to Mr Hale: all is well")); w.run(900); print(say(w,"wear ship")); print(say(w,"come on deck")); print(say(w,"wear ship")); w.run(600); print(say(w,"steer north")); w.run(1800); return w
def st(w): c=w.people.captain; return c.where,c.place,round(w.ship.heading_deg) if hasattr(w.ship,"heading_deg") else "",w.log.digest()[:10]
for ship in ("topsail-schooner","frigate-36"):
    p=pathlib.Path(sys.argv[2]+ship+".json")
    if sys.argv[1]=="make": w=play(ship); replay.save_to_file(w,p); print("PLAYED",st(w))
    else:
        w,r=replay.load_report(p,ship_factory); print(ship,r.how,r.words,st(w)); d=json.load(open(p))
        for road in (replay.BY_ACTS,replay.BY_TRANSCRIPT):
            w=replay.replay(json.loads(json.dumps(d)),ship_factory,road=road); print("  ",road,st(w),[(e.kind,e.text[:90]) for e in w.log if e.kind in("order.rejected","order.accepted","captain.on_deck")])
        q=p.with_suffix(".checkpoint"); q.rename(str(q)+"x")
        try: w,r=replay.load_report(p,ship_factory); print("  without its checkpoint:",r.how,r.words)
        except Exception as e: print("  without its checkpoint REFUSED:",str(e)[:700])
        pathlib.Path(str(q)+"x").rename(q)
# ---- ow.py
from a26 import *
w=at_sea("frigate-36",16,0); w.run(2*3600); H,q=seat(w,officer,SL+[reply("",call("stand_by",until="four hours"))]*50,awake=0,inb=("urgent",)); w.run(300); print("asleep",q.needs.asleep,q.where)
H.door_act("speak", "I am awake.", "its own word"); print("own word:",repr(q.needs.asleep),q.where,H.agent.called_up); w.run(60); roads(w,"own word",600)
# ---- g26.py
# older saves made on the trunk: (1) a consort's captain below, left by its model, five hours on; (2) the player asleep at the save, gone below first or from the deck, the first order given before the clock runs
from p20 import *
import json,pathlib
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply,tools
from freesail.agents.agent import captain
from tests.test_between_hulls import _brig_alongside
d=pathlib.Path(sys.argv[2]); d.mkdir(exist_ok=True)
hulls=lambda w:(w.vessels.find("X").crew,)
if sys.argv[1]=="make":
    w,_b,hull=_brig_alongside(); h=Harness(hull,captain(SamplingPolicy.in_lockstep(600,"notable","urgent"),3600,world=hull),Fake([reply("")]*300)); h.model_name,h.door="the fake","runner"; h.start(); print(str(tools.call(hull,"captain","submit_order",{"text":"go below"}))[:80]); w.run(60); h.stand_down("enough",by="its own word"); w.run(5*3600); him=hull.stations.holder("captain"); print("PLAYED",him.where,hull.log.digest()[:10],w.log.digest()[:10]); replay.save_to_file(w,d/"consort.json")
    for lab in ("deck","cabin"):
        w=at_sea("topsail-schooner",13); w.submit("how am i"); w.run(4*3600)
        if lab=="cabin": w.submit("go below")
        print(w.submit("sleep").text[:50]); w.run(180); replay.save_to_file(w,d/f"{lab}.json"); print("  trunk's own next order:",say(w,"set the jib"),w.people.captain.where)
else:
    data=json.load(open(d/"consort.json"))
    for road in (replay.BY_ACTS,replay.BY_TRANSCRIPT):
        w=replay.replay(json.loads(json.dumps(data)),ship_factory,road=road); hull=hulls(w)[0]; him=hull.stations.holder("captain"); print(road,him.where,hull.log.digest()[:10],w.log.digest()[:10],[(e.tick,e.text) for e in hull.log if e.kind=="person.came"])
    for lab in ("deck","cabin"):
        for t in (0,1,2):
            w,r=replay.load_report(d/f"{lab}.json",ship_factory); w.run(t) if t else None; print(lab,r.how,"clock run",t,"s; mark",w.wakes_below_from-w.clock.tick,say(w,"set the jib"),"->",w.people.captain.where)
# ---- g28.py
from p20 import *
import json,pathlib
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply
from freesail.agents.agent import captain
from tests.test_between_hulls import _brig_alongside
p=pathlib.Path(sys.argv[2])
f=lambda w:[(e.tick,e.kind,e.text) for e in w.vessels.find("X").crew.log]
if sys.argv[1]=="make":
    w,_b,hull=_brig_alongside(); h=Harness(hull,captain(SamplingPolicy.in_lockstep(60,"notable","urgent"),3600,world=hull),Fake([reply("",call("submit_order",text="go below")),reply("",call("stand_by",until="a glass"))]+[reply("")]*300)); h.model_name,h.door="the fake","runner"; h.start(); w.run(300); h.door_act("stand_down","enough","its own word"); w.run(5*3600); him=hull.stations.holder("captain"); print("PLAYED",him.where,him.place,h.agent.state,[x for x in f(w) if "agent." in x[1] or "person." in x[1] or "captain." in x[1]][-8:]); replay.save_to_file(w,p)
else:
    data=json.load(open(p)); w,r=replay.load_report(p,ship_factory); base=f(w); print("checkpoint",w.vessels.find("X").crew.stations.holder("captain").where)
    for road in (replay.BY_ACTS,replay.BY_TRANSCRIPT):
        g=replay.replay(json.loads(json.dumps(data)),ship_factory,road=road); L=f(g); print(road,"mark",g.wakes_below_from,g.vessels.find("X").crew.stations.holder("captain").where,"only played",[x for x in base if x not in L][:4],"only replay",[x for x in L if x not in base][:4])
# ---- j26.py
# an older save's sleepers, the first order and a call after the load; a model called in the replay of older ticks; sick, dressed, prisoner, by the three roads
from a26 import *
import random
def body(w): return w.ship.extra["crew"].by_id[w.people.captain.sailor_id]
def scene(kind):
    w=at_sea("frigate-36",20); w.needs.listeners.append(lambda e:None); me=w.people.captain; w.submit("how am i"); w.run(3*3600)
    if kind in("wounded","sick"):
        b=body(w); w.health.hit(b,False,random.Random(1),w.clock.tick,how="a fall from the gangway"); b.wound="grave"; w.run(30); print(say(w,"go below to the surgeon"))
    print(say(w,"sleep")[:90],me.where); w.run(60); w.record(Severity.URGENT,"land.close","Breakers right ahead!"); w.run(5); print(kind,"after the call:",me.where,repr(me.needs.asleep),say(w,"wear ship")); return w
for k in ("well","wounded"):
    w=scene(k)
print("the last watch: is a dressed captain, asleep in the cockpit, carried up; and one asleep on deck where he stood")
# ---- k26.py
# an older save: a model that went below first, slept, and was called; made on the trunk, replayed at the tip
from sv20 import *
p=pathlib.Path(sys.argv[2])
if sys.argv[1]=="make":
    w=at_sea("frigate-36",16); w.run(3*3600); H,q=seat(w,officer,[o("go below")]+SL+["Aye."]+[""]*400,awake=0); w.run(300); print(q.where,repr(q.needs.asleep)); w.submit("tell the officer the wind is backing"); w.run(60); print("PLAYED",q.where,repr(q.needs.asleep),w.log.digest()[:10]); replay.save_to_file(w,p)
else:
    d=json.load(open(p))
    for road in (replay.BY_ACTS,replay.BY_TRANSCRIPT): w=replay.replay(json.loads(json.dumps(d)),ship_factory,road=road); q=w.stations.holder("officer of the watch"); print(road,q.where,repr(q.needs.asleep),w.log.digest()[:10])
# ---- l26.py
from p20 import *
from freesail.core.world import FROM_HIS_COT as F
for o in ("set the jib","wear ship","chase the Nobody","steer nowhere at all"):
    w=at_sea("topsail-schooner",13); w.submit("how am i"); w.run(4*3600); w.submit("sleep"); w.run(60); seen=[]; h=w.ship.handle_order; w.ship.handle_order=lambda t:(seen.append(F in w.ship.extra),h(t))[1]
    print(say(w,o)[:120],"| held while carried out",seen,"| left after",F in w.ship.extra)
```
