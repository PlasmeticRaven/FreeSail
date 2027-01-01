# Verdict 58: an `unseat` given as an input replays by its acts (9c6ef321e, carried fault 564)

**9c6ef321e60099ff82b2ec316d8adaf63e8098ea: PASS. No must. One should, which may be a fault of its
own: the director's own tool has the same fault still, and so has an `unseat` written in a scenario.**

Read as the second reader, by the doors. Each road was played in a small game on the trunk's be0302cb0
and on the hash, saved, and replayed by the transcript and by the acts; the log's digest compared.
Python 3.11; the seats held by the tests' own bridge.

## The roads (OBSERVED: the log replayed by the acts)

| How the seat ends | What the save holds | Trunk | Hash |
|---|---|---|---|
| the owner's `world: unseat:`, with a note | an input | other | **same** |
| the same with no note, in capitals | an input | other | **same** |
| with a `[reason: ...]` | an input | other | **same** |
| the player at the director's seat | an input (`director_order`) | other | **same** |
| a lookout in each of two ships, ours unseated | an input | other | **same** |
| both unseated in one second | two inputs | other | **same** |
| unseated, seated and unseated in one second | three inputs | other | **same** |
| the station's own words in the same second, then unseated | an input | other | **same** |
| **the director's own tool** (a model at the station) | **the director's act** | other | **other** |
| **an `unseat` written in the scenario** | neither; the world does it in its tick | other | **other** |
| the budget spent, at the minute's look | neither; the world does it in its tick | same | same |
| the owner's letting go at the desk | the station's act | same | same |
| `stand down the officer of the watch` | an input (`order`) | same | same |
| an `unseat` that names no seat held | an input | same | same |
| one seat in another ship | an input | same | same |
| two seats in another ship, by either owner's road | an input | same | same |
| her lookout unseated, ours kept | an input | same | same |

So it rights every input it names and disturbs none of the others. In another ship there was nothing to
right: her station's line is in her log and the order's in ours.

- **The harbour's Stop and a door that closes** (READ): neither gives an `unseat`. Both end at the desk
  by the station's own act, the road tried above as the owner's letting go.
- **Package 152's another-game-begun** is not on either tree, so I did not try it.
- **`after_last_word`** (READ): it can never match on the trunk or on this hash. Nothing writes it, and
  it is not in `INPUT_KINDS`, so a save that held it is refused before the replay begins.

## SHOULD: the same for the director's own tool, and for the scenario

This is the fault's other half, and the director's tool is the road a seated director takes. The
commit's words claim inputs alone, so nothing in it is untrue, and it is no worse than the trunk. By
the transcript both roads are right; it is met only where a game is replayed by its acts.

For the tool, a mend I tried (the log is then the same by both roads; I ran no other test on it):

```diff
@@ -759,6 +759,7 @@
     old_notes = OldNotes(data, station_acts)  # whose journal each older note is in
     i = 0
     j = 0
+    given: set[int] = set()
 
     # the other hulls' stations a save of this build holds (package 84, step 8): each hull
     # made in the far shape and her stations restored when the first of them is due, as a
@@ -808,8 +809,26 @@
             and (within is None or station_acts[j].get("station") == within[1])
         ):
             act = station_acts[j]
+            if j in given:
+                if world.station_acts is not None:
+                    world.station_acts.append(dict(act))
+                j += 1
+                continue
             if to_its_release and (act.get("state") or {}).get("agent.state") == "released":
                 break
+            # an `unseat` that is a station's act (the director's tool): what the one it stands
+            # down wrote as it went comes before the order's own line, as for an input
+            first = str((act.get("world_order") or {}).get("text") or "")
+            for name in _unseated_by(world, {"world_order": first}):
+                k = j + 1
+                while (
+                    k < len(station_acts)
+                    and station_acts[k].get("station") == name
+                    and (station_acts[k].get("state") or {}).get("agent.state") != "released"
+                ):
+                    acts_mod.give(world, station_acts[k], driven_station, old_notes, k)
+                    given.add(k)
+                    k += 1
             try:
                 acts_mod.give(world, act, driven_station, old_notes, j)
             except Exception:
```

