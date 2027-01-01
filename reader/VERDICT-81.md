# Verdict 81: package 151's second bundle, `abb550de2`: the saves' road and the shared core

**NOT YET. One must:** after the first ship has gone down, a director who stands by until a bell is never woken again. The least mend is three lines, tried.

The rest of what I was asked holds. Read on Python 3.11 against its successor `f37c9b777` ("before" below). Every model was a stand-in of mine; no command-line agent program was started. OBSERVED is what I ran; READ is what I only read. Player B plays the bundle; I did not read its boats or its quays.

## The must (OBSERVED)

The bundle says the director goes on. Its sample is now given in the lost ship's place, but nobody strikes that ship's bell any more, and a stand-by until a bell waits for that bell.

| the director stands by until | the ship afloat | the ship gone (five hours of the game) |
|---|---|---|
| eight bells (the tool's own default) | woken at the bell | woken by her going down, then never |
| six bells | woken at each | the same: never |
| one bell, noon | not played | the same: never |
| 1 hour | every hour | every hour, as it should |

Before this bundle the director fell silent altogether, so it is no worse than that; but the claim is untrue on the default word. The tests are green because their director is sampled every 150 seconds and never stands by.

**Least mend, tried:** in `Vessels._director_in_a_hull_gone` (`world/ships.py`), before `director.on_tick()`, write her bell in her own log when `world.clock.bells_struck()` gives one, as `World._second` does (`clock.bell`, with its `bells`). Eight bells and six bells then wake it, and both replays give the play's own log.

## What the lead asked

1. **A game saved before the first hull founders, and after, by the three roads (OBSERVED): right.** A model's station or two aboard her (officer, lookout), its turn open or standing by; sunk on a bell, off it, on the minute; another sail near, and none: 28 plays. Each replays by the transcript and by the acts to its own log in every ship. The stations end in the same second on each road, and no bell is struck out of its place: the lost ship strikes none. Checkpoints made before her end open and lose her rightly.
2. **A save of the trunk in which she has already foundered (OBSERVED).**
   - **By its journal:** as the report says. She is lost at the same tick, he is in her launch, and the load says so.
   - **By its checkpoint, the ordinary way: she is not marked gone.** The launch is still "a boat of hers", `come alongside` still hoists him in to a ship gone down, and a model's station aboard her is still held and never sampled. That is as the trunk leaves it, and nothing is refused. But such a game, played on and saved again, no longer replays by its journal to its own log, which on the trunk it does. The first should, below.
3. **Does the release of a done vessel move an older save or a day? (OBSERVED) No.** 76 half hours of six scenarios (the Channel observed, the prize home, the first action, the blockade, the encounter, a convoy) give the same log in every ship, before and after. No crewed ship left the sea in those, so I also sank or took away a crewed brig with other sails near, with and without a model as her captain: the same log on both builds, and the older build's saves replay on this one by both roads. (Three of the eight saves were not reached in my time limit.)
4. **The director's sample when her vessel is gone.** Whole in form, and it opens without error. But what it tells is the lost ship's: `state` has a "watch on deck: starboard, 141 hands", and the sample's log is empty, so the director hears nothing of what the player does in the launch. `truth` and `chart` read from where the player is. A director's seat of a model aboard her ends, and the director's log says so; a new seat given afterwards goes to the launch and keeps its hours.

## Traced: is the model told before its session ends?

- **By the bridge (OBSERVED, 16 plays with its call waiting): yes, at once.** What it reads is: "You stood by until eight bells; that wait is over. The station is released: stood down by the world: the Amazon has gone down. The game is saved; nothing more is asked of you here." Its later calls say the same. The harbour's command-line sessions read the game through this same bridge (READ).
- **By the harbour's API and local doors (the runner's own loop with a stub, OBSERVED): the door is told and the model is not.** The same sentence is the last line in the door's window; the model is not asked again. So it is with every stand-down at that door.
- **THE NEW WORDS REACH NOBODY.** "The Amazon has gone down. Your station was aboard her, and ends with her." was read in none of these plays. It is put in the next sample's notices, and a released station has no next sample. The test finds it in the list, not in what a model reads. So the owner is asked to settle words that no model would see. To say them, they must go into the release's own reason; or the sentence above is enough and the notice can go.
- **A model that comes back** is seated in the launch, the ship followed, at the station it asks for, and its brief and `state` speak of the launch. That is right; but see fault B.

