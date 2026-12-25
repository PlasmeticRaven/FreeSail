# The reader's twenty-eighth verdict: the officer told that the hands are too few, the delta (carried fault 368, 82458458)

Read and played on the stage 51b8f96e (tree 9e2f1a6c), beside cb961caf, which I read for VERDICT-25, on Python 3.11.18. OBSERVED unless I say READ. The officers were stand-ins; no model was called and no agent program started.

**PASS: no must, no should, three mays.** The must is closed and should 1 is as said.

## The must

The cutter's officer, two orders waiting for hands, then:

| | |
|---|---|
| another model seated at the station | woken by nothing of it, no "Your order"; the work's own lines are in the log |
| the same model seated again after standing down | nothing of it either: the order ended with that seating |
| the captain takes the deck back and gives it again | told at 481 and 771, as if it had been kept: the same officer, the same orders |

## Should 1

"set the mainsail", "brace the yards square", "brace the yards sharp up", in the cutter. The third answer: "It waits its turn behind 'brace the square sail yard'." Then the officer is woken at 481 (the second order's hands have come), at 512 ("There are not the hands for your order: …") and at 529 (they have come). It is the same standing by for eight bells, a glass or an urgent event. A captain asleep below is not woken.

## Untold, or told twice?

Random orders to an officer in six ships, by day and by night, each followed for as long as the game ran: 214 made work.

| told in the answer | what came of it | |
|---|---|---|
| "Not hands enough …" | it stood short of hands | 54 |
| "It waits its turn …" | its turn came and the hands were there | 84 |
| "It waits its turn …" | its turn came and they were not: told then, once each | 7 |
| nothing | begun at once, never short | 69 |

- **Untold: none.** No order that stood for want of hands went unsaid.
- **Twice: none** for one order.
- **False: none.** Nothing said to wait was begun at once.
- Run again to look at the wakes, six of the lines meant for the officer ended no stand-by with those words. Four came when the officer was awake and not standing by; at two, another line (she would not go about, or wear) woke the officer at the same look. A line that comes to an officer who is awake is in the log for the next turn.

The owner's word, *told before the yards stop rather than after*: for work whose turn has not come, the officer hears it at the second its turn comes, before anything of it is begun.

## The roads

The three orders saved at 100, 190, 300 and 520 ticks: by checkpoint, transcript and acts, the same lines to the officer at the same ticks each time.

## Planted faults, in copies (the tests of `test_officer` on hands)

| planted | |
|---|---|
| every piece of an order wakes the officer | caught, 2 fail |
| hands that come while the call is on its way passed over | caught |
| "taken in turn" said as "for it yet" | caught |
| the next at the station told of it | caught |
| not told at its turn | caught |
| the answer silent of the turn | caught |
| **an order's hands wake every station that stands by** | **not caught** |
| told again at its turn, though told in the answer | not caught; I saw no scene it changes |
| "Part of it waits its turn" unsaid | not caught |

So the four tests I asked for fail as said, but for one of the four pieces, May 1.

## MAY

1. **The seventh plant is real.** With a master also standing by in the frigate, the master is woken by "Your order that waited for hands is in hand", which the officer gave. The code is right; a second station in the relief's test would hold it.
2. The words "Part of it waits its turn behind …" have no test.
3. A person at the officer's seat is still told nothing with the answer (my last May).

## Tests run

`tests/test_officer.py` whole, with the slow: 84 passed. **Truth 7-905:** `tests/test_replies_placed.py` whole, with the slow, on this stage: 37 passed, none failed, in five minutes. So its failure at the builder's was not seen here.

**Not checked:** a whole suite; Windows; the builder's other sixteen files; another ship's officer (read in VERDICT-25 for the wake); a save made at c8a82e03, whose mark had another shape. No consent file is touched.

## The probes

```python
# ---- hd.py
import os,sys; R=os.environ["TREE"]; sys.path.insert(0,R)
from freesail.api.session import make_world,ship_factory
from freesail.agents import tools,Harness,Fake,SamplingPolicy,call,reply
from freesail.agents.agent import officer,captain,OFFICER,CAPTAIN
from freesail.core import replay
def seat(w,script=None,mk=officer,every=1800,loop=False):
    h=Harness(w,mk(SamplingPolicy.in_lockstep(every),world=w),Fake(script or ["Aye."]+[""]*400),save=lambda *a:None); h.model_name,h.door="the fake","runner"; h.start(); return h
def new(ship,run=300): w=make_world(7,f"data/ships/{ship}.yaml"); w.run(run); return w
SHIPS=("frigate-36","merchant-brig","cutter","topsail-schooner","lugger","xebec")
FEW=lambda t:"ands enough" in t
def tail(a): 
    i=min([x for x in (a.find("Not hands"),a.find("There are few hands")) if x>=0] or [len(a)]); return a[i:]
# ---- hd3.py
from hd import *
import pathlib,json,tempfile
st=lambda u: reply("",call("stand_by",until=u)); od=lambda *t: reply("",*[call("submit_order",text=x) for x in t])
K=("evolution.manned","agent.resumed","agent.stood_by","agent.stopped","agent.deck")
def lines(w,n=0): return [(e.tick,e.kind,e.text[:210]) for e in list(w.log)[n:] if e.kind in K]
A=od("sound the well","set the mainsail"); B=od("set the topgallants","brace the yards square")
def scene(until,mk=officer,ship="cutter",more=None):
    w=new(ship); h=seat(w,[st("eight bells"),A,B]+(more or [st(until)])+[st("four hours")]*40,mk=mk,every=60)
    if mk is officer: w.submit("you have the deck")
    return w,h
def answers(h):
    import re; s=json.dumps([t.content for t in h.turns],default=str); return re.findall(r"Not hands enough on deck[^\"\\]*",s)[:3]
if __name__=="__main__":
    for u in ("eight bells","a glass","ten minutes","a notable event","an urgent event","four hours"):
        w,h=scene(u); w.run(1200); print("==",u,"| told",answers(h)[:2]); [print("   ",x) for x in lines(w)[5:12]]
    print("== asleep (a captain)")
    w=new("cutter"); h=seat(w,[A,B,st("asleep below until called")]+[st("four hours")]*40,mk=captain,every=60); p=w.stations.holder(CAPTAIN); w.needs.take_in_hand(p); p.needs.awake_h=30.0; w.run(1200); print(answers(h)[:2],repr(p.needs.asleep),h.agent.state); [print("   ",x) for x in lines(w)]
    print("== belayed before the hands come"); w,h=scene("eight bells",more=[od("belay the topgallants"),st("eight bells")]); w.run(1200); [print("   ",x) for x in lines(w)[4:12]]
    print("== officer relieved before the hands come"); w,h=scene("eight bells"); w.run(30); print("  waiting",[i.evo.id for i in w.ship.extra["evolutions"].instances if i.waiting]); w.submit("stand down the officer"); w.run(2); h.reseat(Fake([st("eight bells")]*40),identity="model-B",door="api"); n=len(w.log); w.run(900); [print("   ",x) for x in lines(w,n)]
    print("== the captain takes the deck back"); w,h=scene("eight bells"); w.run(30); w.submit("I have the deck"); n=len(w.log); w.run(900); [print("   ",x) for x in lines(w,n)[:6]]
    print("== the player's own order after his"); w,h=scene("eight bells"); w.run(20); n=len(w.log); w.submit("furl the topgallants"); w.run(900); [print("   ",x) for x in lines(w,n)[:6]]
# ---- i1.py
# random orders by an officer; each followed to its beginning: told in the answer, told at its turn, told that hands came; untold, twice, false
from hd import *
import random,collections
exec([l for l in open(os.path.join(os.path.dirname(__file__),"hd2.py")) if l.startswith("O=")][0])
T=collections.Counter(); ex=collections.defaultdict(list); seed=int(sys.argv[1])
for ship in SHIPS:
    for night in (0,1):
        rnd=random.Random(f"{seed}{ship}{night}"); w=new(ship); h=seat(w,[reply("",call("stand_by",until="eight bells"))],loop=True); 
        from freesail.agents import Fake as FK
        h.model.loop=True if hasattr(h.model,"loop") else None
        w.submit("you have the deck"); w.submit("you may work the ship"); w.run(3+3600*11*night); R_=w.ship.extra["evolutions"]; rec={}
        for k in range(22):
            o=rnd.choice(O); c0=R_._counter; a=str(tools.call(w,OFFICER,"submit_order",{"text":o})); ins=[i for i in R_.instances if i.order>c0]; t=w.clock.tick
            if "not carried" not in a and ins:
                g=ins[0].given; rec[g]=dict(ship=ship,o=o,a=a,t=t,ids=[i.order for i in ins],subs={(i.evo.id,i.subject_id) for i in ins},few=FEW(a),turn="aits its turn behind" in a,late=0,lines=[],came=0,start=None,n=len(w.log),allh="all hands" in a.lower())
            if not h.agent.standing_by:
                try: h.stand_by("eight bells")
                except Exception as x: pass
            for _ in range(rnd.choice((1,3,30,120))):
                w.run(1); live={i.order:i for i in R_.instances}
                for g,r in rec.items():
                    if r["start"] is None and not any(live[j].waiting for j in r["ids"] if j in live): r["start"]=w.clock.tick
                    for j in r["ids"]:
                        i=live.get(j)
                        if i is not None and i.waiting and "ands enough" in str(getattr(i,"wait_line","") or "") and "behind" not in str(i.wait_line): r["lines"].append(w.clock.tick)
        tl=[e for e in w.log if (e.data or {}).get("told")]; T["lines told: few at turn"]+=sum(e.kind=="evolution.waiting" for e in tl); T["lines told: come"]+=sum(e.kind=="evolution.manned" for e in tl)
        res=[e for e in w.log if e.kind=="agent.resumed" and ("not the hands for" in e.text or "for hands is in hand" in e.text)]; T["wakes few"]+=sum("not the hands" in e.text for e in res); T["wakes come"]+=sum("is in hand" in e.text for e in res)
        for g,r in rec.items():
            want=[e for e in tl if e.kind=="evolution.waiting" and e.tick>=r["t"] and any((e.data.get("evolution"),e.data.get("subject"))==s for s in r["subs"])]; short=bool(r["lines"])
            key=("in the answer" if r["few"] else "waits its turn" if r["turn"] else "nothing said","stood short of hands" if short else "never short","begun at once" if r["start"] is not None and r["start"]-r["t"]<=1 else "stood")
            T[key]+=1; ex[key].append((ship,night,r["o"],r["a"][-120:],"lines told",[(e.tick-r["t"],e.text[:110]) for e in want][:3],[e.text[:130] for e in list(w.log)[r["n"]:r["n"]+6] if e.kind=="evolution.waiting"][:2],"start",r["start"] and r["start"]-r["t"]))
for k,v in sorted(T.items(),key=str): print(v,k)
for k in ex:
    if (k[0]=="nothing said" and k[1]=="stood short of hands") or (k[0]!="nothing said" and k[2]=="begun at once") or (k[0]=="waits its turn" and k[1]=="stood short of hands") or (k[0]=="nothing said" and k[2]=="stood"):
        print("##",k); [print("    ",x) for x in ex[k][:7]]
# ---- i2.py
from hd3 import *
def show(w,n,k=7): [print("   ",x) for x in lines(w,n)[:k]]
three=[od("set the mainsail"),od("brace the yards square"),od("brace the yards sharp up"),st("eight bells")]
def sc():
    w=new("cutter"); h=seat(w,[st("eight bells"),od("sound the well","set the mainsail"),od("set the topgallants","brace the yards square")]+[st("eight bells")]*60,every=60); w.submit("you have the deck"); return w,h
print("== plain"); w,h=sc(); w.run(1200); show(w,0,14)
print("== another model seated"); w,h=sc(); w.run(30); w.submit("stand down the officer"); w.run(2); h.reseat(Fake([st("eight bells")]*40),identity="model-B",door="api"); n=len(w.log); w.submit("you have the deck"); w.run(900); show(w,n); print("   manned lines",sum(e.kind=="evolution.manned" for e in w.log),"the work's own",[e.text[:80] for e in list(w.log)[n:] if "topgallant" in e.text][:3])
print("== the same model seated again"); w,h=sc(); w.run(30); idn=getattr(h.agent,"identity",None); h.door_act("stand_down","to rest","its own word"); h.reseat(Fake([st("eight bells")]*40),identity=idn or "the same",door="runner"); n=len(w.log); w.submit("you have the deck"); w.run(900); show(w,n)
print("== the deck taken back, and given again"); w,h=sc(); w.run(30); w.submit("I have the deck"); w.run(20); w.submit("you have the deck"); n=len(w.log); w.run(900); show(w,n)
print("== the officer paused and resumed"); w,h=sc(); w.run(30); print(w.submit("pause the officer").text[:80]); w.run(20); print(w.submit("resume the officer").text[:80]); n=len(w.log); w.run(900); show(w,n)
print("== the third behind the second, at every wait"); 
for u in ("eight bells","a glass","an urgent event","asleep below until called"):
    from freesail.agents.agent import captain as cp
    w=new("cutter"); h=seat(w,([] if "asleep" in globals().get("u","") else [st("eight bells")])+[od("set the mainsail"),od("brace the yards square"),od("brace the yards sharp up")]+[st(u)]*60,every=60,mk=cp if "asleep" in u else officer)
    if "asleep" in u: p=w.stations.holder(CAPTAIN); w.needs.take_in_hand(p); p.needs.awake_h=30.0
    else: w.submit("you have the deck")
    w.run(1200); print(u); show(w,0,12)
print("== roads, the third order's turn"); d=pathlib.Path(tempfile.mkdtemp())
u=""
for T0 in (100,190,300,520):
    w=new("cutter"); h=seat(w,([] if "asleep" in globals().get("u","") else [st("eight bells")])+[od("set the mainsail"),od("brace the yards square"),od("brace the yards sharp up")]+[st("eight bells")]*60,every=60); w.submit("you have the deck"); w.run(T0); p=replay.save_to_file(w,d/f"b{T0}.json"); data=json.load(open(p)); m=[e for e in w.log]; w.run(400); f=lambda g:[(e.tick,e.kind,e.text,str(e.data.get("told"))) for e in g.log if (e.data or {}).get("told")]; out={}
    for road in ("checkpoint","transcript","acts"):
        c=replay.load_report(p,ship_factory)[0] if road=="checkpoint" else replay.replay(json.loads(json.dumps(data)),ship_factory,road=replay.BY_ACTS if road=="acts" else replay.BY_TRANSCRIPT); c.run(400); out[road]=(f(c)==f(w),len(f(c)),len(f(w)))
    print("  ",T0,out,flush=True)
# ---- i3.py
exec(open(os.path.join(os.path.dirname(__file__),"i1.py")).read().split("for ship in SHIPS:")[0]) if False else None
from hd import *
import random
exec([l for l in open(os.path.join(os.path.dirname(__file__),"hd2.py")) if l.startswith("O=")][0])
seed=int(sys.argv[1])
for ship in SHIPS:
    for night in (0,1):
        rnd=random.Random(f"{seed}{ship}{night}"); w=new(ship); h=seat(w,[reply("",call("stand_by",until="eight bells"))],loop=True); w.submit("you have the deck"); w.submit("you may work the ship"); w.run(3+3600*11*night); sb={}
        for k in range(22):
            a=str(tools.call(w,OFFICER,"submit_order",{"text":rnd.choice(O)}))
            if not h.agent.standing_by:
                try: h.stand_by("eight bells")
                except Exception as x: pass
            for _ in range(rnd.choice((1,3,30,120))): sb[w.clock.tick+1]=(h.agent.state,h.agent.stand_by and h.agent.stand_by.words); w.run(1)
        for e in w.log:
            if (e.data or {}).get("told"):
                r=[x.text[:170] for x in w.log if x.kind=="agent.resumed" and e.tick<=x.tick<=e.tick+1]
                if not any("hands for" in x or "for hands" in x for x in r): print(ship,night,e.tick,e.kind,e.text[:80],"| before:",sb.get(e.tick),"| resumed:",r,"| state now",h.agent.state,flush=True)
print("done")
# ---- i4.py
from hd3 import *
from freesail.agents.agent import captain as cp
for ship in ("cutter","frigate-36"):
    w=new(ship); 
    if ship=="frigate-36": w.submit("set plain sail"); w.run(600)
    first=["set the mainsail","brace the yards square","brace the yards sharp up"] if ship=="cutter" else ["reef the topsails","brace the main yards square","brace the mizen yards square"]
    h=seat(w,[st("eight bells")]+[od(x) for x in first]+[st("eight bells")]*60,every=60); w.submit("you have the deck"); n=len(w.log); w.run(1500); print(ship); [print("  ",x[0],x[2][:150]) for x in lines(w,n) if x[1]=="agent.resumed"]
print("two stations: the master stands by; the officer's hands come")
import freesail.agents.agent as AG
w=new("frigate-36"); w.submit("set plain sail"); w.run(600); h=seat(w,[st("eight bells")]+[od(x) for x in first]+[st("eight bells")]*60,every=60); m=seat(w,[st("eight bells")]*60,mk=AG.master,every=60); w.submit("you have the deck"); n=len(w.log); w.run(1500); [print("  ",x[0],x[2][:150]) for x in lines(w,n) if x[1]=="agent.resumed"]
# hd2.py: O=["set the topgallants","furl the topgallants","set the royals","furl the royals","set the mainsail","furl the mainsail","brace the yards square","brace the yards sharp up","brace the fore yards square","brace the main yards sharp up","reef the topsails","shake out the reefs","set the jib","take in the jib","set the foresail","furl the foresail","sound the well","trim sails","tack ship","wear ship","set the spanker","brail up the spanker","set plain sail","heave to","fill away","clew up the courses","set the staysails","heave the lead","pump ship"]
```
