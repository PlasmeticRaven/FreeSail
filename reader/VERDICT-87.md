# Verdict 87: the night bundle's successor, `e3179c3fa` on the delta, read on its join `dc3c85045`

**PASS.** No must. The must of Verdict 83 (588's key in the second a sail fades to her light) is closed.

Read on Python 3.11, on the join with the tenth merge. Models were stand-ins of mine; no command-line agent program was started. OBSERVED is what I ran; READ is what I only read.

## The key (OBSERVED)

A consort stood away by night until her sail was lost and her light raised in one look, was come up with till she was a sail again, and was left astern again. In the second of each loss, and in the next, I searched everything that is sent for any key: the page's whole state (the lookout's list, the ships drawn, the strangers), the page's log, and a station's `readings` and `read_log`.

| | the line of the loss | the light's line, and the page's state | the next second |
|---|---|---|---|
| first loss (tick 300) | the sail's key | a new key | the same new key |
| raised as a sail again (tick 600) | | another new key for the sail | |
| second loss (tick 2160) | that sail's key | a new key, none of the three before | the same new key |

- **No key is given twice or to the wrong thing.** The old key stands on the line of the loss alone, and nowhere else from that second on.
- The one way the rule could misname a light is a sail raised exactly one second after it. The looks are made on the minute (every raising and loss here was), so it does not arise.

## The two shoulds

- **An unread signal is sent without its meaning, its numbers and the form of its book (OBSERVED),** a French ship's by day and by night. The record keeps them.
- **Another ship's captain told to answer passes over a stranger's light (READ).** I ran the order and it is carried out, but in my scene both signals were ours, so it does not tell one from the other.

No log's digest is touched: the two mends of what is sent work at the door (READ). No consent file is in the diff.

## What ran

`test_sail_keys`, `test_signal_guns`, `test_signals`, slow in, on the join: **121 passed, none failed**, when my time limit cut it at 97 in the hundred.

## Not checked

The join's own merging beyond these files; Windows; the whole suite.

## The probe

```python
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import json,re,tempfile,pathlib
from tests.test_signal_guns import _company_by_night
from freesail.world.geo import bearing_and_distance as B
from own_page import DoorClient
from freesail.ui.server import Driver,create_app
from freesail.api import sail_keys as K
from freesail.agents import consent,mcp_server as M
from freesail.agents.remote import GameClient
MOD="a-stand-in-9b"; KEY=re.compile(r"sail-[0-9a-f]{8}")
w,c=_company_by_night(0.9,lantern=True,heaves=False); v=w.vessels.find("Harpy"); vid=str(v.id); c.crew.submit("hoist the stern lantern"); c.crew.submit("steer E")
t=pathlib.Path(tempfile.mkdtemp()); consent.Record(MOD,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent"); d=Driver(w); app=create_app(d,game="a test",consent_records=str(t/"consent"),saves_dir=t/"s")
def where(o,p=""):
    if isinstance(o,dict):
        for k,x in o.items():
            if KEY.search(str(k)): yield p+"/<key>",KEY.search(str(k))[0]
            yield from where(x,p+"/"+str(k))
    elif isinstance(o,list):
        for x in o: yield from where(x,p+"[]")
    elif isinstance(o,str):
        for m in KEY.findall(o): yield p,m
with DoorClient(app) as http:
    b=M.Bridge(GameClient("http://localhost:8000","watcher",http=http),MOD,wait=0.0,slice_s=0.05,tell_owner=lambda x:None); r=b.serve("state",{}); k=0
    while "== Part" in r[:12] and k<9: r=b.serve("state",{}); k+=1
    def look(tag):
        st=http.get("/api/state").json(); got={}
        for p,m in where(st): got.setdefault(m,set()).add(re.sub(r"\d+","#",p)[:70])
        lg=http.get("/api/log").json(); ev=lg.get("events",lg) if isinstance(lg,dict) else lg
        for p,m in ((e["kind"],m) for e in ev if e.get("tick")==w.clock.tick for _,m in where(e)): got.setdefault(m,set()).add("LOG "+p)
        rd="".join(b.serve(n,a) for n,a in (("readings",{}),("read_log",{"since_tick":w.clock.tick-1}))); 
        for m in KEY.findall(rd): got.setdefault(m,set()).add("station")
        print("  ",tag,w.clock.tick,{m:sorted(s) for m,s in got.items()},"| key_of",K.key_of(w,vid),flush=True)
    look("held in sight"); seen=len(w.log); turned=0; n=0
    while n<5400 and turned<3:
        with d.lock: d.tick(1)
        n+=1; new=[e for e in list(w.log)[seen:] if e.kind in("lookout.sail_lost",) or e.kind=="lookout.sighting" and str(e.data.get("id","")).endswith(vid)]; seen=len(w.log)
        if new:
            print("==",[(e.tick,e.tick%60,e.text[:60]) for e in new]); look("that second")
            with d.lock: d.tick(1)
            seen=len(w.log); n+=1; look("the next"); turned+=1
            if turned==1:
                with d.lock: w.submit("set plain sail"); w.submit("steer E"); c.crew.submit("heave to")
    print("raised",w.lookout.__dict__.get("_sail_raised"),"lost",w.lookout.__dict__.get("_sail_lost"),"| all log lines of her:",)
    lg=http.get("/api/log").json(); ev=lg.get("events",lg) if isinstance(lg,dict) else lg
    for e in ev:
        ks=sorted({m for _,m in where(e)}); 
        if ks: print("   ",e["tick"],e["kind"],e["text"][:60],ks)
```
