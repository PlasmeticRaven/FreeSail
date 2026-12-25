# The reader's twenty-ninth verdict: the second combined stage (f94e4ed4)

Read on `claude/trial-7` at f94e4ed4 (tree 269f71d6), beside its base 289fc2a6, on Python 3.11.18. OBSERVED unless I say READ. Models were stand-ins; no agent program and no desktop client was started. No consent file was touched by me.

| | piece | |
|---|---|---|
| a | e8264afb, one who stands in for a seated captain (381) | NOT YET alone; **PASS by c60ee3da**, one should |
| b | bfa87320, a wait for an event ends at eight bells (383) | PASS |
| c | 8062bf03, two refusals made true (384, 386) | PASS |
| d | 5bcfb490, no other site's frame (397) | PASS |
| e | c310afa5, no first hail to one's own company | PASS; the mended test gives nothing up |
| f | 6b2ca14d, the sleep's delta | PASS |
| f | c0e2fecd, 368's follow-up | NOT YET alone; **PASS by d046defb** |
| f | e887b72c, 353's last commit | PASS |
| g | 6a35dd52, the join's two places | PASS |

One should, on c60ee3da. The two mends are read at the end of their pieces' sections.

## (a) e8264afb: NOT YET

**MUST. In a ship that sleeps far off, the stand-in still sells, buys and sails, and the log now says that he does not.** A merchant brig at Brest, "trade 40 tons of tin from Falmouth to Brest", a model at her captain's station, paused. Her log: "… the rules-based captain's judgements stand in, and neither trade nor sail her from port." Within half a day:

> 40 tons of tin sold at Brest for £10800; 40 tons of brandy bought for Falmouth

and she is on passage. With the deck lent it is the same. With "bound for Brest" she is put out of the world within minutes, her station still held. Control: the same captain not paused, thirty hours, nothing sold. On the base the conduct is the same, but the base does not say the opposite. I set her "in port" by hand to begin the scene.

The mend stands in `Captain._in_port`. A sleeping hull is worked by `FarCaptain` (`world/brains.py`), which steps aside only while `seated and not stand_in`, and has an `_in_port` of its own.

*Least mend, tried in a copy:* at the head of `FarCaptain._in_port`, nothing is done while her own captain's `stand_in` is true. She then lay fourteen hours at Brest with the deck lent, nothing sold; and "bound for Brest", paused, she stayed in the world.

**On the player's ship it does as it says.** Paused, silent and lent: 1500 seconds, £6,000 still in the purse, where the base spent £5,640. Stood down for good, the rules trade again at once. Plants, both caught: the test taken out (5 fail); sailing let through (1).

### The mend, c60ee3da: PASS, one should

A merchant far off, a model at her captain's station. "Kept" means: in the world, nothing sold or bought in any port, no voyage ended.

| | paused | silent | deck lent | nobody seated, or stood down for good |
|---|---|---|---|---|
| at Brest, tin for Brest, 16 h | kept | kept | kept | sold, brandy bought, sails, as before the mend |
| at Brest, bound for Brest; a letter for Brest | kept | kept | kept | gone in, as before |
| from sea, bound for Falmouth, 20 h | kept, at anchor there | kept | kept | gone in |
| from sea, tin for Falmouth, 26 h | kept, at anchor there | kept | not run to its end | sold, coal bought |
| her course run out at sea | kept, she lies to | kept | not run | gone |
| cruising, 8 h | kept, cruises on | kept | not run | cruises |

A course's last mark reached off a port: she lies to there; before the mend she was gone. Saved while he is paused, with a ship made by world orders and in port by herself, and opened by her checkpoint and by her acts: the same, fourteen hours on. Then stood down for good: sold, and she sails.

**SHOULD. The second way she was lost is asked by half its test.** `captain_seated` stands in two places in `ships.py`: the empty plan and the last mark reached (`_arrived`). The test empties the plan. With the last mark put back to `station_held`, the eleven tests of `test_crews` on stations and voyages stay green, and that is the road by which a course does run out. *Least mend:* the test gives her one mark close by and lets her reach it.

## (b) bfa87320: PASS

- **At every station:** officer, captain, lookout, master, watcher, director. "tacked", asked at 18:10, ends at 20:00: "Eight bells, and tacked has not come". So too in a ship asleep far off.
- **Every event in the game's list** is bound; the eight bells are not. A time, "an urgent event", "a notable event", and a wait that names one of these beside an event are left alone. A reading ("the land is in sight") is bound.
- **The answer tells the end** wherever there is one, but at a station with the deck, whose brief tells it.
- **An older save** with an officer waiting so: by its checkpoint and by its acts it waits on as it was played. Asked by the transcript, it wakes at eight bells, as any changed rule does.
- Plants: four, all caught (no bound; bells bound too; severities bound too; the answer silent).

## (c) 8062bf03: PASS

- **The reef.** Every sail of every ship asked reefed while furled. Wherever the refusal says "it must be set to be reefed" it names an order, 92 times, and all 92 orders were taken. The groups too ("reef the topsails").
- **`say to`.** Fifty sentences: the frigate's people by name and by calling, people who are not there, odd words and signs. One aboard without a station "has no station here"; one not aboard is "known by" nobody; whoever has a station is spoken to as before. Nothing was refused falsely.
- Plant: a visitor said to be nobody aboard, caught.

## (d) 5bcfb490: PASS

Both servers run in earnest and asked over a bare socket, some eighty requests. **Every answer the app gives has the phrase, once:** pages, readings, two redirects, 304, 206, 416, 403, 404, 405, an unhandled error, an error in the middle of an answer, HTTP/1.0.

Without it are only answers the web server gives by itself before the app is reached or for a socket: a request that is not HTTP (400), and a websocket refused (403). Neither is a page, and a frame cannot ask for either.

**In Chromium**, a page of another port with the game's page, the harbour and the painter in frames and in objects: on the base all six show the game; on the stage none does. The game's own four pages load as they did on the base.