## Faults of the trunk, for numbers (OBSERVED on both builds)

- **A. Another build's save, opened by its journal while the captain is in a boat: the stations of his ship stay "driven" by the replay for good.** They are never sampled, and a stand-down does nothing to them. In this bundle it shows as a seat that outlives the ship without a word. The cause is in `replay`: the save's first block is taken up on the hull followed (`hull.agents`) and not on the first hull. Putting `world.first_hull.agents` there mended it in my trial.
- **B. A boat strikes no bell, so a model at a station in a boat who stands by until eight bells is never woken** (four hours, no turn). That is the default word, and a captain who has the deck may wait for nothing but a bell or an event.
- **C. A model who is captain of another ship is told nothing when she sinks.** Her hull goes, its station is never released, and its calls are answered as if it still waited.

## Shoulds and edges

1. An older save with her already gone, opened by its checkpoint (2 above): mark her gone at the load, where `gained` gives what is missing. It was the owner's own first check, so an owner's save of that kind may exist.
2. The director's `state` and `readings` after she is gone should be the launch's, as `truth` and `chart` are.
3. The new words (above).
4. `_stations_end_with_her` passes over any error of a stand-down in silence; a fault there would hide itself.

## What ran

`test_first_hull_gone`, `test_whose_books`, `test_boat_to_the_quay`, `test_ship_lost_in_the_replay`, `test_director`, `test_ship_changed`, slow in, three workers: **321 passed**. No consent file is in the diff.

## Not checked

Its join with stage 19; the boats, the quays and the coxswain in play; the pinned days by their own tests; the player aboard her when she goes down (the report says it is not built); a real harbour session's process; Windows; the whole suite.

## The probes

Run from the tree read, each under a time limit, in a clean environment whose PATH holds only decoys; the first argument is the tree. The first block is the set-up of the rest.

