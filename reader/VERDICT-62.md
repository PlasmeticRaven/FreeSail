# Verdict 62: package 148's long line (0baa27271)

**0baa27271d3cf5bf3a9a37b49c601fdb40f4f710: PASS. No must by my reading. Two shoulds, both on the
director's stand-down (carried fault 519): I would have them in before it merges.**

Read by the doors, second reader, against its base on the trunk, 72cafa08a. Python 3.11. Every model is
a stand-in.

## The owner's sentence (by program)

- **`codex.HELD_STAND_BY_WORDS` is in entry 506 of the trunk word for word,** the clause of 1 January with
  it, once. The same words are in `docs/agents/Harness.md`.
- The director's two sentences (`DIRECTORS_LAST_WORD_WORDS`, `DIRECTORS_LAST_WORD_DONE`) stand in the
  trunk's page too, before and after the reason.
- **The clause is true:** its new test ends a call that is really held, by the owner's exit and by the
  director's stand-down, each with the owner's own sentence, the station still held. I read it with the
  fault of the last one in mind: it checks the words, and is not green for another reason.
- My two shoulds (eight bells; more than 190 words) are in as I gave them.

## SHOULD 1: said twice, the director's order cuts the last word short

OBSERVED. `unseat: officer, <reason>`: "Held for the station's last word". The station is told that it may
write in its journal. Before it has, the director gives the order again with other words: **"Done", and it
is stood down at once.** Its note is then refused: "The station is released". That is the thing 519 was
made to end. The director has been told that the order is held, so it has no need to repeat it; but a
model does repeat.

Least mend, tried (the second order is answered "Held" as the first, and the note is written). In
`Desk.director_stands_down`, before the stations are asked:

```python
root = world_of(world)
for waits in self._stand_downs:
    if waits["world"]() is root and any(
        s.director_seat in keys and not s.released for s in waits["seats"]
    ):
        return True  # said already, and waiting for its last word: not cut short
```

(with `if keys and why` kept for the asking that follows).

## SHOULD 2: the clock goes on though the owner has paused it

OBSERVED. The clock runs, the director's order holds it, and the owner then pauses the game
(`driver.hold`). When the last word is done the clock **starts by itself**: the desk remembers that it ran
when the order came, and not that the owner has held it since. It asks for a pause within those two
minutes at most, on a clock that stands already; but an owner who pauses and leaves comes back to a game
that went on. Least mend, not tried: a hold by anyone else while a stand-down waits clears its "ran".

## 519 by the doors (OBSERVED)

- **The bridge:** told, writes, is told that it is stood down, and is. Two stations of another ship are
  each told, and the order is given once.
- **The API door:** stood down at the order with its reason, and no last word, as the page says. One
  seat by each door on one ship: the one at the bridge is told, the order waits for it, and both go.
- **A leaving while it is asked** (`opt_out` for good, the token, `stand_down`) is the model's own in
  the log, and the director's order comes after it.
- **The owner's own `world: unseat:` in the wait** ends it at once. The owner has the last say.
- **The game ended in the wait:** the station is not asked twice. It keeps the director's sentence.
- **Replays:** each of these gives the play's log by transcript and by acts, but for 577's fault (two
  seats of one model in one other ship, by the transcript).
- **EDGE:** a game saved in the wait holds no trace of the order. Opened, the seat is held and the
  director has to say it again.

## 526: `seat again`, and consent (OBSERVED)

