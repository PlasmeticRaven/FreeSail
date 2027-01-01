# Verdict 73: package 148's bundle (31ed1ebdc)

**31ed1ebdc4ed253ad76d9fa225c659a23f32f53d: PASS. No must.**

Read: 580's follow-ups, the trunk's merge bac6f6880, the join's commit 9214361b3. Python 3.11; every model a stand-in.

**A correction first.** The word that I had passed 580 (52b1313b1) is a mistake: I had not read it, and no verdict of mine
names it. I have now read its rule in `seats.py` and played it (below), not its whole diff.

## Played

- **A game saved while a director's order waits,** opened through the harbour, by the checkpoint and by the journal alone:
  seven scenes each (saved in the wait; the leaving's own save, plain and for good; saved and THEN it leaves, or stands
  down; the order said twice; given, then saved). In every one:
  - nothing is given, and each order still waiting is closed, and said, once, and not again at the next opening;
  - **a word to leave said in the wait reaches its game:** plain, the next program is asked; for good, refused; said after
    the save was made, the earlier save hears it all the same; a `stand_down` after the save ends nothing of it;
  - played on and saved, the game replays by both roads to its own log, the director's log, its seats and its inputs.
- **The same with the owner following another ship,** before or after the order.
- **Package 152's line under the join:** my eighteen plays of Verdict 68 and the sixteen of fault 593, as they were. **This
  line's clock:** the fourteen orders of Verdict 71, as they were. Nothing of either is lost or done twice in `remote.py`
  or `harbour.py` (read).
- **My should** is in: the new game's exit waits for nobody of the old one.
- **580:** a seat of three hours, saved after one, opened, two hours with nobody there: one hour still, and the director is
  told so; a door comes, and its hours go on to three and end.
- **Saves of two earlier builds** (the trunk's second merge, and package 152's line) open and replay as played.
- No consent file is in the diff; the owner's exit sentences are the trunk's.

## A carried fault of the trunk, for a number

**A seat of hours that ends on a bell parts by the acts.** Play: the stand-down, then the bell. By the acts: the bell, then
the stand-down. Seen on the trunk 361853dea and here, with no load in it, when the seat is taken on a half hour (the game's
first second is one). One taken a minute later replays as played. By the transcript all are as played.

## What ran

Slow tests in, none failed: 65 (last_word_never_cut_short, seat_hours_over_a_load, directors_last_word).

## Probe: a seat of hours and the bell

```python
from freesail.agents import consent
MODEL="made-up-model-of-the-watch-8"
def go(off,how):
    g=Game(pathlib.Path(tempfile.mkdtemp())); w=g.world; consent.Record(MODEL,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent"); w.consent_records_dir=str(g.tmp/"consent"); w.scenario.director={"models":[MODEL],"seats":2,"seats_in_voyage":4}
    g.driver.tick(off) if off else None
    if how=="seat": e=w.world_order(f"seat: {MODEL} as officer for 1 hours","the director"); assert e.data["result"]=="done",e.text
    b=M.Bridge(GameClient("http://localhost:8000","officer",http=g.http),MODEL,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); read_whole(b,b.serve("state",{})); b.serve("stand_by",{"until":"eight bells"})
    g.driver.tick(3900); d=json.loads(json.dumps(w.save())); out=[]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS): c=replay.replay(json.loads(json.dumps(d)),ship_factory,road=r); out.append((r,c.log.digest()==w.log.digest()))
    print("taken at",off,how,out,[(e.tick,e.kind) for e in w.log.all() if e.kind in("agent.stopped","clock.bell") and e.tick>=3500][:3])
for off in (0,60,1800): go(off,"seat")
```