For the scenario's I tried none.

## Found beside it, the trunk's and not this hash's

Two seats of ONE model in one other ship, replayed by the **transcript**, give another log, on the trunk
and on the hash alike: they part as the second seat is given, before any `unseat`. The replay refuses that order, "The
lookout of X is held by" that very model: it seems to seat the lookout before the order that gives the
seat. By the acts they are
right. I did not look for the cause; it may be worth a number.

## What ran

Nine test files of replays, seats and checkpoints on the hash, without the slow tests: 173 passed, none failed (81 slow ones left out).

## Not checked

The other acts that stand a station down and saves across the two builds (the view's reader has them);
the slow tests; Windows. No agent program, model or outside service was started.

## Probes

(`unseat_scaf` is the commit's own test file, copied so that the trunk could use its scene.)

```python
import sys, json, tempfile, pathlib
T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]; sys.path.append("<scratch>/off")
import unseat_scaf as U
from test_mcp_server import Game
from test_kept_seat import read_whole
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.agents import director as D, consent, mcp_server as M
from freesail.agents.remote import GameClient
from freesail.world.orders import director_seats
def report(name,w):
    d=json.loads(json.dumps(w.save())); out=[]
    play=[(x.tick,x.kind,x.text) for x in w.log.all()]
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try:
            c=replay.replay(d,ship_factory,road=road); got=[(x.tick,x.kind,x.text) for x in c.log.all()]
            same=c.log.digest()==w.log.digest(); ships=True
            for hid,h in w.hulls.items():
                hh=c.hulls.get(hid)
                if hh is not None and h is not w.players and [(x.tick,x.text) for x in h.log.all()]!=[(x.tick,x.text) for x in hh.log.all()]: ships=False
            held=(sorted(director_seats(c))==sorted(director_seats(w)))
            dl=lambda q:[(e.get("tick"),e.get("text")) if isinstance(e,dict) else str(e) for e in getattr(D.log_of(q),"entries",[])]
            out.append((road,"same" if same else "OTHER","her log "+("same" if ships else "OTHER"),"seats "+str(held),"director's log "+str(dl(c)==dl(w))))
            if not same:
                k=next((i for i,(a,b) in enumerate(zip(play,got)) if a!=b),None); out.append(("play",play[k:k+2] if k is not None else len(play),"got",got[k:k+2] if k is not None else len(got)))
        except Exception as e: out.append((road,"RAISED",repr(e)[:200]))
    kinds=[next(k for k in e if k not in("tick","by","source","actor")) for e in d["inputs"]]
    print("##",name,"| inputs:",kinds[-4:],"| acts after unseat:",[ (a["station"],a.get("kind"),a.get("ship")) for a in (d.get("station_acts") or [])][-4:]); [print("   ",str(o)[:420]) for o in out]; sys.stdout.flush()
def case(name,do,**k):
    g,h=U._an_officer_under_a_seat(pathlib.Path(tempfile.mkdtemp())); g.driver.tick(120)
    with g.driver.lock: r=do(g,h)
    print(name,"->",str(getattr(r,"text",r))[:150],"| released",h.agent.released)
    g.driver.tick(180); report(name,g.world)
C=sys.argv[2:] 
def on(n): return not C or n in C
if on("console"): case("the owner's world: line", lambda g,h: g.world.world_order("unseat: officer, the watch is relieved", source="the owner at the console"))
if on("nonote"): case("no note, capitals", lambda g,h: g.world.world_order("Unseat:  officer of the watch", source="the owner at the console"))
if on("reason"): case("with a reason", lambda g,h: g.world.world_order("unseat: officer: enough [reason: he is tired]", source="the director"))
if on("direct"): case("the player at the director's seat", lambda g,h: D.direct(g.world,"unseat: officer, enough",by="the player",road=D.INPUT))
if on("bad"): case("an unseat that names nothing", lambda g,h: g.world.world_order("unseat: lookout", source="the owner"))
if on("letgo"): case("the owner lets it go at the desk", lambda g,h: g.driver.desk.owner_lets_go(g.driver.desk._line_to_let_go(h)))
if on("spent"):
    def sp(g,h): director_seats(g.world)[U.KEY]["budget"]=1; return "budget spent at the minute's look"
    case("spent", sp)
if on("stoodby"): case("unbind", lambda g,h: g.world.submit("stand down the officer of the watch"))
```

```python
import sys; A=sys.argv; sys.argv=[A[0],A[1],"none"]
exec(open("<scratch>/off/us.py").read()); 
C=A[2:]
import test_seat_hook as H
from own_page import DoorClient
from freesail.ui.server import Driver, create_app
def _put(w,*a,**k):
    return None
H.put=_put
def put_x(w):
    D.set_brief(w,"quiet-passage",source="the test")
    e=w.world_order('ship: a merchant brig "X" of Britain at 49 31 N 5 30 W, bound for Falmouth, intent: bound for Falmouth'); assert e.data["result"]=="done",e.text
def two(name, seats, line, own=False, direct=False, tail=180):
    tmp=pathlib.Path(tempfile.mkdtemp()); w=H.granted_world(tmp,models=(H.WEIGHTS,),seats=4,in_voyage=8); put_x(w); w.run(61)
    driver=Driver(w,compression=60.0); app=create_app(driver,game="a test",consent_records=w.consent_records_dir,saves_dir=tmp/"s")
    for st,ship in seats:
        with driver.lock: e=w.world_order(f"seat: {H.WEIGHTS} as {st}{' of '+ship if ship else ''} for 20 samples", source="the director"); assert e.data["result"]=="done", e.text
        with DoorClient(app) as http:
            a=http.post(f"/api/agents/{st}",json={"model_name":H.WEIGHTS,"door":"mcp",**({"ship":ship} if ship else {})}).json(); assert a.get("phase")=="station",a
    with driver.lock: driver.tick(60)
    for l in ([line] if isinstance(line,str) else line):
        with driver.lock: r=D.direct(w,l,by="the player",road=D.INPUT) if direct else w.world_order(l,source="the owner at the console")
        print(name,"->",str(getattr(r,"text",r))[:200])
    with driver.lock: driver.tick(tail)
    report(name,w)
    x=w.vessels.find("X").crew
    print("    her lines:",[(e.tick,e.kind,e.text[:60]) for e in (x.log.all() if x else []) if "stood down" in e.text or "given up" in e.text][:6])
if "one" in C: two("one seat on another ship",[("captain","X")],"unseat: X, enough of her")
if "two" in C: two("two seats on another ship",[("captain","X"),("lookout","X")],"unseat: X, enough of her")
if "twodirect" in C: two("two seats, at the director's seat",[("captain","X"),("lookout","X")],"unseat: X, enough of her",direct=True)
if "both" in C: two("ours and hers of one station, hers unseated",[("lookout",""),("lookout","X")],"unseat: lookout of X, enough")
if "both2" in C: two("ours and hers, ours unseated",[("lookout",""),("lookout","X")],"unseat: lookout, enough")
if "seq" in C: two("two orders in one second",[("lookout",""),("lookout","X")],["unseat: lookout, enough","unseat: X, enough"])
```

```python
import sys; A=sys.argv; sys.argv=[A[0],A[1],"none"]
exec(open("<scratch>/off/us.py").read()); C=A[2:]
def base(budget=20,station="officer",line=None):
    tmp=pathlib.Path(tempfile.mkdtemp()); rd=tmp/"consent"
    for m in (U.MODEL,"made-up-director-8"): consent.Record(m,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(rd)
    g=Game(tmp); w=g.world; w.consent_records_dir=str(rd); w.scenario.director={"models":[U.MODEL],"seats":2,"seats_in_voyage":4}
    D.set_brief(w,"quiet-passage",source="the test")
    e=w.world_order(f"seat: {U.MODEL} as {station} for {budget} samples","the director"); assert e.data["result"]=="done",e.text
    b=M.Bridge(GameClient("http://localhost:8000","officer",http=g.http),U.MODEL,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); read_whole(b,b.serve("state",{})); b.serve("stand_by",{"until":"eight bells"})
    return g,w,b
if "spent" in C:
    g,w,b=base(1); 
    for _ in range(4): g.driver.tick(1800); b.serve("stand_by",{"until":"two bells"})
    g.driver.tick(120); print("released",w.agents[U.OFFICER].agent.released); report("the budget spent, by the minute's look",w)
if "desk" in C:
    g,w,b=base(); g.driver.tick(120); d=g.driver.desk; s=next(x for x in d.seats.values() if x.harness is w.agents[U.OFFICER]); 
    with g.driver.lock: d._let_go(s,"the owner let it go","the owner")
    g.driver.tick(180); print("released",w.agents[U.OFFICER].agent.released); report("the owner's letting go at the desk, and the seat's end",w)
if "director" in C:
    g,w,b=base(); g.driver.tick(60)
    d=M.Bridge(GameClient("http://localhost:8000","director",http=g.http),"made-up-director-8",wait=0.0,slice_s=0.05,tell_owner=lambda t:None); print(read_whole(d,d.serve("state",{}))[:80])
    g.driver.tick(60); print(d.serve("world_order",{"text":"unseat: officer, he has seen enough"})[:200]); d.serve("stand_by",{"until":"eight bells"})
    g.driver.tick(180); print("released",w.agents[U.OFFICER].agent.released); report("the director's own tool",w)
if "twice" in C:
    g,w,b=base(); g.driver.tick(120)
    with g.driver.lock:
        for t in ("unseat: officer, enough",f"seat: {U.MODEL} as officer for 5 samples","unseat: officer, again"): print(w.world_order(t,"the owner").text[:110])
    g.driver.tick(120); report("unseated, seated and unseated in one second",w)
if "act" in C:   # an act of the station's own in the same second, before the unseat
    g,w,b=base(); g.driver.tick(120); print(b.serve("say",{"text":"All is well."})[:80]); 
    with g.driver.lock: w.submit("log all is well"); print(w.world_order("unseat: officer, enough","the owner").text[:90])
    b.serve("state",{}); g.driver.tick(120); report("words of the station's in the same second",w)
if "acts" in C or "scen" in C:
    pass
if "list" in C:
    g,w,b=base(); g.driver.tick(60)
    d=M.Bridge(GameClient("http://localhost:8000","director",http=g.http),"made-up-director-8",wait=0.0,slice_s=0.05,tell_owner=lambda t:None); read_whole(d,d.serve("state",{}))
    g.driver.tick(60); k=len(w.save().get("station_acts") or []); d.serve("world_order",{"text":"unseat: officer, he has seen enough"})
    for a in w.save()["station_acts"][k:]: print({x:(str(y)[:230]) for x,y in a.items() if x!="state"}, "state", (a.get("state") or {}).get("agent.state"))
if "scen" in C:
    g,w,b=base(); import datetime
    at=w.clock.tick+90
    for name in ("_scripted_orders","_world_orders_due","_timeline"): print(name, hasattr(w,name))
    print([k for k in w.__dict__ if "order" in k])
if "script" in C:
    g,w,b=base(); import datetime as dt
    at=w.scenario.start_time+dt.timedelta(seconds=w.clock.tick+90); t="unseat: officer, the play is over"
    w.scenario.world_orders.append({"at":at.isoformat(),"order":t}); w._scenario_orders=[(w.clock.tick+90,t)]
    g.driver.tick(300); print("released",w.agents[U.OFFICER].agent.released); report("written in the scenario at its time",w)
```
