# Notes 60: carried fault 559, read on b13e3e5e1. NO VERDICT: it is held for the successor

The view's reader has a must by day, and a successor is being built. These are my findings by the
doors, so that what is worth taking goes in with it. **I found no must of my own.** Python 3.11.

## First: what the entry says the hash does, it does not do

Entry 559 on the trunk says: "a ship more than a mile off is told who made it only where she shows a
light of her own; the one who answers is warned, and told the order that shows her." OBSERVED:

- **Nobody more than a mile off is told who,** lantern or none. It is "The light answers the signal: one
  light." That is the truth of a light, and I would keep it.
- **The one who answers is not warned.** The warning is given to one who MAKES a signal of guns alone
  with her stern dark.

The commit's own message says this rightly. So the entry's words want mending, and not the code.

## 1. The doors: who answered (OBSERVED at 1.9 miles, both ships dark)

- No words name her at any door tried: the prompt, `/api/order`, `/api/log`, `/api/state`, a watcher's
  turn and `read_log` by the bridge, and her own captain's station held by a stand-in at the bridge.
- **No key of hers reaches a model's door,** in the turn, `read_log` or the readings.
- By day at the same distance she "hoists the answering pendant" and is called by her rig, as before.
- The picture has "one light" among her night signals by night, and no such thing by day.

## 2. The warning and its order

Given at the prompt and at her captain's door, in the same words, and not with her lantern lit. `hoist
the stern lantern` is accepted at the prompt, at her captain's door and through the director's `ship
"Harpy": order ...`.

- **SHOULD (S1): `repeat the signal` gives no warning.** Our stern dark and nothing else flying, a
  signal of four guns repeated: "(repeated)." and no more, and she read nothing of it in five minutes.
  The same sentence belongs in `_repeat`.
- EDGE: the director who has another ship make a signal of guns alone is not told either.

## 3. What the page is sent in a line's data

Two things. Both are the trunk's own, and neither is in any words or at a model's door.

- **S2, a light carries the key of the sail it was.** The key's own rule (`api/sail_keys.py`) is that a
  sail lost and raised again comes with a new key. A brig-sloop lost in the dark at a mile, "out of
  sight", and the light raised in the same minute, have one key in the page's log data: the lookout's
  lines and the signals' lines both. With this hash an answer from a dark ship joins them. The page
  shows it nowhere that I found. I would give it a number.
- **S3, a signal we cannot read is sent with its meaning.** A French corvette by day: "a signal we
  cannot read: not of our book", and beside it in the data `"meaning": "Enemy in sight"`. Seen in the
  form every door sends the log by (`event_dict`), on the trunk and here. I would give it a number too:
  mend, `as_sent` leaves `meaning` and `numbers` out of a `signal.seen`.

## 4. Saves (OBSERVED)

Saved 235 and 355 seconds after our signal was ordered, before and after her answer was up; her captain
the game's rules, and a stand-in model:

- By checkpoint, transcript and acts each log stands as played, hers and ours. With the rules for a
  captain it goes on the same as the play too. With the model it cannot: nobody answers for it after a
  load.
- The trunk's saves of the same scenes, loaded here: by checkpoint the log is as it was played, and going
  on she sees our lights and answers with one. Replayed, her log differs, as the change intends.

By day I compared nothing between the trunk and the hash: that is where the view's reader's must is.

## 5. Plants (three test files on each: signal guns, signals, flag drawings; slow in)

| Planted | Seen |
|---|---|
| the book's answer may have guns | red |
| another number of the night book taken for the answer | red |
| by night the pendant again | red |
| the order at the prompt answers by pendant | red |
| the reader says the pendant for a light | red |
| guns are taken for a light; a rocket is no light | red, both |
| a light seen before the hoist is up | red |
| the warning never given; given with her lantern lit | red, both |
| a light called by what she is | red |
| **a captain's answer by the far road is the pendant** (`signalling._answer`) | green |
| **the same through the director's order** (`far_order_words`) | green |
| **the picture leaves her night answer out** | green |
| the picture has a day's pendant among the night signals | green |
| in fog the answer by a light too | green |

**SHOULD (S4):** a test of each of the three in bold. I played all three, and the game is right in each:
a ship with no crew worked aboard, 0.8 of a mile off by night, answers with one light by her captain
and by the director's order, and the picture has it.

**EDGE (S5), met on the way:** the same ship with no crew worked aboard, at 1.9 miles, does not read our
night signal, her captain's eye being the older one that knows sails and no lights (by reading,
`strangers_of`). I had to set the number of crewed ships to none to meet it; with her crew aboard she
reads and answers. I do not know how often a game has such a ship so near.

## What ran

Thirteen test files without the slow tests: 247 passed, 4 skipped, none failed. Not checked: what could
truly be seen (the view's reader); Windows; the slow tests but for the three files of the plants.

## Probes

What each ship is told, and the data of it:

```python
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]; sys.path.append("<scratch>/n/tests")
import json
try:
    from tests.test_signal_guns import _company_by_night