Plants, both caught: the layer put inside the stack with the guard; the phrase sent twice.

## (e) c310afa5: PASS

**The changed test gives nothing up.** `test_a_cruiser_chases_a_merchant_she_can_fight_…` used to ask for a hail in our log *or* that our lookout had not both in sight, so it passed with neither. It now says which: both are in sight, she is his prize by then, and there is no hail. What it had protected, that a cruiser's speaking is heard, is held better by the new scene, for a British and a French cruiser: the hail and both answers, once. Planted, with every pair taken for one company: only the new scene fails, 2. Planted, with a company asking as strangers do: 3 fail, the turned line among them.

By play: a stranger hails us and asks back; a consort, and a ship whose commodore is under us, do neither, and answer when hailed.

I did not count what moves elsewhere: `one_company` is wider now for the private signal and the lookout's lines too (READ).

## (f) The deltas

**6b2ca14d: PASS.** My trunk save of a consort's captain left below, by the transcript: "came on deck" is gone, and so by the acts. (One line differs, as on the trunk, in the room it names.) The seated person's test is there, and the plant for the older ticks is caught.

**c0e2fecd: NOT YET. MUST. An order that wants all hands, given behind other work, is answered as begun again.**

| the officer gives | at 82458458 | at c0e2fecd and on the stage | begins |
|---|---|---|---|
| "heave to", "wear ship" (frigate) | "wearing ship. It waits its turn behind 'heave to'." | "wearing ship." | 282 s after |
| "set the topsail", "reef the topsail" (cutter) | "… It waits its turn behind 'set the topsail'." | "reefing the topsail." | 293 s after |
| "set the topsails", "reef the topsails" (frigate) | the same | "reefing the topsails." | 327 s after |
| "brace the yards sharp up", "tack ship" (cutter) | the same | "tacking ship." | after the braces |

The same random orders in six ships: 82458458 tells all 44 that waited so and never fell short; c0e2fecd tells 32. It gives up, for tacking, wearing and reefing, the should you ruled into 368. In `Runner.hands_for`, `if called: return ""` now stands before the test for work behind other work, and `called` is true of any order that *will* want all hands.

*Least mend, tried in a copy:* count for `called` only what does not wait behind other work. All four answers above come back, and 44 of 44; the nine tests on hands pass. *Its test:* "heave to", "wear ship", the second answer.

For the rest it does as it says: every order short of hands is told as before, and the relief, the roads and the wakes are what I saw at 82458458.

### The mend, d046defb: PASS

My four pairs are told again, "tack ship" behind the braces too. The random orders in six ships: the 44 of my early word are all told, and so are the 40 of a second seed; 7 more waited their turn and then fell short, and were told both times; none told twice, none falsely: whatever was said to wait did wait, and whatever was told nothing was begun at once. Those short of hands are told as before. `test_officer` whole: 87 passed.

**e887b72c: PASS.** 225 questions put by a model and by the player at the officer's seat without the deck, on deck and below: the same answers but for five that name who holds the station. No sail's, yard's or mast's state is told. Asleep, the model is told that it is asleep; the player's own word wakes the player.

## (g) The join: PASS

- **`tests/test_officer.py`:** 98 functions, none twice. Every one of 353's, of 368's and of the wait's is there, word for word, but one: `test_an_order_in_the_domain_…`, which is as c0e2fecd leaves it.
- **The end of `stand_by`:** "Standing by until a hail (any hail, by any ship to any other), in place of …; you will be sampled then, or at the next eight bells if it has not come." Both parts stand and are true, for a hail alone, a hail or a tack, a hail or a bell. A director waiting for a hail is woken at eight bells with none come, as its builder says, and is told so.

## What ran

On the stage, the slow too: `test_no_frames`, `test_a_captains_notes`, `test_own_company`, `test_brains`, `test_officer`, `test_captain`, `test_stays_below`: **208 passed**. Twelve plants, all caught. On the mends: `test_crews` and `test_captain` on c60ee3da, whole, 54 passed; `test_officer` on d046defb, whole, 87 passed; one more plant, not caught, the should above.

## Not under reading, seen and left

One line: a far ship put at Falmouth's anchorage, bound for Falmouth, with a captain seated, sails thirty miles off and her course ends there; with nobody seated she comes back in. The same at e8264afb. I put her there by hand.

## Not checked

A whole suite; Windows; the chart's d40faf3e, the hails' own two commits and the first stage's five pieces; what pinned days (e) moves; Firefox and Safari for (d).

## The probes