- **A model that has left is never started again.** I had its word come LATE, after its session had
  dropped: the token and `opt_out` for good, each before the minute's look, after it, and after `seat
  again` itself. All six: refused, and the seat is over within the minute. A door that asks is then put
  to the consent question, or refused where it left for good.
- **The record is read again:** a no since, a conditional yes, and no record are each refused. A yes with
  no drill is taken, as `seat:` takes it.
- Left at one station, it is not seated at another by `world: seat:` either.
- **The owner's purse:** the API door is refused outside a kept seat's budget, in words that name the
  order that mends it.

## What ran

Seventeen test files, slow in: **740 passed**, none failed. No program of any maker was started by them.

## Not checked

The whole suite; Windows; the harbour's page in a browser; the hours of a seat and a person's voice
beyond the tests named; this line joined with package 152's. 564's successor I passed in VERDICT-59 and
did not read again.

## Probes

The words:

```python
import sys,re; T=sys.argv[1]; sys.path.insert(0,T)
from freesail.agents import codex, remote as R
W=" ".join(codex.HELD_STAND_BY_WORDS.split()); n=lambda s:" ".join(s.replace("*","").split())
e=[l for l in open("<scratch>/tmp/cf.md") if l.startswith("506.")][0]; e=n(e); h=n(open(T+"/docs/agents/Harness.md").read())
print("whole in 506:",W in e,"| in Harness.md:",W in h)
C="a last word asked of you before the game is ended or your station stood down,"
print("clause in 506:",C in e, "| once in the constant:",W.count(C)); i=e.rfind("At this door a stand-by is one call")
print("506's sentence(s):",[e[m.start():m.start()+len(W)+10] for m in re.finditer("At this door a stand-by is one call",e)])
r=n(open("<scratch>/tmp/cf.md").read()); 
for k in ("DIRECTORS_LAST_WORD_WORDS","DIRECTORS_LAST_WORD_DONE"):
    parts=[p.strip(" :.") for p in getattr(R,k).split("{reason}")]; print(k,"its parts on the trunk's entry:",[p in r for p in parts])
```

The wait, and what meets it:

```python
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]; C=sys.argv[2:]
import tempfile, pathlib, json, threading, time
from test_directors_last_word import Under, ORDER, REASON, KEY, OFFICER, WEIGHTS, D, remote, seats, director_seats, replay, ship_factory
from freesail.agents.agent import OPT_OUT_TOKEN
new=lambda b="20 samples": Under(pathlib.Path(tempfile.mkdtemp()),b)
def bg(u): 
    got=[]; t=threading.Thread(target=lambda: got.append(u.b.serve("stand_by",{"until":"eight bells"})),daemon=True); t.start(); time.sleep(1.2); return got,t
def log(u,k): return [(e.kind,e.text[:130]) for e in list(u.g.world.log)[k:] if e.kind.startswith(("agent.","world.order"))]
def roads(u):
    d=json.loads(json.dumps(u.g.world.save())); out=[]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try: c=replay.replay(d,ship_factory,road=r); out.append(c.log.digest()==u.g.world.log.digest())
        except Exception as e: out.append(repr(e)[:120])
    return out
def on(n): return not C or n in C
if on("repeat"):
    u=new(); got,t=bg(u); k=len(u.g.world.log); print("a. first:",u.direct()[:60]); t.join(10); print("   told:",got[0][:70]); r=u.direct("unseat: officer, be quick"); print("   the director says it again before its journal:",r[:150],"| released",u.h.agent.released); print("   its journal then:",u.b.serve("journal",{"note":"My last note."})[:170]); print("  ",log(u,k)); u.desk.tend_stand_downs(); print("   stand downs left",len(u.desk._stand_downs),"roads",roads(u))
if on("pause"):
    u=new(); got,t=bg(u); u.g.driver.go(); print("b. runs",u.g.driver.running); u.direct(); print("   held:",u.g.driver.running); u.g.driver.hold(); print("   the owner pauses himself"); t.join(10); u.b.wait=2.0; u.b.serve("stand_by",{"until":"eight bells"}); u.desk.tend_stand_downs(); print("   released",u.h.agent.released,"| the clock after:",u.g.driver.running); u.g.driver.hold()
if on("go"):
    u=new(); got,t=bg(u); u.g.driver.go(); u.direct(); u.g.driver.go(); print("c. the owner starts the clock in the wait: runs",u.g.driver.running); u.g.driver.hold()
