# Verdict 83: the ships session's night bundle, `337b9b6f2`

**NOT YET. One must, small:** in the second a sail is lost and her light is raised, the light's own line is still sent with the lost sail's key. It is the very case of carried fault 588. A mend of four lines, tried, closes it.

Everything else asked for holds: the meaning is told nowhere, the far consort reads as far as the lights are seen, `answer the signal` passes over the stranger's light, and the saves are right.

Read on Python 3.11 against the seventh merge beneath it (`f96d78994`, "before" below). Every model was a stand-in of mine. OBSERVED is what I ran; READ is what I only read. The third commit (the test that names a byte) was not mine to read.

## The must (OBSERVED)

A consort stands away from us by night, her lantern lit. At a mile her sail is lost and her light is raised, in the same look:

| tick | the page's log | key before | key now |
|---|---|---|---|
| 1860 | "The brig-sloop of war on the larboard bow is out of sight." | A | A |
| 1860 | "A light on the larboard bow, bearing NW by N." | A | **A** |
| 3840 | "The light makes a signal: ..." | A | B |

The bundle says that a light seen after a sail was lost has another key than that sail had. In this, the ordinary way a sail becomes a light, the light's own line has the same key for good, and so has the state the page is served in that second. Whoever reads the data knows the light for the brig-sloop.

The cause: `Lookout.sighting` counts a loss only from the second after it (`t < tick`), as it must, so that the line of the loss keeps the old key. **The mend, tried** (`api/sail_keys.py`, in `served`, where a token is split): a token that begins `light:` is keyed as of the next second.

```python
                if parts[0] == "light" and parts[-1] in ids:
                    # a light raised in the second her sail was lost is not known for that sail
                    now = int(world.clock.tick) if tick is None else int(tick)
                    return "light:" + key_of(world, parts[-1], now + 1)
```

The light's line and the state then have key B, and the line of the loss keeps A. The package's own tests of the keys and the signals were green with it as far as they ran in my time limit.

## What the lead asked

1. **588, the meaning (OBSERVED): closed.** A French corvette made "Enemy in sight" by day and "Tack together" by night, neither of our book. I searched for the meaning in the page's log and state; in two stations' turns, `read_log`, `readings`, `state` and their asking of the signals, the flags and what is in sight; and in `the signals`, `answer the signal` and `repeat the signal` at the prompt. It is in none of them. Before, it was in the page's log. The game's record keeps it.
2. **589, the ranges (OBSERVED).** A consort by her plan at two miles reads the signal, answers by a light and heaves to, as one sailed whole does; before, she read nothing and stood on. At 3.1 and at 4 miles she does not read it. At 2.9 neither reads it, far or near: she had sailed past three miles by then.
3. **`answer the signal` with a stranger's light up and ours (OBSERVED): ours is answered,** whichever was seen last. Before, the stranger's was answered when it was seen last.
4. **The three roads of a save with a signal half read (OBSERVED): right.** Seven moments (before the signal is up, seen and not read, read, answered), for a far consort and for a near one: 14 saves, each by the checkpoint, the journal, the transcript and the acts, and played on 15 minutes. The logs and her own record of what she read are the play's in all.
5. **Older saves (OBSERVED).** With a near consort: as played, every road. With a far one, a save opened by its checkpoint is as it was saved, and she reads the signal from there on; by its journal she reads it at its time, where she had been deaf. That is the change itself.

## Shoulds and edges

1. A signal not read is still sent with its numbers (`"numbers": [1]`) and the form of its book. The deck sees "two flags" and no number. My note of 588 asked for both; whoever has the book's table could read it.
2. Another ship's captain told to `answer the signal` by an order from above (`world/signals.py`, the far ship's own order) still takes the last thing seen, a stranger's light among them (READ).

## What ran

`test_sail_keys`, `test_signal_guns`, `test_signals`, `test_signal_long_past`, `test_signal_to_a_sleeper`, slow in, on the named hash: **127 passed**. No consent file is in the diff.

## Not checked

Its join with package 153's night signal and package 154's; a key served to two hulls at once; Windows; the whole suite.

## The probes

Run from the tree read, each under a time limit; the first argument is the tree.