```python
# ---- sa1.py
# (a) 381 on the player's ship: every way the holder can be away; then released, resumed; laden at the destination; ticks run
import os,sys; sys.path.insert(0,os.environ["TREE"])
from tests.test_captain import *
def biz(w,n=0): return [(e.tick,e.kind,e.text[:90]) for e in list(w.log)[n:] if e.kind.startswith("market.b") or "getting under way" in e.text or e.kind in("ship.aweigh","market.sold","boat.away","ship.under_way")]
def away(h,w,how):
    if how=="paused": h.pause("a test")
    elif how=="lent": print("  ",str(tools_mod.call(w,CAPTAIN,"hand_over",{"note":"x"}))[:80])
    elif how=="silent": h._lose_deck("silent","no reply for an hour")
    elif how=="stands by": h.stand_by("eight bells")
    elif how=="stood down": h.door_act("stand_down","x","its own word")
for how in ("paused","silent","lent","stands by","stood down"):
    w=scenario_world(INTENT); h,_=seated(w,captain_of_the_ship(then_silent=True),patience=10**6); w.run(60); n=len(w.log); away(h,w,how); w.run(1500); print("==",how,"stand_in",w.captain.stand_in,"purse",w.readings.value("purse")["pounds"],biz(w,n)[:4],flush=True)
    if how=="paused":
        n=len(w.log); h.door_act("stand_down","gone","the owner"); w.run(1500); print("   then stood down for good: stand_in",w.captain.stand_in,w.readings.value("purse")["pounds"],biz(w,n)[:3])
    if how=="lent":
        n=len(w.log); print("   an order takes it back:",str(tools_mod.call(w,CAPTAIN,"submit_order",{"text":"the time"}))[:60],w.captain.stand_in); w.run(900); print("   ",biz(w,n)[:3])
print("== already getting under way when paused"); w=scenario_world(INTENT); w.run(16000); print("  unseated",biz(w)[-4:],w.captain.state)
# ---- sa2.py
# (a) 381 for another ship: a trading brig in Falmouth, a model at her captain's station, paused; asleep hull, and one near
import os,sys; sys.path.insert(0,os.environ["TREE"])
from tests.test_captain import *
from tests.test_crews import hove_to_world
from tests.test_brains import put
from freesail.world import crews as K, brains as B
TREE=os.environ["TREE"][-2:]
def run(where,intent,seat,how,hours=30):
    w=hove_to_world(); port=w.ports.ports[where]; v=put(w,"merchant brig","britain",port.anchorage.position,"bound for Brest",intent,name="Two Brothers"); v.brain.state="in port"; v.brain._departing=where; v.brain._state_entered=w.clock.tick
    h=None; c=None
    if seat:
        _,c=K.station_world(w,v.name); h=Harness(c,captain(SamplingPolicy.in_lockstep(600,"urgent"),10**6,world=c),Fake([reply("")],loop=True),save=lambda *a:None); h.model_name,h.door="the fake","runner"; h.start(); w.run(60)
        if how=="paused": h.pause("a test")
        elif how=="lent": tools_mod.call(c,CAPTAIN,"hand_over",{"note":"x"})
    p0=v.position; m0=dict(port.market.net_sold); st0=len(v.story); at=None
    for _ in range(hours*6):
        w.run(600)
        d=B and ((v.position.lat_deg-p0.lat_deg)**2+(v.position.lon_deg-p0.lon_deg)**2)**.5*60
        if d>.5 or v.done or port.market.net_sold!=m0: at=w.clock.stamp(); break
    cap=getattr(c,"captain",None); print(f"{where} | {intent} | seated {seat} {how} | shape {getattr(c,'shape',None)} stand_in {getattr(cap,'stand_in',None)} | brain {v.brain.state} | moved/sold/gone at {at}: {d:.1f}' off, done {v.done}, market moved {port.market.net_sold!=m0} |",[x[1][:90] for x in v.story[st0:]][:2],[e.text[:150] for e in c.log if e.kind in("agent.paused","agent.deck")][-1:] if c else "",flush=True)
for a in (("falmouth","trade 40 tons of tin from Falmouth to Brest",False,""),("falmouth","trade 40 tons of tin from Falmouth to Brest",True,""),("falmouth","trade 40 tons of tin from Falmouth to Brest",True,"paused"),("falmouth","trade 40 tons of tin from Falmouth to Brest",True,"lent"),("brest","trade 40 tons of tin from Falmouth to Brest",True,"paused"),("brest","bound for Brest",True,"paused")): 
    try: run(*a)
    except Exception as x: print(a,"RAISE",type(x).__name__,str(x)[:200],flush=True)
# ---- sa3.py
# (a) 381 for another ship: a trading brig in Falmouth, a model at her captain's station, paused; asleep hull, and one near
import os,sys; sys.path.insert(0,os.environ["TREE"])
from tests.test_captain import *
from tests.test_crews import hove_to_world
from tests.test_brains import put
from freesail.world import crews as K, brains as B
TREE=os.environ["TREE"][-2:]
def run(where,intent,seat,how,hours=14):
    w=hove_to_world(); port=w.ports.ports[where]; v=put(w,"merchant brig","britain",port.anchorage.position,"bound for Brest",intent,name="Two Brothers"); v.brain.state="in port"; v.brain._departing=where; v.brain._state_entered=w.clock.tick
    h=None; c=None
    if seat:
        _,c=K.station_world(w,v.name); h=Harness(c,captain(SamplingPolicy.in_lockstep(600,"urgent"),10**6,world=c),Fake([reply("")],loop=True),save=lambda *a:None); h.model_name,h.door="the fake","runner"; h.start(); w.run(60)
        if how=="paused": h.pause("a test")
        elif how=="lent": tools_mod.call(c,CAPTAIN,"hand_over",{"note":"x"})
    p0=v.position; m0=dict(port.market.net_sold); st0=len(v.story); at=None
    for _ in range(hours*6):
        w.run(600)
        d=B and ((v.position.lat_deg-p0.lat_deg)**2+(v.position.lon_deg-p0.lon_deg)**2)**.5*60
        if d>.5 or v.done or port.market.net_sold!=m0: at=w.clock.stamp(); break
    cap=getattr(c,"captain",None); print(f"{where} | {intent} | seated {seat} {how} | shape {getattr(c,'shape',None)} stand_in {getattr(cap,'stand_in',None)} | brain {v.brain.state} | moved/sold/gone at {at}: {d:.1f}' off, done {v.done}, market moved {port.market.net_sold!=m0} |",[x[1][:90] for x in v.story[st0:]][:2],[e.text[:150] for e in c.log if e.kind in("agent.paused","agent.deck")][-1:] if c else "",flush=True)
for a in (("brest","trade 40 tons of tin from Falmouth to Brest",True,""),("brest","trade 40 tons of tin from Falmouth to Brest",True,"lent"),("brest","bound for Brest",True,"paused")):
    run(*a)
# ---- sb1.py
# (b) 383: every station, every event; when it wakes, what it says; bells, times, severities, conditions, mixtures; the deck; a sleeper; another ship; the director; a hail
import os,sys; sys.path.insert(0,os.environ["TREE"])
import datetime as dt
from freesail.agents import Harness,Fake,SamplingPolicy,call,reply,tools
import freesail.agents.agent as AG
from freesail.api import readings as R
from tests.test_officer import frigate_world
MK={k:getattr(AG,k) for k in ("officer","captain","lookout","master","navigator","watcher","surgeon","director","weather","reckoner") if callable(getattr(AG,k,None))}
def seat(w,mk): 
    h=Harness(w,mk(SamplingPolicy.in_lockstep(600,"urgent"),world=w),Fake([reply("")],loop=True),save=lambda *a:None); h.start(); w.run(2); return h
print("stations",list(MK))
start=dt.datetime(1805,6,1,18,10)
for n,mk in MK.items():
    try:
        w=frigate_world(start=start); h=seat(w,mk); said=h.stand_by("tacked"); w.run(6500); wait=h.agent.standing_by; w.run(300); r=[e.text[-150:] for e in w.log if e.kind=="agent.resumed"][-1:]
        print(n,"|",said[:140],"| waiting 19:58",wait,"| after eight bells",h.agent.standing_by,r,flush=True)
    except Exception as x: print(n,"RAISE",type(x).__name__,str(x)[:200],flush=True)
print("### every event's bound without the deck"); w=frigate_world(start=start); h=seat(w,MK["officer"]); nb=[]; odd=[]
for e,spec in R.EVENTS.items():
    s=h.stand_by(e); sb=h.agent.stand_by; b=getattr(sb,"bound",None); bell=spec.kind=="clock.bell"
    if (b is None)!=bell or (("eight bells if" in s)!=(b is not None)): odd.append((e,b,s[:120]))
    if b is None: nb.append(e)
print("not bound:",nb,"odd:",odd)
for u in ("an urgent event","a notable event","an hour","ten minutes","four bells","a sighting, or an hour","a sighting, or an urgent event","tacked, or wore","the land is in sight","the true wind exceeds 30 knots","sunset","the change of the watch","a hail","hailed","asleep below until called","the glass turning","06:00","dawn","a watch","noon, or two bells"):
    s=h.stand_by(u); print("  ",u,"->",s[:230],"| bound",getattr(h.agent.stand_by,"bound",None))
print("### bells: comes at the very eight bells; wakes once; event comes first; then replaced")
w=frigate_world(start=start); h=seat(w,MK["officer"]); h.stand_by("the change of the watch"); w.run(7000); print([e.text[-120:] for e in w.log if e.kind=="agent.resumed"])
w=frigate_world(start=start); h=seat(w,MK["officer"]); h.stand_by("tacked"); w.run(600); h.stand_by("four bells"); w.run(9000); print([(e.tick,e.text[-110:]) for e in w.log if e.kind=="agent.resumed"])
print("### the deck given while waiting for it, and taken"); w=frigate_world(start=start); h=seat(w,MK["officer"]); print(h.stand_by("tacked")[:100]); w.submit("you have the deck"); w.run(2); print(h.stand_by("tacked")[:160],h.agent.stand_by.bound); w.submit("I have the deck"); w.run(7000); print([(e.tick,e.text[-110:]) for e in w.log if e.kind=="agent.resumed"])
# ---- sb2.py
# (b): an older build's save with an officer waiting for an event across eight bells; opened on the stage; and the stage's own, three roads
import os,sys; sys.path.insert(0,os.environ["TREE"]); import json,pathlib
import datetime as dt
from tests.test_officer import frigate_world
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.agents import Harness,Fake,SamplingPolicy,call,reply
from freesail.agents.agent import officer
p=pathlib.Path(sys.argv[2]); L=lambda w:[(e.tick,e.text[-100:]) for e in w.log if e.kind in("agent.resumed","agent.stood_by")]
if sys.argv[1]=="make":
    w=frigate_world(start=dt.datetime(1805,6,1,18,10)); h=Harness(w,officer(SamplingPolicy.in_lockstep(600,"urgent"),world=w),Fake([reply("",call("stand_by",until="tacked"))]+[reply("",call("stand_by",until="two bells"))]*40)); h.model_name,h.door="the fake","runner"; h.start(); w.run(3000); replay.save_to_file(w,str(p)+"-a.json"); w.run(6500); replay.save_to_file(w,str(p)+"-b.json"); print("PLAYED",L(w),w.log.digest()[:8]); w.run(1200)
else:
    for k in "ab":
        q=str(p)+f"-{k}.json"; d=json.load(open(q))
        for road in ("checkpoint","acts","transcript"):
            if road=="checkpoint": w,r=replay.load_report(q,ship_factory)
            else: w=replay.replay(json.loads(json.dumps(d)),ship_factory,road=replay.BY_ACTS if road=="acts" else replay.BY_TRANSCRIPT)
            g=w.log.digest()[:8]; h=list(w.agents.values())[0]; b=getattr(h.agent.stand_by,"bound",None); w.run(6500 if k=="a" else 10); print(k,road,"digest at load",g,"bound",b,L(w)[-3:],flush=True)
# ---- sb3.py
# (b) a station in another ship, near and asleep: does eight bells reach it; the player's seat; a hail and its end (the join g)
import os,sys; sys.path.insert(0,os.environ["TREE"])
from tests.test_captain import *
from tests.test_crews import hove_to_world
from tests.test_brains import put
from freesail.world import crews as K
import freesail.agents.agent as AG
def st(c,mk): h=Harness(c,mk(SamplingPolicy.in_lockstep(600,"urgent"),world=c),Fake([reply("")],loop=True),save=lambda *a:None); h.model_name,h.door="the fake","runner"; h.start(); return h
for at in ("49 32 N 5 31 W","49 00 N 6 30 W"):
    for name in ("captain","officer","lookout"):
        w=hove_to_world(); v=put(w,"merchant brig","britain",at,"bound for Falmouth","bound for Falmouth",name="X"); _,c=K.station_world(w,"X"); h=st(c,getattr(AG,name)); w.run(5); s=h.stand_by("a sail lost"); t0=w.clock.stamp(); woke=None
        for _ in range(int(9*6)):
            w.run(600)
            if not h.agent.standing_by: woke=w.clock.stamp(); break
        print(at,c.shape,name,"|",s[-110:],"| asked",t0,"woke",woke,[e.text[-130:] for e in c.log if e.kind=="agent.resumed"][-1:],flush=True)
w=hove_to_world()
for mk in (AG.director,AG.officer,AG.captain):
    h=st(w,mk); w.run(2)
    for u in ("a hail","hailed","a hail, or tacked","at a hail","a hail, or six bells"): print(mk.__name__,"|",u,"->",h.stand_by(u)[:260],"| bound",h.agent.stand_by and h.agent.stand_by.bound)
h=[x for x in w.agents.values() if x.station.name=="director"][0] if any(x.station.name=="director" for x in w.agents.values()) else None
if h: h.stand_by("a hail"); w.run(3*3600); print([(e.tick,e.text[-150:]) for e in w.log if e.kind=="agent.resumed" and "director" in e.text])
# ---- sc1.py
# (c) every sail of every ship asked reefed while furled; the order it names given; 'say to' of many words, base beside stage by eye
import os,sys; sys.path.insert(0,os.environ["TREE"]); import re,glob
from freesail.api.session import make_world
import collections
T=collections.Counter()
for f in sorted(glob.glob("data/ships/*.yaml")):
    s=os.path.basename(f)[:-5]
    try: w=make_world(7,f"data/ships/{s}.yaml"); w.run(60)
    except Exception as x: print(s,"no world",str(x)[:60]); continue
    names=[]
    for i,x in list(getattr(w.ship,"sails",{}).items()):
        nm=getattr(x,"name",i) or i; e=w.submit(f"reef the {nm}"); m=re.search(r"'(set the [^']*)'",e.text)
        if e.kind!="order.rejected": T["reef taken"]+=1; continue
        if not m: T["refused, no order named"]+=1; names.append((nm,e.text[-90:])) if "set to be reefed" in e.text else None; continue
        o=w.submit(m[1]); T["named, taken" if o.kind!="order.rejected" else "NAMED, REFUSED"]+=1
        if o.kind=="order.rejected": print("  ",s,nm,"|",e.text[-110:],"|",m[1],"->",o.text[:260])
    if names: print("  ",s,"set to be reefed, no order named:",names[:3])
print(dict(T))
w=make_world(7,"data/ships/frigate-36.yaml"); w.run(60); w.submit("set plain sail"); w.run(2400)
for l in ("reef the topsails","reef the courses","reef the fore topsail","furl the fore topsail"): e=w.submit(l); w.run(600); print(l,"->",e.text[:200])
print(w.submit("reef the fore topsail").text[:250]); print(w.submit("reef the main course").text[:250]); print(w.submit("reef the jib").text[:250])
w=make_world(7,"data/ships/frigate-36.yaml"); w.run(60); cap=w.people.captain
print("people",[(p.name,p.role) for p in w.people.people][:12])
P=[p.name for p in w.people.people]
for who in [*P[:9],"the captain","captain","the crew","all hands","the men","everyone","the brig","Nelson","the","","mr","Mr Pearce and Mr Smith","the officer","the first lieutenant","the surgeon","the cook","the purser","the carpenter","the gunner","him","my wife","the master's mate","the watcher","the director","the owner","a, b","(x)","[","midshipman","the marines","Mr PEARCE","mr. pearce","the boatswain's mate","the steward"]:
    try: e=w.submit(f"say to {who} good morning"); print(f"say to {who!r}: {e.kind}: {e.text[:210]}")
    except Exception as x: print(f"say to {who!r} RAISE",type(x).__name__,x)
for l in ("say to","say to the boatswain","say to the boatswain: good morning","Say to the Boatswain, 'good morning'","say to boatswain good morning","ask the boatswain how he does","tell the boatswain good morning"): e=w.submit(l); print(l,"|",e.kind,e.text[:230])
# ---- sc2.py
import os,sys; sys.path.insert(0,os.environ["TREE"]); import re
from freesail.api.session import make_world
for ship,ls in (("frigate-36",("reef the topsails","reef the courses","take two reefs in the topsails","close reef the main topsail","reef the fore topsail","take in a reef in the main topsail")),("cutter",("reef the mainsail","take a reef in the mainsail","reef the foresail")),("topsail-schooner",("reef the sails","reef the mainsail","reef the fore topsail"))):
    w=make_world(7,f"data/ships/{ship}.yaml"); w.run(60)
    for l in ls:
        e=w.submit(l); m=re.findall(r"'(set the [^']*)'",e.text); print(ship,"|",l,"->",e.text[-240:],"| named:",[(x,w.submit(x).kind) for x in m[:3]],flush=True)
# ---- sd1.py
import os,sys; sys.path.insert(0,os.environ["TREE"]); sys.path.insert(0,os.environ["TREE"]+"/tests")
import socket,threading,time,pathlib,tempfile,uvicorn
from freesail.core.world import Scenario,World
from freesail.ui.server import CLIENT_DIR,Driver,create_app
from test_console import make_console
def raw(port,data,wait=1.0):
    s=socket.create_connection(("127.0.0.1",port),timeout=5); s.sendall(data); s.settimeout(wait); b=b""
    try:
        while True:
            x=s.recv(65536)
            if not x: break
            b+=x
            if len(b)>3_000_000: break
    except Exception: pass
    s.close(); return b
def show(port,name,data):
    b=raw(port,data); h=b.split(b"\r\n\r\n")[0].decode("latin-1"); st=h.split("\r\n")[0]; c=[l for l in h.split("\r\n") if l.lower().startswith("content-security-policy")]
    print("ok  " if c==["content-security-policy: frame-ancestors 'none'"] else "MISS",name,"|",st,"|",c if len(c)!=1 else "",flush=True); return h
def rq(p,path,m="GET",h="",body=b"",host=None): return (f"{m} {path} HTTP/1.1\r\nHost: {host or f'127.0.0.1:{p}'}\r\nConnection: close\r\n{h}"+(f"Content-Length: {len(body)}\r\n" if body else "")+"\r\n").encode()+body
def fails(): raise RuntimeError("x")
async def late():
    from starlette.responses import StreamingResponse
    async def g():
        yield b"begun"; raise RuntimeError("late")
    return StreamingResponse(g())
t=pathlib.Path(tempfile.mkdtemp()); ports=[]
app=create_app(Driver(World(seed=1805,scenario=Scenario())),saves_dir=t/"saves"); app.add_api_route("/fails",fails); app.add_api_route("/late",late)
with socket.socket() as s: s.bind(("127.0.0.1",0)); P=s.getsockname()[1]
sv=uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=P,log_level="critical")); threading.Thread(target=sv.run,daemon=True).start()
with socket.socket() as s: s.bind(("127.0.0.1",0)); Q=s.getsockname()[1]
con,_=make_console(); srv=con.serve_agents(Q,records_dir=str(t/"consent"),saves_dir=str(t/"saves")); srv.config.app.add_api_route("/fails",fails); time.sleep(4)
for nm,p in (("GAME",P),("DOORS",Q)):
    print("==",nm)
    et=""
    for path in ("/","/harbour","/client/painter.html","/client/library.html","/api/state","/api/agents","/api/agents/","/none","/fails","/late","/docs","/redoc","/openapi.json","/client/","/client","/client/../secret","/%00","/api/state?x=%ff"): 
        h=show(p,"GET "+path,rq(p,path))
        if path.endswith("painter.html"): et=next((l.split(":",1)[1].strip() for l in h.split("\r\n") if l.lower().startswith("etag")),"")
    if et: show(p,"304 by etag",rq(p,"/client/painter.html",h=f"If-None-Match: {et}\r\n"))
    js=next(x.name for x in CLIENT_DIR.glob("*.js")); show(p,"206 range",rq(p,"/client/"+js,h="Range: bytes=0-9\r\n")); show(p,"416 range",rq(p,"/client/"+js,h="Range: bytes=99999999-\r\n"))
    for m in ("HEAD","OPTIONS","DELETE","PUT","BREW"): show(p,m+" /",rq(p,"/",m)); 
    show(p,"POST order, no body",rq(p,"/api/order","POST")); show(p,"POST order, not json",rq(p,"/api/order","POST","Content-Type: application/json\r\n",b"{")); show(p,"POST agents, not json",rq(p,"/api/agents","POST","Content-Type: application/json\r\n",b"{"))
    show(p,"other host",rq(p,"/",host="elsewhere.invalid")); show(p,"other origin",rq(p,"/api/order","POST","Origin: http://elsewhere.invalid\r\n",b"{}"))
    ws="Upgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\nSec-WebSocket-Version: 13\r\n"
    for path in ("/ws","/api/ws","/nowhere"): show(p,"websocket "+path+" from elsewhere",f"GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{p}\r\nOrigin: http://elsewhere.invalid\r\n{ws}\r\n".encode())
    show(p,"plain GET of the socket",rq(p,"/ws"))
    show(p,"malformed request",b"GARBAGE\r\n\r\n"); show(p,"HTTP/1.0",b"GET / HTTP/1.0\r\n\r\n"); show(p,"headers too large",rq(p,"/",h="X-A: "+"a"*100000+"\r\n"))
sv.should_exit=True; srv.should_exit=True; con.close()
# ---- sd2.py
import os,sys; sys.path.insert(0,os.environ["TREE"])
import socket,threading,time,uvicorn,http.server
from freesail.core.world import Scenario,World
from freesail.ui.server import Driver,create_app
from playwright.sync_api import sync_playwright
def port():
    with socket.socket() as s: s.bind(("127.0.0.1",0)); return s.getsockname()[1]
P,Q=port(),port(); app=create_app(Driver(World(seed=1805,scenario=Scenario()))); sv=uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=P,log_level="critical")); threading.Thread(target=sv.run,daemon=True).start()
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.send_header("Content-Type","text/html"); self.end_headers(); self.wfile.write("".join(f'<iframe src="http://127.0.0.1:{P}{p}"></iframe><object data="http://127.0.0.1:{P}{p}"></object>' for p in ("/","/harbour","/client/painter.html")).encode())
    def log_message(self,*a): pass
threading.Thread(target=http.server.HTTPServer(("127.0.0.1",Q),H).serve_forever,daemon=True).start(); time.sleep(3)
with sync_playwright() as p:
    b=p.chromium.launch(args=["--no-sandbox"]); pg=b.new_page(); m=[]; pg.on("console",lambda x:m.append(x.text)); pg.goto(f"http://127.0.0.1:{Q}/"); pg.wait_for_timeout(4000)
    for f in pg.frames[1:]:
        try: t=f.evaluate("document.body?document.body.innerText.length+' '+document.title:''")
        except Exception as x: t=type(x).__name__
        print("frame",f.url[:60],"|",t)
    print("console",sum("frame-ancestors" in x for x in m))
    er=[]; q=b.new_page(); q.on("console",lambda x: er.append(x.text) if x.type=="error" else None); q.on("pageerror",lambda x: er.append(str(x)))
    for u in ("/","/harbour","/client/library.html","/client/painter.html"): q.goto(f"http://127.0.0.1:{P}{u}"); q.wait_for_timeout(2500); print("page",u,"text",len(q.inner_text("body")),"errors",[e[:120] for e in er][:3]); er.clear()
# ---- se1.py
# (f) 353 at its last commit: a model and the player at the officer's seat without the deck, every reading and many words, on deck, below and asleep
import os,sys; sys.path.insert(0,os.environ["TREE"])
from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.agents import Reply
from freesail.agents.seat import seat_player
from freesail.orders.vocabulary import load_vocabulary
from tests.test_crews import hove_to_world
from tests.test_director import seat_officer
V=load_vocabulary(); R=list(V.readings)[:200]
parts=["the fore topsail","fore topsail","the fore topsail please","the state of the fore topsail","how is the fore topsail","is the fore topsail set","what is the fore topsail","what of the main yard","the main topmast","the jib","jib","the sails set","what sails are set","sails","the sail list","the trim","the strain","the anchor","the cable","the boats","the pumps","the well","the guns","the helm","the course","the heading","the speed","the land","the lookout","show the sails","the fore topgallant sheet","the braces","the rig","the hull","the damage","where is the ship","what sail is in sight","the brig","the distance of the land"]
Q=list(dict.fromkeys([str(x) for x in R]+parts))
def ans(who,where):
    w=hove_to_world(); 
    if who=="model": seat_officer(w,[Reply()])
    else: s=seat_player(w,"officer",door="console")
    w.run(1); ask=(lambda t:str(tools.call(w,OFFICER,"submit_order",{"text":t}))) if who=="model" else (lambda t:str(s.submit(t).text))
    if where!="on deck": ask("go to the gunroom"); w.run(120)
    out={}
    for q in Q:
        if where=="asleep": w.needs.take_in_hand(w.stations.holder(OFFICER)).asleep="below"
        try: a=ask(q)
        except Exception as x: a="RAISE "+type(x).__name__+str(x)[:80]
        out[q]="no deck" if "has not the deck" in a else a
    return out
for where in ("on deck","below","asleep"):
    m,p=ans("model",where),ans("player",where); d=[k for k in Q if m[k]!=p[k]]; import re
    tell=[(k,m[k][:110]) for k in Q if m[k]!="no deck" and re.search(r"sheeted|loosed|furled|\bset\b|braced|rating",m[k])]
    print(where,"asked",len(Q),"differ",len(d),[(k,m[k][:90],p[k][:90]) for k in d][:6],"\n   answered with a sail's state:",tell[:8],"\n   refused no deck",sum(v=="no deck" for v in m.values()),flush=True)
# ---- sf1.py
from hd import *
for ship,first,then in (("cutter","set the topsail","reef the topsail"),("cutter","brace the yards sharp up","tack ship"),("frigate-36","heave to","wear ship"),("frigate-36","set the topsails","reef the topsails")):
    w=new(ship); 
    if ship[0]=="f" and "wear" in then: w.submit("set plain sail"); w.run(1500)
    h=seat(w,[reply("",call("stand_by",until="eight bells"))],loop=True); w.submit("you have the deck"); w.submit("you may work the ship"); w.run(3); r=w.ship.extra["evolutions"]
    a=str(tools.call(w,OFFICER,"submit_order",{"text":first})); c=r._counter; n=len(w.log); b=str(tools.call(w,OFFICER,"submit_order",{"text":then})); I=[i for i in r.instances if i.order>c]; print(ship,"|",a[-60:],"|",b[-150:],"| at the answer:",[(i.evo.id,"waiting" if i.waiting else "at it",i.waiting_for,"wants all hands" if r._want(i).all_hands else "",i.held_up) for i in I][:3])
    h.stand_by("eight bells"); beg=None
    for _ in range(900):
        w.run(1)
        if beg is None and I and not any(i.waiting for i in I): beg=w.clock.tick
        if beg: break
    print("    begun",beg and beg-303 if ship[0]=="c" else beg,"s | log:",[(e.tick,e.kind,e.text[:120]) for e in list(w.log)[n:] if e.kind in("evolution.waiting","crew.all_hands","evolution.manned","agent.resumed","evolution.started")][:6],flush=True)
# ---- sg1.py
# (e) by play: a stranger, a consort, a neutral, a prize, an enemy under false orders come within hail of us; hailed by us; base beside stage. (c) groups; who holds a station by a person
import os,sys; sys.path.insert(0,os.environ["TREE"])
from tests.test_own_company import *
def go(rel):
    w=hove_to_world(); put(w,"Active"); 
    if rel=="consort": under_our_orders(w)
    if rel=="commodore's": put(w,"Medusa","49 20 N 5 30 W"); order(w,'ship "Active": under the orders of the Medusa'); order(w,'ship "Medusa": under the orders of the ship')
    if rel=="prize": order(w,'ship "Active": a prize of the ship')
    w.run(61); a=[e.text[-90:] for e in w.log if e.kind=="sail.within_hail"]; e=w.submit("hail the Active: what ship is that?"); e2=w.submit("hail the Active: whither bound? what news?"); return a,e.text[-150:],e2.text[-200:],w.ship.extra.get("hail_pending") is not None
for r in ("stranger","consort","commodore's","prize"):
    try: print(r,go(r),flush=True)
    except Exception as x: print(r,"RAISE",str(x)[:150])
# (hd.py, i1.py, i2.py and g28.py are in VERDICT-28.md and VERDICT-26.md)
# ---- ta1.py
# a ship asleep far off, by every road: in port, coming in from sea, a course run out; seated or not, her captain paused, silent, lent, stood down
import os,sys; sys.path.insert(0,os.environ["TREE"])
from tests.test_captain import *
from tests.test_crews import hove_to_world
from tests.test_brains import put
from freesail.world import crews as K
def go(*a,**k):
    try: go_(*a,**k)
    except Exception as x: print(a[0],a[3],a[4],'RAISE',type(x).__name__,str(x)[:150],flush=True)
def go_(lab,desc,at,intent,how,hours,port="brest",empty=False,nation="britain"):
    w=hove_to_world(); P=w.ports.ports; at=P[port].anchorage.position if at is None else at
    v=put(w,desc,nation,at,("bound for Falmouth" if "Falmouth" in intent[-9:] or "Falmouth" in lab else "bound for Brest"),intent,name="Nancy"); m0={k:dict(p.market.net_sold) for k,p in P.items()}; h=c=None
    if how!="unseated":
        _,c=K.station_world(w,"Nancy"); h=Harness(c,captain(SamplingPolicy.in_lockstep(600,"urgent"),10**6,world=c),Fake([reply("")],loop=True),save=lambda *a:None); h.model_name,h.door="the fake","runner"; h.start(); w.run(60)
        if how=="paused": h.pause("a test")
        elif how=="lent": tools_mod.call(c,CAPTAIN,"hand_over",{"note":"x"})
        elif how=="silent": h._lose_deck("silent","no reply for an hour")
        elif how=="stood down": h.door_act("stand_down","x","its own word")
    if empty: v.plan=[]
    p0=v.position; when=None; tr=None
    for i in range(hours*6):
        w.run(600)
        if tr is None and {k:dict(p.market.net_sold) for k,p in P.items()}!=m0: tr=i*10
        if v.done or v not in w.vessels.vessels: when=i*10; break
    d=K.bearing_and_distance(p0,v.position)[1]/1852
    print(f"{lab:10} {intent[:44]:44} {how:10} | in the world {when is None} {'' if when is None else 'gone at min '+str(when)} | traded {'no' if tr is None else 'at min '+str(tr)} | state {v.brain.state} plan {str(v.plan[:1])[:30]} moved {d:.1f} nm | done? {v.brain.intent.done}",[x[1][:80] for x in v.story][-1:],flush=True)
HOW=sys.argv[2].split(",")
for how in HOW:
  if sys.argv[1]=="port":
    for i in ("trade 40 tons of tin from Falmouth to Brest","bound for Brest"): go("in port","merchant brig",None,i,how,16)
    go("home","merchant brig",None,"home to Brest",how,8)
    go("letter","cutter",None,"carry this letter to Brest",how,8)
    go("Falmouth","merchant brig",None,"bound for Falmouth",how,8,port="falmouth")
  else:
    go("from sea","merchant brig","49 50 N 5 10 W","bound for Falmouth",how,20)
    go("from sea","merchant brig","49 50 N 5 10 W","trade 40 tons of tin from Brest to Falmouth",how,26)
    go("run out","merchant brig","49 00 N 6 20 W","bound for Falmouth",how,3,empty=True)
    go("cruise","brig-sloop","49 00 N 6 20 W","cruise off the Lizard within 20 miles",how,8)
# ---- ta2.py
import os,sys; sys.path.insert(0,os.environ["TREE"])
from tests.test_captain import *
from tests.test_crews import hove_to_world
from tests.test_brains import put
from freesail.world import crews as K
def tr(how,at=None,port="falmouth",intent="bound for Falmouth",n=20):
    w=hove_to_world(); P=w.ports.ports; at=P[port].anchorage.position if at is None else at; v=put(w,"merchant brig","britain",at,intent if intent.startswith("bound") else "bound for Falmouth",intent,name="Nancy"); c=None
    if how!="unseated":
        _,c=K.station_world(w,"Nancy"); h=Harness(c,captain(SamplingPolicy.in_lockstep(600,"urgent"),10**6,world=c),Fake([reply("")],loop=True),save=lambda *a:None); h.model_name,h.door="the fake","runner"; h.start(); w.run(60)
        if how=="paused": h.pause("a test")
    p0=v.position; out=[]
    for i in range(n):
        w.run(1500); out.append((round((i+1)*25/60,1),v.brain.state,str(v.plan[:1])[2:42],round(K.bearing_and_distance(p0,v.position)[1]/1852,1),round(v.speed_kn,1),v.detail))
        if v.done: out.append("GONE"); break
    print("==",how,port,intent); [print("   ",x) for x in out[:1]+[y for a,y in zip(out,out[1:]) if y[1:3]!=a[1:3] or y=="GONE"]+out[-2:]]
    print("   her log:",[(e.tick,e.text[:130]) for e in c.log if e.kind.startswith(("ship.","captain.","agent.pa","land","danger"))][-5:] if c else "",flush=True)
for how in ("unseated","paused","awake"): tr(how)
# ---- ta3.py
# saved while her captain is paused, far off; three roads; twelve hours on; then resumed; then stood down
import os,sys; sys.path.insert(0,os.environ["TREE"]); import json,pathlib,tempfile
from tests.test_captain import *
from tests.test_crews import hove_to_world
from freesail.world import crews as K
from freesail.core import replay
from freesail.api.session import ship_factory
w=hove_to_world(); b=w.ports.ports["brest"].anchorage.position; e=w.world_order(f'ship: a merchant brig "Nancy" of Britain at {b.lat_deg:.4f} N {abs(b.lon_deg):.4f} W, bound for Brest'); print(e.data.get("result"),e.text[:100]); print(w.world_order('ship "Nancy": intent trade 40 tons of tin from Falmouth to Brest').data.get("result"))
v=w.vessels.find("Nancy"); _,c=K.station_world(w,"Nancy"); h=Harness(c,captain(SamplingPolicy.in_lockstep(600,"urgent"),10**6,world=c),Fake([reply("")],loop=True),save=lambda *a:None); h.model_name,h.door="the fake","runner"; h.start(); w.run(60); h.pause("a test"); w.run(3600)
p=pathlib.Path(tempfile.mkdtemp())/"g.json"; replay.save_to_file(w,p); d=json.load(open(p))
def st(w): v=w.vessels.find("Nancy"); return None if v is None else (v.done,v.brain.state,str(v.plan[:1])[:22],w.ports.ports["brest"].market.net_sold.get("tin"),v.crew.captain.stand_in,v.crew.captain.seated)
print("saved",st(w)); w.run(14*3600); print("played on",st(w))
for road in ("checkpoint","acts","transcript"):
    try:
        g=replay.load_report(p,ship_factory)[0] if road=="checkpoint" else replay.replay(json.loads(json.dumps(d)),ship_factory,road=replay.BY_ACTS if road=="acts" else replay.BY_TRANSCRIPT); a=st(g); g.run(14*3600); print(road,a,"->",st(g),flush=True)
    except Exception as x: print(road,"ERR",type(x).__name__,str(x)[:200])
h.door_act("stand_down","gone","the owner"); w.run(14*3600); print("stood down for good",st(w),[x[1][:80] for x in v.story][-1:])
```
