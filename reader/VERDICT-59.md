# Verdict 59: the successor of carried fault 564's hash, with 576's tool (119e6d63b)

**119e6d63bb0767aa8e474bb49827e6559b9f30a1: PASS. No must. One should, of one assertion.**

Read by the doors, second reader: its two files of code against 9c6ef321e. Python 3.11; seats held by
the tests' own bridge.

## The director's own tool (OBSERVED: the play saved, and replayed by the acts)

The log is the play's, to the digest, in each:

- an `unseat` with a note, with none, and with a `[reason: ...]`;
- a seat in another ship, and two seats in another ship;
- our lookout unseated while another ship's lookout is seated too;
- two orders in one second, ours and then hers;
- an `unseat` that names no seat held;
- the officer with a turn open, and a reply that came too late (refused at the door, 409).

The director's log and the seats held are the play's too. A replay by the acts keeps the same record of
acts (18 of 18), and its own save, replayed again, gives the same log.

Not played: seated AGAIN by the tool between two `unseat`s. My scene's settings call no such model, and
the game refused the seat in words.

## What I found righted on 9c6ef321e

All seventeen roads of VERDICT-58 but the scenario's, run again: the same as the play by the acts. The
`unseat` written in a scenario still parts, as the builder says.

## 577 and the builder's second sighting

I think as the builder does that they are one: by the transcript, a station is made before the second
in which a door seats it, and the seats' readers take it for one that is held. What I saw fits that:
the replay refused the second seat as held by that very model. I ran nothing further on it.

## Plants (`tests/test_unseat_replays_by_acts.py` on each)

| Planted | Seen |
|---|---|
| the tool's half taken out | red |
| what was given early given again in its place | red |
| a seat nobody has filled is named | red |
| the input's half taken out | red |
| the input's release given before the order | red |
| the acts given early left out of the replay's record | **green** |
| the tool's release given early too | green |
| another model's station named | green |

**SHOULD:** the first of the three green ones would lose lines from a game loaded by its acts and saved
again. Mend: in `_the_same_by_both_roads`, for the acts, also `assert copy.save()["station_acts"] ==
data["station_acts"]`. It is so today. The other two I would leave.

## What ran

The same nine files as for VERDICT-58, without the slow tests: 177 passed, none failed (81 slow ones
left out). Not checked: the slow tests; Windows. No agent program, model or outside service was started.

## Probes

The director's tool (with the head of VERDICT-58's second script, which it uses whole):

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

