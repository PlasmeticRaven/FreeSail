# VERDICT 93: package 151's third bundle, `379fea5fa`: the saves' road

**PASS.** Three commits: 601d07694 (657), b657a9c14 (216), 69a1acd2d (656). My part is the saves' road; the stations' side is the officer's reader's.

"The trunk" is 1499aedb1, the twelfth merge, which lies under it; its own code made the older saves here. OBSERVED is what I played, by stand-in models at the bridge; READ is what I have from the code alone.

## 657, and the builder's NOT TESTED: a game in which the boat's bell woke a station (OBSERVED)

A captain or a lookout in the launch stands by until eight bells; the ship afloat, and the ship gone. Four games.
- Each is woken at eight bells, told "eight bells", and the boat's log has the waking and no bell struck.
- **The replay of such a game: right**, by transcript and by acts. So is a save made before the bell, opened and played over it, and a save made after it.

**The trunk's saves, where nobody was woken: right by the game's own load.** I looked here for a must, because the new rule would wake the station in a replay where the play did not.
- As saved by the trunk: by checkpoint, and by journal (the loader goes by the acts, as another build's). Where the ship is afloat, every log is the play's. Where she has gone down, the one difference is the line of her loss, which is the package's earlier and known one.
- Opened by checkpoint, played on and saved here: the save names both builds, so the loader goes by the acts, and every log is the play's.
- **Forced by the transcript, a road the loader does not take for such a save**, a game already past eight bells on the trunk gets a waking at eight bells that never happened. It is an edge: it would matter only if that choice of road were ever changed.

## 216: a model captain of another ship that founders (OBSERVED)

A brig with a model as her captain, founders; the player aboard his own ship, and in the launch; with a director's seat, and without. Four games.
- Her captain is stood down by the world and told at the next call, to the letter: "The station is released: stood down by the world: the X has gone down. The game is saved; nothing more is asked of you here." On the trunk they were answered for good as if still waiting.
- Replays by both roads: our log, the director's log and the seats are the play's.
- **The trunk's saves, before her end and after it:** by checkpoint and by journal as played; played on, saved and replayed, the play's again. (Seven of eight by both; the last pair was cut by my time limit, and is the twin of one that is right.)
- A director's seat on her ends once, in the same words as on the trunk.

I compared her own log in the play only: she is out of the game after her end, so a replay keeps no log of hers to set beside it.

## 656: he is in a boat at the save's end (OBSERVED)

The trunk's saves, opened by their journal here and on the trunk: an officer aboard his ship; an officer and a lookout; an officer aboard and a lookout in the launch; a captain's station in the launch alone. Each as made, and marked as another build's.
- Here every station is handed back, is sampled at the end of its ten minutes, and is stood down when I then sink the ship. The game's next save replays by both roads.
- On the trunk, marked as another's, the ship's stations stay the replay's for good, and the next save does not replay by the transcript.

## The rest: a list, holding nothing

1. 657's edge by the transcript, above.
2. Seats: for a save with a director's seat on the lost ship, opened by journal, the loader says "1 entry differs" in the director's own notes. The same on the trunk.

## What ran

Python 3.11, Linux, stand-ins only; no real agent program, model or client was started. `test_first_hull_gone`, `test_bell_in_a_boat`, `test_model_captain_sunk`, `test_replay_with_the_captain_in_a_boat`, `test_ship_lost_in_the_replay`, `test_checkpoint_of_a_ship`, `test_boat_command`, `test_seat_ends_on_a_bell`, `test_clock_fault`, slow in: 228 passed. No consent file is in the diff.

## Not checked

The long suite. A boat's bell other than eight bells in my own plays. A station of another ship's boat. Player B's second-ship must, which is to come.

## The probes

657, `make` on the trunk and `open` on each:

```python
# stations in a boat standing by until a bell (657). make|open folder
exec(open(__file__.rsplit("/",1)[0]+"/w0.py").read())
import shutil
MODE,OUT=sys.argv[2],pathlib.Path(sys.argv[3]); OUT.mkdir(parents=True,exist_ok=True)
T=lambda w:[(i,k,h.agent.samples,h.agent.released,bool(h.agent.standing_by),getattr(h,"driven",None)) for i,x in w.hulls.items() for k,h in (x.__dict__.get("agents") or {}).items()]
def say(b,u): 
    for _ in range(6):
        t=b.serve("stand_by",{"until":u})
        if "tanding by until" in t or "already" in t: break
    return t
def put(w,n): replay.save_to_file(w,OUT/f"{n}.json"); (OUT/f"{n}.txt").write_text(json.dumps([ROWS(w),T(w)])); print("  ",n,w.clock.tick,T(w),flush=True)
woke=lambda w:[(k,t,x[:80]) for k,t,c,x in ROWS(w) if "sampled again" in x and t>1500][:8]
if MODE=="make":
    for sink in (0,1000):
        for st in ("captain","lookout"):
            for u in ("eight bells","three bells"):
                g,w,bs=new((),sink=sink); g.driver.tick(1400-w.clock.tick); b=br(g,st); say(b,u); n=f"s{sink}-{st}-{u[:5]}".replace(" ","")
                g.driver.tick(1700-w.clock.tick); put(w,n+"-before"); g.driver.tick(7800-w.clock.tick); put(w,n+"-after"); print("     woken",woke(w),"roads",[x[0] if isinstance(x,tuple) else x for x in roads(w)],"|",b.serve("stand_by",{"until":u}).replace("\n"," ")[:130],flush=True)
else:
    for p in sorted(OUT.glob("*.json")):
        sink=int(p.stem.split("-")[0][1:]); AT[0]=sink; was=json.loads((OUT/(p.stem+".txt")).read_text())
        for how in ("checkpoint","journal","acts"):
            t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(p,t/"a.json"); how=="checkpoint" and shutil.copy(p.with_suffix(".checkpoint"),t/"a.checkpoint")
            try:
                w=replay.replay(json.loads(p.read_text()),ship_factory,road=replay.BY_ACTS) if how=="acts" else replay.load_report(t/"a.json",ship_factory,replay_anyway=True)[0]
                a=json.loads(json.dumps(ROWS(w))); d=next(((x,y) for x,y in zip(was[0],a) if x!=y),None); print(p.stem,how,"| as played",a==was[0],[str(z)[:150] for z in d] if d else len(a)-len(was[0]),"| now",T(w))
                if how=="checkpoint":
                    w.run(7900-w.clock.tick if w.clock.tick<7800 else 600); print("      played on: woken",woke(w)[-2:],"its save replays",[(x[0],x[3] if not x[0] else "") if isinstance(x,tuple) else x for x in roads(w)])
            except Exception as e: print(p.stem,how,"ERR",repr(e)[:200])
            sys.stdout.flush()
```

656, and the error planted in play:

```python
# 656: another build's save by its journal, he in the launch. make|open folder ; fault: an error planted in play
exec(open(__file__.rsplit("/",1)[0]+"/w0.py").read())
import shutil
A={"name":"another","rules":"0"*16}
T=lambda w:[(i,k,h.agent.samples,"rel" if h.agent.released else "held","driven" if h.driven else "") for i,x in [("first",w.first_hull)]+[(i,x) for i,x in w.hulls.items() if x is not w.first_hull] for k,h in (x.__dict__.get("agents") or {}).items()]
if sys.argv[2]=="make":
    F=pathlib.Path(sys.argv[3]); F.mkdir(parents=True,exist_ok=True)
    for n,first,inboat in (("officer",("officer",),()),("two",("officer","lookout"),()),("both",("officer",),("lookout",)),("boat",(),("captain",))):
        g,w,bs=new(first,sink=0); g.driver.tick(300); bs+=[br(g,s) for s in inboat]
        for b in bs: b.serve("stand_by",{"until":"10 minutes"})
        g.driver.tick(200); replay.save_to_file(w,F/(n+".json")); print(n,T(w),flush=True)
elif sys.argv[2]=="open":
    for p in sorted(pathlib.Path(sys.argv[3]).glob("*.json")):
        for other in (0,1):
            AT[0]=0; t=pathlib.Path(tempfile.mkdtemp()); d=json.loads(p.read_text()); (t/"a.json").write_text(json.dumps(d|({"build":A,"builds":[A]} if other else {})))
            w,r=replay.load_report(t/"a.json",ship_factory,replay_anyway=True); a=T(w); AT[0]=w.clock.tick+700; n0=len(w.first_hull.log.all()); w.run(660); b=T(w); w.run(140); c=T(w)
            k=AT[0]; rr=roads(w); print(p.stem,"another's" if other else "as made",r.road,a,"| 11 min on",b,"| after she sinks",c,"| its save replays",[x[:1] if isinstance(x,tuple) else x[:120] for x in rr],flush=True)
else:
    from freesail.agents import harness
    def boom(*a,**k): raise RuntimeError("planted")
    for where in ("_said_as_it_left","_release"):
        g,w,bs=new(("officer",),sink=1000); g.driver.tick(1010-w.clock.tick); old=getattr(harness.Harness,where); setattr(harness.Harness,where,boom)
        try: g.driver.tick(60); e="no error out"
        except Exception as x: e=repr(x)[:100]
        print(where,"|",e,"| stopped at",w.clock.tick,"fault",bool(w.fault),"| order:",w.submit("steer south").text[:160])
        p=g.tmp/"s.json"; 
        try: replay.save_to_file(w,p)
        except Exception as x: print("   save:",repr(x)[:120])
        for again in ("the error still there","the error gone"):
            if again.endswith("gone"): setattr(harness.Harness,where,old)
            try:
                x,r=replay.load_report(p,ship_factory,replay_anyway=True); q="opened by "+r.how+f" at {x.clock.tick}"
                try: x.run(100); q+=f", runs on to {x.clock.tick}, fault {bool(x.fault)}, officer {T(x)}"
                except Exception as z: q+=" then "+repr(z)[:80]+f" at {x.clock.tick}"
            except Exception as z: q="LOAD "+repr(z)[:120]
            print("   ",again,":",q,flush=True)
```

216:

```python
# 216: a model captain (and lookout) of the brig X; she founders. make|open folder
exec(open(__file__.rsplit("/",1)[0]+"/w0.py").read())
import shutil
from freesail.agents import director as D
from freesail.world.orders import director_seats
HIT=[0]; w0s=World._second
def sec(self):
    w0s(self)
    if HIT[0] and self.is_followed and self.clock.tick==HIT[0]:
        for h in list(self.hulls.values()):
            if str(h.id)!=str(self.first_hull.id) and not getattr(getattr(h.ship,"spec",None),"oars",None):
                with self.as_hull(h): h.water._founder(WaterState(),HIT[0])
World._second=sec
DL=lambda w:[e.text for e in D.log_of(w).entries if e.kind=="director.seat"]
def sail(w,km=0.01):
    here=w.position; dm=lambda x,p,n:f"{int(abs(x))} {(abs(x)-int(abs(x)))*60:.2f} {p if x>=0 else n}"
    e=w.world_order(f'ship: a merchant brig "X" of Britain at {dm(here.lat_deg+km,"N","S")} {dm(here.lon_deg,"E","W")}, bound for Falmouth, intent: bound for Falmouth'); assert e.data.get("result")=="done",e.text
def bx(g,st): 
    b=M.Bridge(GameClient("http://localhost:8000",st,http=g.http,ship="X"),WEIGHTS,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); f=b.serve("state",{})
    try: read_whole(b,f)
    except Exception: pass
    b.first=f; return b
WEIGHTS="made-up-captain-8"
MODE,OUT=sys.argv[2],pathlib.Path(sys.argv[3]); OUT.mkdir(parents=True,exist_ok=True)
def cmpr(w,f): s=snap(w); return s[0]==f[0],s[1]==f[1],s[2]==f[2]
snap=lambda w:json.loads(json.dumps([ROWS(w),DL(w),sorted(director_seats(w))]))
if MODE=="make":
    for seat in (0,1):
      for boat in (0,1):
        HIT[0]=1000; AT[0]=0; w=hove_to_world(); g=Game(pathlib.Path(tempfile.mkdtemp()),world=w); consent.Record(WEIGHTS,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent"); w.consent_records_dir=str(g.tmp/"consent"); w.scenario.director={"models":[WEIGHTS],"seats":3,"seats_in_voyage":9}; D.set_brief(w,"quiet-passage",source="t"); sail(w); g.driver.tick(60)
        if seat: print(w.world_order(f"seat: {WEIGHTS} as captain of X for 5 hours","the director").text[:120])
        from freesail.world import crews; b=bx(g,"captain"); vx,x=crews.station_world(w,"X"); print("  ",b.phase,str(b.first)[:200].replace("\n"," "))
        if boat: [w.submit(o) for o in ("go to the boat","out oars","give way","steer north")]
        for _ in range(5): b.serve("stand_by",{"until":"eight bells"})
        print("seat",seat,"boat",boat,b.phase,str(b.first)[:60].replace("\n"," "),[k for k in x.agents])
        for nm,t in (("before",900),("after",1500)):
            g.driver.tick(t-w.clock.tick); n=f"seat{seat}-boat{boat}-{nm}"; replay.save_to_file(w,OUT/(n+".json")); (OUT/(n+".txt")).write_text(json.dumps(snap(w)))
        h=x.agents.get("captain"); print("   her captain released",h.agent.released,"|",b.serve("stand_by",{"until":"eight bells"}).replace("\n"," ")[:230],"| seats",sorted(director_seats(w)),DL(w)[-1:],"| her log's end",[e.text[:90] for e in x.log.all()][-2:])
        f=snap(w); d=json.loads(json.dumps(w.save()))
        for q in (replay.BY_TRANSCRIPT,replay.BY_ACTS): print("   ",q,cmpr(replay.replay(json.loads(json.dumps(d)),ship_factory,road=q),f),flush=True)
else:
    HIT[0]=1000
    for p in sorted(OUT.glob("*.json")):
        f=json.loads((OUT/(p.stem+".txt")).read_text())
        for cp in (1,0):
            t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(p,t/"a.json"); cp and shutil.copy(p.with_suffix(".checkpoint"),t/"a.checkpoint")
            w,r=replay.load_report(t/"a.json",ship_factory,replay_anyway=True); print(p.stem,r.how,r.road,"| ours, the director's log, seats as played",cmpr(w,f),[x[:150] for x in r.words if "differ" in x or "parted" in x],"stations driven",[(i,k) for i,x in w.hulls.items() for k,h in (x.__dict__.get("agents") or {}).items() if h.driven])
            w.run(1700-w.clock.tick if w.clock.tick<1700 else 300); s=snap(w); d=json.loads(json.dumps(w.save())); print("     played on, saved:",[cmpr(replay.replay(json.loads(json.dumps(d)),ship_factory,road=q),s) for q in (replay.BY_TRANSCRIPT,replay.BY_ACTS)],flush=True)
```