except ImportError:
    import importlib.util as u
    sp=u.spec_from_file_location("sgn","<scratch>/n/tests/test_signal_guns.py"); m=u.module_from_spec(sp); sp.loader.exec_module(m); _company_by_night=m._company_by_night
from freesail.world import signals as S
def show(title,log,began):
    print("--",title)
    for e in list(log)[began:]:
        if e.kind.startswith("signal") or "light" in e.text.lower(): print("  ",e.tick,e.kind,"|",e.text[:170],"|",json.dumps(e.data,default=str)[:330])
for miles,ours,theirs in ((1.9,False,False),(1.9,True,True),(0.6,False,False)):
    print("=====",miles,"our lantern",ours,"hers",theirs)
    w,c=_company_by_night(miles,lantern=ours,heaves=False); w.world_order('ship "Harpy": under the orders of the ship')
    if theirs: print(c.crew.submit("hoist the stern lantern").text)
    w.run(5); a,b=len(w.log),len(c.crew.log); print(w.submit("make the signal to tack").text); w.run(330)
    for q in ("the signals","the strangers","what is in sight","the lights"): print("   ASK",q,"->",w.submit(q).text[:300])
    print("   READING", json.dumps(w.readings.get("signals") if hasattr(w.readings,"get") else {},default=str)[:500])
    w.run(270); show("ours",w.log,a); show("hers",c.crew.log,b)