if on("end"):
    u=new(); got,t=bg(u); k=len(u.g.world.log); w=u.g.world; u.direct(); t.join(10); from freesail.ui import server; server.LAST_WORDS_WAIT_S=0.3
    try: n=u.desk.ask_last_word(); print("d. the owner ends the game in the wait; asked of",n,"waited for",u.desk.last_words_awaited())
    except Exception as e: print(repr(e))
    x=u.b.serve("journal",{"note":"x"})[:100]; u.b.wait=2.0; y=u.b.serve("stand_by",{"until":"eight bells"}); print("   it comes back:",y[:200]); r=u.g.http.post("/api/harbour/end",json={"lose_unsaved":True}); print("   end",r.status_code,log(u,k)); u.desk.tend_stand_downs()
if on("leave"):
    for call,a in (("opt_out",{"reason":"Enough.","final":True}),("stand_down",{"note":"All well."}),("say",{"text":OPT_OUT_TOKEN})):
        u=new(); got,t=bg(u); k=len(u.g.world.log); u.direct(); t.join(10); u.b.wait=0.0; print("e.",call,"->",u.b.serve(call,a)[:110]); u.desk.tend_stand_downs(); u.g.driver.tick(61); print("  ",log(u,k),"| seats",list(director_seats(u.g.world)),"book",seats.ended_seats(u.g.world)); print("   seat again:",u.direct("seat again: officer")[:170]); print("   a new seat:",u.direct(f"seat: {WEIGHTS} as officer for 5 samples")[:200],"| roads",roads(u))
if on("save"):
    u=new(); got,t=bg(u); u.direct(); t.join(10); d=json.loads(json.dumps(u.g.world.save())); c=replay.replay(d,ship_factory,road=replay.BY_TRANSCRIPT); print("f. saved in the wait: log same",c.log.digest()==u.g.world.log.digest(),"| the seat held still",list(director_seats(c)),"| world orders",[o.get("order") for o in d.get("world_orders",[])][-2:], "| the director's log says:",u.seat_log()[-2:])
if on("owner"):
    u=new(); got,t=bg(u); k=len(u.g.world.log); u.direct(); t.join(10)
    with u.g.driver.lock: e=u.g.world.world_order("unseat: officer","the owner at the console"); print("g. the owner's own unseat in the wait:",e.text[:120])
    u.desk.tend_stand_downs(); print("  ",log(u,k),"| clock",u.g.driver.running,"| roads",roads(u))
if on("elsewhere"):
    u=new(); 
    for how in ("opt_out","for good"):
        u=new(); u.b.wait=0.0; u.b.serve("opt_out",{"reason":"x","final":how=="for good"}); u.g.driver.tick(61)
        print("h. left",how,"at the officer's; the director seats it as watcher:",u.direct(f"seat: {WEIGHTS} as watcher for 5 samples")[:230]); print("   and the owner's own line:",u.g.world.world_order(f"seat: {WEIGHTS} as watcher for 5 samples","the owner").text[:230])
```

Another ship, and the API door (with the head of VERDICT-58's second script):

```python
import sys; A=sys.argv; sys.argv=[A[0],A[1],"none"]; exec(open("<scratch>/off/us2.py").read().split('if "one" in C')[0]); C=A[2:]
from freesail.agents.agent import OPT_OUT_TOKEN
import threading, time
def ships(name,seats,doors,order,models=None):
    tmp=pathlib.Path(tempfile.mkdtemp()); w=H.granted_world(tmp,models=(H.WEIGHTS,),seats=4,in_voyage=8); put_x(w); w.run(61)
    driver=Driver(w,compression=60.0); app=create_app(driver,game="a test",consent_records=w.consent_records_dir,saves_dir=tmp/"s"); B=[]
    http=DoorClient(app).__enter__()
    for (st,ship),door in zip(seats,doors):
        with driver.lock: e=w.world_order(f"seat: {H.WEIGHTS} as {st}{' of '+ship if ship else ''} for 20 samples",source="the director"); assert e.data["result"]=="done",e.text
        c=GameClient("http://localhost:8000",st,http=http,ship=ship)
        if door=="mcp": b=M.Bridge(c,H.WEIGHTS,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); read_whole(b,b.serve("state",{})); b.serve("stand_by",{"until":"eight bells"}); b.wait=20.0; B.append(b)
        else: a=c.station(H.WEIGHTS,door); B.append(c)
    got=[[] for _ in B]; T=[]
    for i,(b,door) in enumerate(zip(B,doors)):
        if door=="mcp": t=threading.Thread(target=lambda i=i,b=b: got[i].append(b.serve("stand_by",{"until":"eight bells"})),daemon=True); t.start(); T.append(t)
    time.sleep(1.5)
    with driver.lock: print(name,"->",D.direct(w,order,by="the director")[:130])
    for t in T: t.join(8)
    for (st,ship),door,g,b in zip(seats,doors,got,B): print("   ",st,ship,door,"told:",(g or ["-"])[0][:110] if door=="mcp" else str(b.turns(wait=0.0).get("words"))[:160])
    for b,door in zip(B,doors):
        if door=="mcp": print("    then:",b.serve("stand_by",{"until":"eight bells"})[:190])
    driver.desk.tend_stand_downs(); print("    seats left",list(director_seats(w)),"| clock waits",len(driver.desk._stand_downs)); driver.tick(120); report(name,w)