```python
# the meaning, at every door
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import json,tempfile,pathlib,re
from tests.test_signal_guns import _company_by_night
from tests.test_brains import put
from freesail.world.geo import destination
from own_page import DoorClient
from freesail.ui.server import Driver,create_app
from freesail.agents import consent,mcp_server as M
from freesail.agents.remote import GameClient
MOD="a-stand-in-9b"
for hour in (11,23):
    w,c=_company_by_night(1.9,lantern=False,hour=hour,heaves=False); p=destination(w.position,180.0,0.6*1852); f=put(w,"corvette","france",{"lat_deg":p.lat_deg,"lon_deg":p.lon_deg},"bound for Brest",intent="bound for Brest",name="Renard"); w.run(60)
    tmp=pathlib.Path(tempfile.mkdtemp()); consent.Record(MOD,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(tmp/"consent"); d=Driver(w,compression=60.0); app=create_app(d,game="a test",consent_records=str(tmp/"consent"),saves_dir=tmp/"s")
    with DoorClient(app) as http:
        B={}
        for st in ("watcher","officer"):
            b=M.Bridge(GameClient("http://localhost:8000",st,http=http),MOD,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); r=b.serve("state",{}); k=0
            while "== Part" in r[:12] and k<9: r=b.serve("state",{}); k+=1
            b.serve("stand_by",{"until":"a signal seen"}); B[st]=b
        said=w.world_order('ship "Renard": order make the signal: '+("enemy in sight" if hour==11 else "to tack")).text; print("== hour",hour,said[:170]); n=len(w.log); out={}
        for k in range(8):
            with d.lock: d.tick(60)
            for name in ("/api/state","/api/log"):
                out[name]=out.get(name,"")+json.dumps(http.get(name).json(),default=str)
            for p_ in ("/api/readings","/api/snapshot","/api/signals","/api/view","/api/viewer"):
                r=http.get(p_)
                if r.status_code==200: out[p_]=out.get(p_,"")+r.text
        for st,b in B.items():
            out[st+" turn"]="".join(b.serve("stand_by",{"until":"a signal read"}) for _ in range(5))
            for nm,a in (("read_log",{"since_tick":60}),("readings",{}),("ask",{"question":"the signals"}),("state",{}),("ask",{"question":"the flags"}),("ask",{"question":"what is in sight"})):
                try: out[st+" "+nm+str(a.get("question",""))]="".join(b.serve(nm,a) for _ in range(4))
                except Exception as e: out[st+nm]=repr(e)
        out["prompt the signals"]=w.submit("the signals").text; out["prompt answer"]=w.submit("answer the signal").text; out["repeat"]=w.submit("repeat the signal").text
        rec=[e for e in list(w.log)[n:] if e.kind=="signal.seen"]; mean=[e.data["hoist"]["meaning"] for e in rec]; print("   the record:",[(e.text,e.data["hoist"]["meaning"],e.data["hoist"]["numbers"]) for e in rec][:2])
        for name,t in out.items():
            h=[t[max(0,x.start()-80):x.end()+40] for m_ in set(mean) for x in re.finditer(re.escape(m_),t,re.I)]; nums=[t[x.start()-10:x.end()+30] for x in re.finditer(r'"numbers": ?\[\d',t)]; root=re.findall(r'"root": ?"\w+"|"form": ?"\w+"',t)
            print("   ",name,len(t),"| meaning found",len(h),h[:1],"| numbers",nums[:1],root[:1])
        print("   answer:",out["prompt answer"][:200],"| repeat:",out["repeat"][:120],flush=True)

# the key, the ranges, whose light is answered
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import json
from tests.test_signal_guns import _company_by_night
from freesail.world import signals as S
from freesail.ui.server import event_dict
from freesail.api import sail_keys as K
from freesail.world.geo import bearing_and_distance as B
print("== the key")
w,c=_company_by_night(0.9,lantern=True,heaves=False); v=w.vessels.find("Harpy"); vid=str(v.id); c.crew.submit("hoist the stern lantern"); w.submit("fill away"); t0=w.clock.tick; last=None
for i in range(200):
    w.run(60); s=next((s for s in w.lookout.sightings if str(s.feature.modern)==vid),None); now=s.seen_as if s else None
    if (now,K.key_of(w,vid))!=last: last=(now,K.key_of(w,vid)); print("  ",w.clock.tick,round(B(w.position,v.position)[1]/1852,2),last)
    if i in(60,100,140): c.crew.submit("make the signal to tack")
    if i==100: w.submit("wear ship")
for e in w.log:
    if e.tick>=t0 and (e.kind.startswith(("signal.s","signal.r","signal.a","lookout.sail_lost")) or e.kind=="lookout.sighting" and ("light" in e.text or "sail" in e.text.lower())): d=K.served(w,event_dict(e),e.tick); print("  ",e.tick,e.kind,e.text[:80],"|",d["data"].get("id"))
print("== the ranges: consort by her plan (far) and whole (near)")
for near in (False,True):
    for mi in (2.0,2.9,3.1,4.0):
        w,c=_company_by_night(mi,lantern=False,heaves=False,near=near); w.world_order('ship "Harpy": under the orders of the ship'); w.run(120); n=len(w.log); w.submit("make the signal to heave to"); w.run(1500); k=S.vessel_locker(c).log
        print("  ","near" if near else "far",mi,"| her locker:",[(x["kind"],x["meaning"][:30]) for x in k if x["by"]!=vid][:3],"| we are told",[e.text[:70] for e in list(w.log)[n:] if e.kind.startswith("signal.a")],"| her way",round(abs(c.crew.ship.dyn.u/0.5144 if near else c.speed_kn),1),flush=True)
print("== whose light is answered")
for order in ("ours then hers","hers then ours"):
    w,c=_company_by_night(0.8,lantern=False); hers,strange=S.vessel_locker(c),S.load_books("basic")
    if order=="ours then hers": c.crew.submit("make the signal to tack"); w.run(600); S.make_answer(hers,strange,c.id,int(w.clock.tick),"her",light="night"); w.run(300)
    else: S.make_answer(hers,strange,c.id,int(w.clock.tick),"her",light="night"); w.run(300); c.crew.submit("make the signal to tack"); w.run(600)
    print("  ",order,[e.text[:80] for e in w.log if e.kind.startswith("signal.")],"| answer:",w.submit("answer the signal").text[:150],"| again:",w.submit("answer the signal").text[:80],"| repeat:",w.submit("repeat the signal").text[:110])

# the saves (make, then open)
import sys; T,mode,out=sys.argv[1:4]; sys.path[:0]=[T,T+"/tests"]
import json,pathlib,shutil,tempfile
from datetime import datetime
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import signals as S
from freesail.api import sail_keys as K
L=lambda w:[(e.tick,e.kind,e.text) for e in w.log.all()]
H=lambda w:[(e.tick,e.kind,e.text) for h in w.hulls.values() if h is not w.players for e in h.log.all()]
LK=lambda w:[(x["tick"],x["kind"],x["meaning"][:20]) for x in S.vessel_locker(w.vessels.find("Harpy")).log]
OUT=pathlib.Path(out); OUT.mkdir(parents=True,exist_ok=True)
def make(cap):
    from tests.test_known_truths import CUTTER,_sea_at
    w=_sea_at(49.5,-5.5,CUTTER,datetime(1805,6,12,23,0),climatology=True,sky={"weather":"clear","visibility":"the horizon"},crewed={"cap":cap})
    e=w.world_order('ship: a brig-sloop "Harpy" of Britain at 49 30 N 5 27.2 W, bound for Falmouth, intent: bound for Falmouth'); assert e.data["result"]=="done",e.text
    w.run(60); w.submit("heave to"); w.world_order('ship "Harpy": under the orders of the ship'); w.submit("make the signal to heave to"); return w
if mode=="make":
    for cap in (0,1):
        for at in (100,121,150,181,200,260,400):
            w=make(cap); w.run(at-w.clock.tick); f=OUT/f"cap{cap}-{at}.json"; replay.save_to_file(w,f); a=[L(w),H(w),LK(w)]; w.run(900); json.dump([a,[L(w),H(w),LK(w)]],open(str(f)+".log","w")); print(f.stem,a[2],"->",LK(w),[x for x in L(w) if x[1]=="signal.answered"],"crewed",len(H(w)))
else:
    for f in sorted(OUT.glob("cap*-*.json")):
        play,on=[[[tuple(x) for x in y] for y in z] for z in json.load(open(str(f)+".log"))]; r=[]
        for road in ("checkpoint","journal",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(f,t/f.name)
            if road=="checkpoint": shutil.copy(f.with_suffix(".checkpoint"),t/(f.stem+".checkpoint"))
            try:
                if road in("checkpoint","journal"): w,rep=replay.load_report(t/f.name,ship_factory); how=rep.how
                else: w=replay.replay(replay.load_file(f),ship_factory,road=road); how="replay"
                a=(L(w)==play[0],H(w)==play[1],LK(w)==play[2]); w.run(900); r.append((road,how,all(a),(L(w)==on[0],H(w)==on[1],LK(w)==on[2])))
            except Exception as e: r.append((road,"RAISED",repr(e)[:200]))
        print(f.stem,r,flush=True)
```
