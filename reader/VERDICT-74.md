# Verdict 74: package 153's bundle (b7f250f64), two things only

**b7f250f64a0867b87a860ecb765d7096f486d082: NOT YET, for one must of one line. Its mend is tried.**

Read for two things: fault 572's road at the opening of a save, and where the bundle meets package 152's line. The
officer's reader has the whole. Against the trunk 361853dea. Python 3.11; every model a stand-in.

## THE MUST: a model that returns to a game the trunk saved at its closing meets an error

On the trunk a model has the officer's station, and the owner ends the game at the harbour. That save is opened here by
its checkpoint, and the same model comes back through the bridge: `AttributeError: 'AgentState' object has no attribute
'forbidden'`. It has no brief, and the station is left marked as held, with the deck, and nobody there. The trunk gives
the same save its station and its brief.

`Harness.reseat` reads `a.forbidden` bare, and a checkpoint from before has no such field. Everywhere else the bundle
reads it by `getattr`. **Mend, tried:** `if getattr(a, "forbidden", None):`. The model then has its station, the deck and
its leave. A test needs a checkpoint with the field taken out; by the journal alone nothing is wrong.

## 1. The deck at the opening (OBSERVED)

Six saves made on the trunk (two holders, one, none, one paused with the deck given on, a closing with one officer, a
closing with two), each opened at the harbour by the checkpoint and by the journal alone; and six made here, opened on
the trunk.

- **All twelve open by both roads,** and go on. This build's saves open on the trunk, and the trunk's here.
- **Two holders, by the checkpoint:** the one last given it keeps it, the other is relieved, and it is said at the
  opening. Nothing else of the log is changed.
- **One, none, the paused:** the deck is as it was.
- By the checkpoint the log is as played in every one.

## 2. Package 152's line (OBSERVED)

- **A no is held over and told** to the same model in its first words, beside the deck and the whole authority. It goes to
  no other model, and ends where the captain stood it down or it left of its own word.
- **"I have the deck"** ends a deck held over and says so; its leave is had again without the deck.
- My eighteen plays of leavings and stand-downs are as they were.
- Each of these games replays as played by both roads.

## An older game that parts when it is replayed

By its checkpoint, which is how a player opens a save, nothing parts. It parts only where the checkpoint is not beside the
save (the `.json` moved alone) and such a thing was said. It is told at the opening, in words: that its replay parted,
between which times, that from there the ship's log is another game's, and what was first noticed. I saw it for a deck
given from one officer to another; for a no and for "aye" I read it.

## For a line each (they hold nothing)

- **SHOULD: two can still have the deck from an older save.** (a) By the journal alone, a save with two holders still has
  two, and nothing is said: the page's "by the replay there are never two" is not so, since the stations' acts give it
  back. (b) A trunk closing with two decks held over: both models return and both have it, by either road.
  `one_deck_at_load` looks at a checkpoint's held stations alone. No worse than the trunk; the next "I have the deck"
  takes it from all.

## What ran

Slow tests in, none failed, with the mend in: **198** (one_deck_153, captains_no_153, session_kept).

## Probe

```python
import shutil,traceback
MODE,OUT=sys.argv[2],pathlib.Path(sys.argv[3]); SECOND="second officer"
Lg=lambda w:[(e.tick,e.kind,e.text) for e in w.log.all()]
def has(w): return [n for n,h in w.agents.items() if h.agent.deck]
def keep(w,n): replay.save_to_file(w,OUT/f"{n}.json"); json.dump([Lg(w),has(w)],open(OUT/f"{n}.log","w"))
def two():
    s=S0(); b,f=at(s.g,SECOND); read_whole(b,f); b.serve("stand_by",{"until":"eight bells"}); return s,b
if MODE=="make":
    s,b=two(); s.g.world.submit("you may tack ship"); s.g.driver.tick(60); print("second given:",s.g.world.submit("second officer, you have the deck").text[:130]); s.g.driver.tick(60); keep(s.g.world,"two"); print("two",has(s.g.world))
    s,b=two(); s.g.driver.tick(60); keep(s.g.world,"one"); s.g.world.submit("I have the deck"); s.g.driver.tick(60); keep(s.g.world,"none")
    s,b=two(); s.g.driver.tick(60); s.h.pause("the owner's word"); s.g.world.submit("second officer, you have the deck"); s.g.driver.tick(5); keep(s.g.world,"paused")
    for n in ("closed","closed2"):
        s,b=two() if n=="closed2" else (S0(),None); s.g.world.submit("you may tack ship"); s.g.driver.tick(60)
        if n=="closed2": s.g.world.submit("second officer, you have the deck"); s.g.driver.tick(5)
        w=s.g.world; s.g.http.post("/api/harbour/end",json={"lose_unsaved":True}); keep(w,n); print(n,[(k,h.agent.released,bool(getattr(h.agent,"held_over",None))) for k,h in w.agents.items()])
else:
  for f in sorted(OUT.glob("*.json")):
    play,had=json.load(open(OUT/(f.stem+".log"))); play=[tuple(x) for x in play]
    for road in ("checkpoint","journal"):
        g=Game(pathlib.Path(tempfile.mkdtemp())); consent.Record(WEIGHTS,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent"); d=g.tmp/"saves"; d.mkdir(exist_ok=True); p=d/f.name
        for q in OUT.glob(f.stem+"*"):
            if road=="checkpoint" or q.suffix==".json": shutil.copy(q,d/q.name)
        r=g.http.post("/api/harbour/start",json={"load":str(p),"lose_unsaved":True})
        if r.status_code!=200: print(f.stem,road,"NOT OPENED",r.status_code,r.text[:500]); continue
        w=g.driver.world; L=Lg(w); dif=[(a[2][:90],b[2][:90]) for a,b in zip(play,L) if a!=b][:1]; print(f.stem,road,"| how",w.load_report.how,"| log as played",L[:len(play)]==play,dif,"| had",had,"now",has(w),"| words",[x[:230] for x in (w.load_report.words if isinstance(w.load_report.words,(list,tuple)) else [str(w.load_report.words)])])
        for st in ("officer",SECOND):
            if st==SECOND and SECOND not in w.agents: continue
            try: b,x=at(g,st); nm=OFFICER if st=="officer" else SECOND; print("    returns to",st,":",b.phase,"deck",w.agents[nm].agent.deck,"|",one(x,90),"|",[l[2][-120:] for l in Lg(w) if l[1]=="agent.stationed"][-1:])
            except Exception as e: print("    returns to",st,"RAISED",type(e).__name__,str(e)[:160],"| station released",w.agents[OFFICER].agent.released,"seatings",w.agents[OFFICER].agent.seatings)
        try: g.driver.tick(120); print("    two minutes on: has",has(w),"| fault",getattr(w,"fault",None) is not None)
        except Exception as e: print("    TICK RAISED",repr(e)[:150])
```