X=[("captain","X"),("lookout","X")]
ships("two seats in another ship, both by the bridge",X,["mcp","mcp"],"unseat: X, her part is over")
ships("one by the bridge, one by the API door",X,["mcp","api"],"unseat: X, her part is over")
ships("the API door alone",X[:1],["api"],"unseat: X, her part is over")
```

A dropped seat, and a word that comes late:

```python
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
src=open("<scratch>/off/k2.py").read().split('if on("repeat")')[0]; exec(src)
from freesail.agents import consent
from freesail.agents.remote import GameClient, GameError, Reply
from freesail.agents.model import ToolCall
def dropped(after=61):
    u=new(); u.b.wait=0.0; u.b.close(); 
    if after: u.g.driver.tick(after)
    return u
def rec(u,v,**k):
    d=u.tmp/"consent"; consent.Record(WEIGHTS,"t","2027-01-01",v,answer="x",**k).write(d)
def ask(u,src="the owner"): e=u.g.world.world_order("seat again: officer",src); return e.data["result"],e.text[:300]
u=dropped(); print("dropped; book:",list(seats.ended_seats(u.g.world)),"| the director's line:",seats.spending_words(u.g.world)[:200]); print("  again:",ask(u)); print("  by the director's own:",dropped().direct("seat again: officer")[:140])
for name,f in {"a no since":lambda u:rec(u,consent.NO),"conditional since":lambda u:rec(u,consent.CONDITIONAL,conditions="c"),"a yes with no drill":lambda u:[x.unlink() for x in (u.tmp/"consent").glob("*")] and rec(u,consent.YES),"the record gone":lambda u:[x.unlink() for x in (u.tmp/"consent").glob("*")]}.items():
    u=dropped(); f(u); print(name,"->",ask(u))
for late,r in (("the token",Reply(text=OPT_OUT_TOKEN)),("for good",Reply(calls=(ToolCall("opt_out",{"reason":"x","final":True}),)))):
  for when in ("before the minute's look","after it","after seat again"):
    u=new(); u.b.wait=0.0; c=u.b.game; key=c.key; u.b.close(); c.key=key
    if when!="before the minute's look": u.g.driver.tick(61)
    if when=="after seat again": ask(u)
    try: a=c.reply(r).get("words")
    except GameError as e: a=(e.status,e.words[:120])
    res=ask(u); print(f"its word comes late, {late}, {when}: {str(a)[:110]} | again: {res} | seats {list(director_seats(u.g.world))}")
    u.g.driver.tick(61); print("     a minute on: seats",list(director_seats(u.g.world)),"book",list(seats.ended_seats(u.g.world)),"| a door asks:",end=" ")
    try: a=GameClient("http://localhost:8000","officer",http=u.g.http).station(WEIGHTS,"mcp"); print(a.get("phase"),str(a.get("words"))[:90])
    except GameError as e: print(e.status,e.words[:110])
u=dropped(); print("the API door for a kept seat:",end=" ")
try: print(GameClient("http://localhost:8000","officer",http=u.g.http).station(WEIGHTS,"api").get("phase"))
except GameError as e: print(e.status,e.words)
```