```

The doors:

```python
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import json, tempfile, pathlib, re, importlib.util as u
sp=u.spec_from_file_location("sgn","<scratch>/n/tests/test_signal_guns.py"); m=u.module_from_spec(sp); sp.loader.exec_module(m); _company_by_night=m._company_by_night
from own_page import DoorClient
from freesail.ui.server import Driver, create_app
from freesail.agents import consent, mcp_server as M
from freesail.agents.remote import GameClient
tmp=pathlib.Path(tempfile.mkdtemp()); ours=sys.argv[2]=="lit"
w,c=_company_by_night(1.9,lantern=ours,heaves=False); w.world_order('ship "Harpy": under the orders of the ship')
MOD="a-stand-in-9b"; consent.Record(MOD,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(tmp/"consent")
d=Driver(w,compression=60.0); app=create_app(d,game="a test",consent_records=str(tmp/"consent"),saves_dir=tmp/"s")
def hits(name,obj):
    t=json.dumps(obj,default=str) if not isinstance(obj,str) else obj
    f=sorted({t[max(0,x.start()-70):x.end()+40] for x in re.finditer(r"ship-1|Harpy|sail-[0-9a-f]{8}",t)})
    print("DOOR",name,"| mentions:",len(f)); [print("      ",y) for y in f[:7]]
with DoorClient(app) as http:
    b=M.Bridge(GameClient("http://localhost:8000","watcher",http=http),MOD,wait=0.0,slice_s=0.05,tell_owner=lambda t:None)
    r=b.serve("state",{})
    while "Part" in r[:12] and "of" in r[:20]:
        nxt=b.serve("state",{}); 
        if nxt==r or not nxt.startswith("== Part"): r=nxt; break
        r=nxt
    b.serve("stand_by",{"until":"a signal answered"})
    n=len(w.log); print(http.post("/api/order",json={"text":"make the signal to tack"}).json().get("text","")[:200] if True else "")
    for _ in range(11):
        with d.lock: d.tick(60)
    log=http.get("/api/log").json(); ev=log.get("events",log) if isinstance(log,dict) else log
    sig=[e for e in ev if str(e.get("kind","")).startswith(("signal","lookout")) and e.get("tick",0)>60]
    for e in sig: print("   /api/log",e["tick"],e["kind"],"|",e["text"][:90],"|",json.dumps(e.get("data"))[:260])
    hits("the page's /api/log, signal and lookout lines",sig)
    hits("/api/state",http.get("/api/state").json())
    for q in ("signals","strangers","in_sight"): pass
    t=b.serve("stand_by",{"until":"a signal answered"}); hits("the bridge, the turn",t); i=t.find("signal"); print("   ",[l for l in t.splitlines() if "ignal" in l or "light" in l][:6])
    for name,a in (("read_log",{"since_tick":60}),("readings",{}),("ask",{"question":"what is in sight"}),("ask",{"question":"the signals"}),("ask",{"question":"the strangers"})):
        try: t=b.serve(name,a); hits("the bridge, "+name,t)
        except Exception as e: print(name,repr(e)[:100])

    print("== HER CAPTAIN, a model at a door, and ours dark")
    b2=M.Bridge(GameClient("http://localhost:8000","captain",ship="Harpy",http=http),MOD,wait=0.0,slice_s=0.05,tell_owner=lambda t:None)
    r=b2.serve("state",{}); k=0
    while r.startswith("== Part") and k<12: r=b2.serve("state",{}); k+=1
    print(r[:160].replace(chr(10)," "))
    with d.lock: w.submit("haul down the signal"); w.submit("make the signal to tack")
    for i in range(9):
        with d.lock: d.tick(60)
    for name,a in (("state",{}),("submit_order",{"text":"answer the signal"}),("submit_order",{"text":"make the signal to alter the course to starboard"}),("submit_order",{"text":"hoist the stern lantern"}),("read_log",{"since_tick":700})):
        try:
            t=b2.serve(name,a); print("   >",name,a,"->",t[-420:].replace(chr(10)," ") if name!="read_log" else [l[:160] for l in t.splitlines() if "ignal" in l][:6]); hits("her captain's "+name,t)
        except Exception as e: print(name,repr(e)[:120])
```

The warning, the repeat:

```python
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import importlib.util as u, json
sp=u.spec_from_file_location("sgn","<scratch>/n/tests/test_signal_guns.py"); m=u.module_from_spec(sp); sp.loader.exec_module(m); _company_by_night=m._company_by_night
G="make the signal to alter the course to starboard"
w,c=_company_by_night(1.9,lantern=False,heaves=False)
def o(t,r): print(t,"->",getattr(r,"kind",""),"|",getattr(r,"text",r)[-330:])
o("prompt: guns alone, dark",w.submit(G)); w.run(150); o("repeat (nothing read)",w.submit("repeat the signal"))
o("director: her, guns alone",w.world_order(f'ship "Harpy": order {G}')); w.run(200)
o("we repeat what we read, or not",w.submit("repeat the signal"))
o("director: her lantern",w.world_order('ship "Harpy": order hoist the stern lantern')); print("her lights",m.S.vessel_locker(c).lights)
# hers, her lantern lit, guns alone; we, dark, read it, answer and repeat it
w,c=_company_by_night(1.9,lantern=False,heaves=False); c.crew.submit("hoist the stern lantern"); w.run(60)
o("hers",c.crew.submit(G)); w.run(300); print("  ours read:",[e.text for e in w.log if e.kind.startswith("signal")])
o("answer at the prompt, dark",w.submit("answer the signal")); w.run(200)
print("  hers read:",[e.text for e in c.crew.log if e.kind=="signal.answered"]); o("the signals",w.submit("the signals")); o("her `the signals`",c.crew.submit("the signals"))
o("REPEAT guns alone, dark",w.submit("repeat the signal")); w.run(300); print("  hers read of ours:",[e.text for e in c.crew.log if e.kind in("signal.seen","signal.read")])
for t in ("hoist the stern lantern","douse the lights","show a light","hoist the lights"): o(t,w.submit(t))
# private signal by night, dark
for hr in (11,):
    w,c=_company_by_night(1.9,lantern=False,hour=hr,heaves=False); w.run(60); o("by day",w.submit(G))
```

```python
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import importlib.util as u, json
sp=u.spec_from_file_location("sgn","<scratch>/n/tests/test_signal_guns.py"); m=u.module_from_spec(sp); sp.loader.exec_module(m); _c=m._company_by_night
from freesail.ui.server import event_dict
G="make the signal to alter the course to starboard"
w,c=_c(1.9,lantern=False,heaves=False); c.crew.submit("hoist the stern lantern"); w.run(60); c.crew.submit(G); w.run(300); w.run(900); n=len(c.crew.log)
print("repeat, dark, nothing flying:",w.submit("repeat the signal").text); w.run(300); print("  she reads:",[e.text for e in list(c.crew.log)[n:] if e.kind in("signal.seen","signal.read")])
# an unread signal as the page is sent it: a French ship's by day
from tests.test_brains import put
from freesail.world.geo import destination
w,c=_c(1.9,lantern=False,hour=11,heaves=False); p=destination(w.position,180.0,1852)
f=put(w,"corvette","france",{"lat_deg":p.lat_deg,"lon_deg":p.lon_deg},"bound for Brest",intent="bound for Brest",name="Renard"); w.run(60)
n=len(w.log); print(w.world_order('ship "Renard": order make the signal: enemy in sight').text[:160]); w.run(400)
for e in list(w.log)[n:]:
    if e.kind in("signal.seen","signal.read"): print(e.kind,e.text,"| SENT",json.dumps(event_dict(e)["data"])[:330])
# by night, her lantern lit from before: the key on the sighting and on the answer
```

The saves:

```python
import sys; T,mode,out=sys.argv[1:4]; sys.path[:0]=[T,T+"/tests"]
import json, tempfile, pathlib
from datetime import datetime
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import signals as S
L=lambda w:[(e.tick,e.kind,e.text) for e in w.log.all()]
H=lambda w:[(e.tick,e.kind,e.text) for h in w.hulls.values() if h is not w.players for e in h.log.all()]
def make(model):
    from tests.test_known_truths import CUTTER,_sea_at
    from freesail.agents import director as D, Harness, SamplingPolicy
    from freesail.agents.agent import captain
    from freesail.agents.fake import captain_of_the_ship
    w=_sea_at(49.5,-5.5,CUTTER,datetime(1805,6,12,23,0),climatology=True,sky={"weather":"clear","visibility":"the horizon"},crewed={"cap":1})
    D.set_brief(w,"quiet-passage",source="the test")
    e=w.world_order('ship: a brig-sloop "Harpy" of Britain at 49 30 N 5 27.1 W, bound for Falmouth, intent: bound for Falmouth'); assert e.data["result"]=="done",e.text
    w.run(60); w.submit("heave to"); print(w.world_order('ship "Harpy": under the orders of the ship').text[:90]); h=w.vessels.find("Harpy").crew
    if model: Harness(h,captain(SamplingPolicy.in_lockstep(600,"notable","urgent"),world=h),captain_of_the_ship(["the signals"]+["answer the signal"]*6)).start()
    w.submit("make the signal to tack"); return w
def sig(w): return [x for x in L(w) if x[1].startswith("signal.")][-3:]+[x for x in H(w) if x[1].startswith("signal.")][-4:]
if mode=="make":
    for model in (False,True):
        for at in (300,420):
            w=make(model); w.run(at-w.clock.tick); f=pathlib.Path(out)/f"{'model' if model else 'rules'}-{at}.json"; replay.save_and_say(w,f); json.dump([L(w),H(w)],open(str(f)+".log","w")); w.run(700); json.dump([L(w),H(w)],open(str(f)+".on","w")); print(f.name,[x[2][:90] for x in sig(w)])
else:
    for f in sorted(pathlib.Path(out).glob("*-*.json")):
        play,on=[[[tuple(x) for x in y] for y in json.load(open(str(f)+s))] for s in (".log",".on")]
        for road in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            try:
                if road=="checkpoint": w,r=replay.load_report(f,ship_factory); how=r.how
                else: w=replay.replay(replay.load_file(f),ship_factory,road=road); how="replay"
                a=(L(w)==play[0],H(w)==play[1]); hull=next(h for h in w.hulls.values() if h is not w.players)
                fl=[x.shown for x in S.vessel_locker(w.vessels.find("Harpy")).flying]
                w.run(700); print(f.name,road,how,"at the save ours/hers",a,"| going on",(L(w)==on[0],H(w)==on[1]),"| hers flying",fl,"|",[x[2][:70] for x in L(w) if x[1]=="signal.answered"])
            except Exception as e: print(f.name,road,"RAISED",repr(e)[:250])
```

The key:

```python
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import importlib.util as u, json
sp=u.spec_from_file_location("sgn","<scratch>/n/tests/test_signal_guns.py"); m=u.module_from_spec(sp); sp.loader.exec_module(m)
from freesail.ui.server import event_dict
from freesail.api import sail_keys as K
w,c=m._company_by_night(0.9,lantern=True,heaves=False); v=w.vessels.find("Harpy"); vid=str(v.id)
c.crew.submit("hoist the stern lantern"); w.submit("hoist the lights")
print("fill:",w.submit("fill away").kind,c.crew.submit("make the signal to tack").kind)
from freesail.world.geo import bearing_and_distance as B
t0=w.clock.tick; seen=None
for i in range(200):
    w.run(60); s=next((s for s in w.lookout.sightings if str(s.feature.modern)==vid),None); now=(s.seen_as if s else None)
    if now!=seen: print(w.clock.tick,round(B(w.position,v.position)[1]/1852,2),"seen as",now,"key",K.key_of(w,vid)); seen=now
    if i in(60,100,140,170): c.crew.submit("make the signal to tack"); 
for e in w.log:
    if e.tick>=t0 and (e.kind.startswith(("signal.s","signal.r","lookout.sail_lost")) or e.kind=="lookout.sighting" and "light" in e.text):
        d=K.served(w,event_dict(e),e.tick); print(e.tick,e.kind,e.text[:70],"|",d["data"].get("id"))
```

The plants:

```python
import subprocess, shutil, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path("<scratch>"); G="freesail/world/signals.py"; H="freesail/world/ships.py"; C="freesail/world/signalling.py"; O="freesail/orders/signals.py"; L="freesail/world/lookout.py"; V="freesail/api/viewer_flags.py"
P={"the book's answer may have guns":[(G," and not guns_of(e.show)[0]","")],
"another number of the night book taken for the answer":[(G,'e.does.get("answer") == "affirmative" and "answer" in e.words','e.words')],
"by night the pendant again":[(G,'pendant = night_answer(books) if light == "night" else "the answering pendant"','pendant = "the answering pendant"')],
"in fog the answer by a light too":[(G,'night_answer(books) if light == "night"','night_answer(books) if light != "day"')],
"the reader says the pendant for a light":[(G,'                if shows_light(h.shown):\n                    text =','                if False:\n                    text =')],
"guns are taken for a light":[(G,"rockets?|false fires?)","rockets?|false fires?|guns?)")],
"a rocket is no light":[(G,"|rockets?|false fires?)",")")],
"a light seen before the hoist is up":[(G,"for h in locker.flying_now(tick) if shows_light","for h in locker.flying if shows_light")],
"a far ship under the director's order answers by pendant":[(G,'str(last["by"]), light=light_now(world)','str(last["by"])')],
"a far ship's captain answers by pendant":[(C,", light=S.light_now(_root_world(cap))","")],
"the order at the prompt answers by pendant":[(O,'str(last["by"]), light=light)','str(last["by"]))')],
"the warning never given":[(O,'if light == "night" and locker.lights == "none"','if False and locker.lights == "none"')],
"the warning given with her lantern lit":[(O,' and locker.lights == "none" and not',' and not')],
"a light is called by what she is":[(L,'        if s.seen_as == "light":\n            who = "the light"','        if False:\n            who = "the light"')],
"the picture leaves her night answer out":[(V,'"private", "reply", "answer")\n\n','"private", "reply")\n\n')],
"the picture draws a day's pendant as a night signal":[(V,'by_day_flags = h.book in ("private", "reply", "answer")','by_day_flags = h.book in ("private", "reply")')]}
def go(j):
    i,(n,es)=j; t=S/"copies"/f"v{i}"; shutil.copytree(S/"n",t,ignore=shutil.ignore_patterns(".git"))
    for f,a,b in es:
        s=(t/f).read_text()
        if s.count(a)!=1: shutil.rmtree(t); return f"{n}: NOT PLANTED ({s.count(a)})"
        (t/f).write_text(s.replace(a,b))
    subprocess.run(["bash",str(S/"t.sh"),f"copies/v{i}",f"p64-{i}","400","0","tests/test_signal_guns.py","tests/test_signals.py","tests/test_flag_drawings.py"]); o=(S/"o26"/f"p64-{i}").read_text(); shutil.rmtree(t)
    return f"{n} | {[l for l in o.splitlines() if ' passed' in l or ' failed' in l][-1:]} | {sorted(set(x[:60] for x in re.findall(r'^FAILED .*?::(\w+)',o,re.M)))[:3]}"
shutil.rmtree(S/"copies",ignore_errors=True); (S/"copies").mkdir()
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(go,enumerate(P.items())): print(r,flush=True)
```