consent_dir={}
def dirplay(name, seats, lines, station="officer", mid=False, unseat_after=None):
    tmp=pathlib.Path(tempfile.mkdtemp()); w=H.granted_world(tmp,models=(H.WEIGHTS,),seats=4,in_voyage=8); put_x(w); w.run(61)
    consent.Record("made-up-director-8","t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(pathlib.Path(w.consent_records_dir))
    driver=Driver(w,compression=60.0); app=create_app(driver,game="a test",consent_records=w.consent_records_dir,saves_dir=tmp/"s")
    for st,ship in seats:
        with driver.lock: e=w.world_order(f"seat: {H.WEIGHTS} as {st}{' of '+ship if ship else ''} for 20 samples", source="the director"); assert e.data["result"]=="done", e.text
        with DoorClient(app) as http:
            a=http.post(f"/api/agents/{st}",json={"model_name":H.WEIGHTS,"door":"mcp",**({"ship":ship} if ship else {})}).json(); assert a.get("phase")=="station",a
    with DoorClient(app) as http:
        d=M.Bridge(GameClient("http://localhost:8000","director",http=http),"made-up-director-8",wait=0.0,slice_s=0.05,tell_owner=lambda t:None); read_whole(d,d.serve("state",{}))
        d.serve("stand_by",{"until":"eight bells"})
        with driver.lock: driver.tick(60)
        o=None
        if mid:
            with driver.lock: w.submit("tell the officer how does she lie?") ; driver.tick(1)
            h=w.agents.get("officer of the watch"); print("   the officer's turn open:", h is not None and h.open_sample is not None)
        for l in lines:
            r=d.serve("world_order",{"text":l}); print(name,"->",r.replace(chr(10)," ")[:170])
        if mid:
            o=http.post("/api/agents/officer/reply",json={"words":"x"}); print("   late reply:",o.status_code)
        d.serve("stand_by",{"until":"eight bells"})
        with driver.lock: driver.tick(180)
    report(name,w)
O=[("officer","")]; X=[("captain","X")]
if "plain" in C: dirplay("tool: a note",O,["unseat: officer, enough"])
if "nonote" in C: dirplay("tool: no note",O,["unseat: officer of the watch"])
if "reason" in C: dirplay("tool: a reason",O,["unseat: officer: enough [reason: the watch is changed]"])
if "ship" in C: dirplay("tool: a seat in another ship",X,["unseat: X, enough of her"])
if "ship2" in C: dirplay("tool: two seats in another ship",X+[("lookout","X")],["unseat: X, enough of her"])
if "mixed" in C: dirplay("tool: ours and hers of one name, ours",[("lookout",""),("lookout","X")],["unseat: lookout, enough"])
if "twice" in C: dirplay("tool: two orders in one second",[("lookout",""),("lookout","X")],["unseat: lookout, enough","unseat: X, enough"])
if "again" in C: dirplay("tool: unseat, seat, unseat in one second",O,["unseat: officer, enough",f"seat: {H.WEIGHTS} as officer for 5 samples","unseat: officer, again"])
if "empty" in C: dirplay("tool: an unseat of nothing",O,["unseat: lookout, enough"])
if "mid" in C: dirplay("tool: the officer's turn open",O,["unseat: officer, enough"],mid=True)
```

The plants:

```python
import subprocess, shutil, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path("<scratch>"); R="freesail/core/replay.py"; E="freesail/world/seats.py"
P={"the tool's half taken out":[(R,'{"world_order": first}) if first else ()','{"world_order": first}) if False else ()')],
"what was given early is given again in its place":[(R,"            if j in given:\n","            if False:\n")],
"the early acts left out of the record":[(R,"                    world.station_acts.append(dict(act))  # the record, in its own place","                    pass")],
"the release given early too":[(R,'                    and (station_acts[k].get("state") or {}).get("agent.state") != "released"\n',"")],
"a seat nobody has filled is named":[(R,'            if h is not None and not h.agent.released and h.model_name == held[key].get("model"):','            if True:')],
"another model's station is named":[(R,' and h.model_name == held[key].get("model"):',':')],
"the input's half taken out":[(R,"_unseated_by(world, inputs[i]) if station_acts else ()","_unseated_by(world, inputs[i]) if False else ()")],
"the input's release given before the order":[(R,"give_acts(within=(i + 1, name), to_its_release=True)","give_acts(within=(i + 1, name))")]}
def go(j):
    i,(n,es)=j; t=S/"copies"/f"v{i}"; shutil.copytree(S/"m",t,ignore=shutil.ignore_patterns(".git"))
    for f,a,b in es:
        s=(t/f).read_text()
        if s.count(a)!=1: shutil.rmtree(t); return f"{n}: NOT PLANTED ({s.count(a)})"
        (t/f).write_text(s.replace(a,b))
    subprocess.run(["bash",str(S/"t.sh"),f"copies/v{i}",f"p65-{i}","300","0","tests/test_unseat_replays_by_acts.py"]); o=(S/"o26"/f"p65-{i}").read_text(); shutil.rmtree(t)
    return f"{n} | {[l for l in o.splitlines() if ' passed' in l or ' failed' in l][-1:]} | {sorted(set(x[:90] for x in re.findall(r'^FAILED .*?::(\S+)',o,re.M)))[:4]}"
shutil.rmtree(S/"copies",ignore_errors=True); (S/"copies").mkdir()
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(go,enumerate(P.items())): print(r,flush=True)
```