```python
import sys,json,pathlib,tempfile,threading,time
TREE=sys.argv[1]; sys.path.insert(0,TREE); sys.path.insert(0,TREE+"/tests")
from test_mcp_server import Game,WEIGHTS
from test_kept_seat import read_whole
from freesail.agents import consent,mcp_server as M
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from freesail.world.water import WaterState
from tests.test_crews import hove_to_world
AT=[0]; whole=World._second
def second(self):
    whole(self)
    if AT[0] and self.is_followed and self.clock.tick==AT[0]:
        with self.as_hull(self.first_hull): self.water._founder(WaterState(),AT[0])
World._second=second
ROWS=lambda w:[(k,e.tick,e.kind,e.text) for k,h in [("first",w.first_hull),*[(i,x) for i,x in w.hulls.items() if x is not w.first_hull]] for e in h.log.all()]
def new(sts=("officer",),leave=True,sink=1800):
    AT[0]=sink; w=hove_to_world(); g=Game(pathlib.Path(tempfile.mkdtemp()),world=w); consent.Record(WEIGHTS,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent"); bs=[]
    for st in sts: bs.append(br(g,st))
    g.driver.tick(80)
    if leave:
        for o in ("go to the boat","out oars","give way","steer north"): e=w.submit(o); assert e.kind!="order.rejected",e.text
    return g,w,bs
def br(g,st,wait=0.0):
    b=M.Bridge(GameClient("http://localhost:8000",st,http=g.http),WEIGHTS,wait=wait,slice_s=0.05,tell_owner=lambda t:None); f=b.serve("state",{})
    try: read_whole(b,f)
    except Exception as e: b.first=f
    b.first=f; return b
def roads(w):
    d=json.loads(json.dumps(w.save())); o=[]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try:
            c=replay.replay(json.loads(json.dumps(d)),ship_factory,road=r); A,B=ROWS(w),ROWS(c); dif=next(((x,y) for x,y in zip(A,B) if x!=y),None); s=c.save()
            o.append((A==B,s.get("station_acts")==d.get("station_acts"),{k:h.agent.released for k,h in c.first_hull.agents.items()},[str(z)[:220] for z in dif] if dif else len(A)-len(B)))
        except Exception as e: o.append(repr(e)[:300])
    return o

# her stations, by the three roads
  for sink in (1800,1000,1020):
   for sts in (("officer",),("officer","lookout")):
    for turn in ("standing by","turn open"):
      g,w,bs=new(sts,sink=sink)
      if turn=="standing by": [b.serve("stand_by",{"until":"eight bells"}) for b in bs]
      else: g.driver.tick(300)
      g.driver.tick(sink-60-w.clock.tick); p0=roads(w); g.driver.tick(300)
      rel=[(e.tick,e.kind,e.text[:150]) for e in w.first_hull.log.all() if e.tick>=sink and e.kind in("agent.stopped","clock.bell","hull.foundered","water.foundered")]
      print("== sinks",sink,sts,turn,"| gone",w.first_hull.__dict__.get("gone_from_the_sea"),rel[:4]); print("   before her end",[x[0] for x in p0],"| after: transcript, acts",roads(w))
      for st,b in zip(sts,bs): print("   the model at",st,"then:",b.serve("stand_by",{"until":"eight bells"}).replace("\n"," ")[:500])
      b=br(g,sts[0]); print("   a program that comes back:",b.phase,"|",str(b.first).replace("\n"," ")[:500]); print("   after that, roads",roads(w),flush=True)

# a model whose call waits as she goes
SAY="Your station was aboard her"
def sail(w,km=0.01,sailname="a merchant brig"):
    here=w.position; dm=lambda x,p,n:f"{int(abs(x))} {(abs(x)-int(abs(x)))*60:.2f} {p if x>=0 else n}"
    e=w.world_order(f'ship: {sailname} "X" of Britain at {dm(here.lat_deg+km,"N","S")} {dm(here.lon_deg,"E","W")}, bound for Falmouth'); assert e.data.get("result")=="done",e.text
print("== a live model whose call waits as she goes down; what it reads; then its next calls")
for near in (0,1):
  for sink in (1000,1741,1800,1770):
    for st in ("officer","lookout"):
      g,w,bs=new((),sink=sink,leave=False)
      if near: sail(w)
      b=br(g,st); 
      for _ in range(6): t=b.serve("stand_by",{"until":"eight bells"})
      for o in ("go to the boat","out oars","give way","steer north"): e=w.submit(o); assert e.kind!="order.rejected",e.text
      g.driver.tick(sink-5-w.clock.tick); 
      for _ in range(6): t=b.serve("stand_by",{"until":"eight bells"})
      b.wait=20.0; got=[]; th=threading.Thread(target=lambda:got.append(b.serve("stand_by",{"until":"eight bells"}))); th.start(); time.sleep(.3); g.driver.tick(130); th.join(30)
      b.wait=0.0; more=[b.serve("stand_by",{"until":"eight bells"}) for _ in range(3)]
      allt=" || ".join([*got,*more]); rel=[(e.tick,e.kind) for e in w.first_hull.log.all() if e.tick>=sink and e.kind in("agent.stopped","clock.bell")]
      w.run(200); print("near" if near else "none",sink,st,rel,"| the first thing read:",(got or ["-"])[0].replace("\n"," ")[:230],"| 'gone down' read",allt.count("has gone down"),"the new words read",allt.count(SAY),"| roads",roads(w),flush=True)

# what comes back
NEW="gone" in dir(__import__("freesail.world.hulls",fromlist=["x"]))
print("== what comes back finds")
for st in ("officer","captain","lookout"):
    g,w,bs=new((st,) if st!="captain" else ("officer",),sink=1000); g.driver.tick(1400-w.clock.tick)
    print(st,"| first hull's stations",{k:h.agent.released for k,h in w.first_hull.agents.items()},"| followed",w.followed)
    b=br(g,st); print("  back:",b.phase,"|",str(b.first).replace("\n"," ")[:160]); fh=w.first_hull
    where=[(i,k) for i,h in w.hulls.items() for k,x in (h.__dict__.get("agents") or {}).items() if not x.agent.released]; print("  held now:",where,"| hull gone:",fh.__dict__.get("gone_from_the_sea"))
    n=len(fh.log.all()); 
    for call in (("state",{}),("readings",{}),("submit_order",{"text":"make sail"}),("stand_by",{"until":"eight bells"})):
        try: t=b.serve(*call)
        except Exception as e: t="RAISED "+repr(e)[:200]
        print("   ",call[0],"->",t.replace("\n"," ")[-420:])
    k=len(getattr(fh.agents.get("officer of the watch" if st!="lookout" else "lookout"),"turns",[]) or [])
    g.driver.tick(4000); print("  an hour and more on:",b.serve("stand_by",{"until":"eight bells"}).replace("\n"," ")[:400]); print("  held now",[(i,k) for i,h in w.hulls.items() for k,x in (h.__dict__.get("agents") or {}).items() if not x.agent.released],[x[3][:120] for x in ROWS(w) if x[1]>1400 and x[2].startswith("agent")][-3:]); print("  roads",roads(w),flush=True)

# the director's stand-by
from freesail.agents import director as D; W8="made-up-director-3"
def go(sink,leave,until,near=0):
    AT[0]=sink; w=hove_to_world(); g=Game(pathlib.Path(tempfile.mkdtemp()),world=w); consent.Record(W8,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent"); D.set_brief(w,"quiet-passage",source="the test")
    b=M.Bridge(GameClient("http://localhost:8000","director",http=g.http),W8,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); read_whole(b,b.serve("state",{}))
    if leave:
        for o in ("go to the boat","out oars","give way","steer north"): w.submit(o)
    b.serve("stand_by",{"until":until}); h=w.first_hull.agents["director"]; seen=[]; n=len(h.turns)
    for k in range(60):
        g.driver.tick(300); new=h.turns[n:]; n=len(h.turns)
        for t in new:
            c=getattr(t,"content",None)
            if isinstance(c,dict) and "reason" in c: seen.append((w.clock.tick,str(c["reason"])[:70]))
        for _ in range(4):
            r=b.serve("stand_by",{"until":until})
            if "Standing by until" in r or "standing by already" in r: break
    print("sinks",sink,"in the launch",bool(leave),"until",until,"| gone",w.first_hull.__dict__.get("gone_from_the_sea"),"| turns opened:",seen[:9],"| budget",str(getattr(D,"budget_words",lambda w:"")(w))[:160],flush=True)
for a in ((0,1,"six bells"),(1000,1,"six bells"),(0,1,"1 hour"),(1000,1,"1 hour"),(0,0,"1 hour")): go(*a)

# the runner's loop
# the runner's own loop, with a stub for the model: what the model was sent, and what the door printed, as she goes down
import io
from freesail.agents import local as L
from freesail.agents.remote import Reply
from freesail.agents.model import ToolCall
class Stub:
    failed=None;last_error="";cut_off="";offered_tools=None;failures=0
    def __init__(s,slow=0): s.sent=[];s.slow=slow
    def reply(s,turns):
        s.sent.append([json.dumps(t.content,default=str) for t in turns]); time.sleep(s.slow)
        return Reply("",(ToolCall("stand_by",{"until":"eight bells"}),))
for slow in (0,1.5):
    g,w,_=new((),sink=1000,leave=False); W8="made-up-model-of-the-watch-8"; consent.Record(W8,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent")
    c=GameClient("http://localhost:8000","officer",http=g.http); first=c.station(W8,"runner"); m=Stub(); out=io.StringIO(); rc=[]
    th=threading.Thread(target=lambda:rc.append(L.run(c,m,first,inp=io.StringIO(),out=out,poll_wait=.3)),daemon=True); th.start(); time.sleep(3)
    for o in ("go to the boat","out oars","give way","steer north"): w.submit(o)
    g.driver.tick(990-w.clock.tick); time.sleep(2); m.slow=slow
    if slow: w.submit("ask the officer of the watch how she heads"); time.sleep(.5)
    n=len(m.sent); g.driver.tick(100); th.join(15)
    print("model slow",slow,"| door's code",rc,"| asked again after she went",len(m.sent)-n,"| 'gone down' in anything the model was sent:",any("has gone down" in x for s in m.sent for x in s),"| the door's last lines:",out.getvalue().strip().splitlines()[-2:])

# older saves (make on the older build, open on this)
# make (older build): saves before she founders, after it in the launch, after it hoisted in to her; near a sail and not; with a model's station. open: each by the checkpoint and the journal
import shutil
from freesail.world.knowledge import players_person
from freesail.world import boats as B
MODE,OUT=sys.argv[2],pathlib.Path(sys.argv[3]); OUT.mkdir(parents=True,exist_ok=True)
def where(w):
    p=players_person(w); fh=w.first_hull
    return dict(tick=w.clock.tick,he=str(getattr(p,"hull",None)),followed=str(w.followed),gone=bool(fh.__dict__.get("gone_from_the_sea")),held=[(i,k) for i,h in w.hulls.items() for k,x in (h.__dict__.get("agents") or {}).items() if not x.agent.released],inlist=any(v.crew is fh for v in w.vessels.vessels if v.crew is not None))
if MODE=="make":
    for near in (0,1):
        for model in (0,1):
            g,w,bs=new(("officer",) if model else (),sink=1000,leave=False)
            if near: sail(w)
            for o in ("go to the boat","out oars","give way","steer north"): w.submit(o)
            for nm,t in (("before",900),("after",1400)):
                g.driver.tick(t-w.clock.tick); replay.save_to_file(w,OUT/f"near{near}-model{model}-{nm}.json"); print(nm,near,model,where(w))
            e=w.submit("come alongside"); print("  come alongside:",e.text[:120]); g.driver.tick(1500); replay.save_to_file(w,OUT/f"near{near}-model{model}-hoisted.json"); print("  hoisted",where(w),flush=True)
else:
    AT[0]=1000
    for f in sorted(OUT.glob("*.json")):
        for road in ("checkpoint","journal"):
            t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(f,t/f.name)
            if road=="checkpoint": shutil.copy(f.with_suffix(".checkpoint"),t/(f.stem+".checkpoint"))
            try:
                w,rep=replay.load_report(t/f.name,ship_factory); a=where(w); words=[x[:260] for x in rep.words if "another build" not in x]; n=len(w.log.all()); w.run(200); b=where(w); e=w.submit("come alongside"); 
                told=[x.text[:110] for h in w.hulls.values() for x in h.log.all() if x.kind in("agent.stopped","boat.ship_gone") and x.tick>=1000]
                print(f.stem,"|",rep.how,"|",a,"| 200 s on",{k:v for k,v in b.items() if v!=a[k] and k!="tick"},"|",told,"| come alongside:",e.text[:100],"|",words)
                print("     its own save then replays:",[x[:3] if isinstance(x,tuple) else x for x in roads(w)],flush=True)
            except Exception as e: print(f.stem,"|",road,"RAISED",type(e).__name__,str(e)[:400],flush=True)

# faults A and B
A={"name":"another","rules":"0"*16}
if sys.argv[2]=="bell":
    g,w,bs=new(("officer",),sink=1000); g.driver.tick(1400-w.clock.tick)
    for st in ("captain","lookout"):
        b=br(g,st)
        for _ in range(5): t=b.serve("stand_by",{"until":"eight bells"})
        h=w.own.agents[{"captain":"captain","lookout":"lookout"}[st]]; n=len(h.turns); g.driver.tick(4*3600); print("in the launch,",st,"stands by until eight bells; four hours on: turns opened",len(h.turns)-n,"|",b.serve("stand_by",{"until":"eight bells"}).replace("\n"," ")[:160])
else:
    g,w,bs=new(("officer",),sink=1000); g.driver.tick(900-w.clock.tick); d=json.loads(json.dumps(w.save()))|{"build":A,"builds":[A]}; p=g.tmp/"x.json"; p.write_text(json.dumps(d)); c,rep=replay.load_report(p,ship_factory); h=c.first_hull.agents["officer of the watch"]; x=h.driven; c.run(200); print(rep.road,"driven after the load",x,"| after she goes: released",h.agent.released,h.agent.released_reason)
```
