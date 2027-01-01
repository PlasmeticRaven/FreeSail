# Verdict 75: package 152's bundle (c2f88ff41), carried fault 627

**c2f88ff41b6e0e05fd06e81c00b63d2f06a43bae: NOT YET, for two musts of consent with one cause, each worse than the trunk.
A mend is tried. Carried fault 627 itself is mended, at every door.**

Against the trunk 361853dea. Python 3.11; every model a stand-in; no program of any maker was started.

## THE MUSTS: two stations left in one second, and one answer

One model has the officer's station and the captain's. With the clock stopped it leaves both plainly. One is asked for, and
the question is put.

| It answers | The trunk | Here |
|---|---|---|
| yes | seated | **an error** (`OrderError`: "the consent question is put again before an instance of it is seated"); no station, no brief; and asked again next time |
| no | refused from then on | **asked again at every asking**, at either station |

For either order of leaving. With thirty seconds between the two leavings both rows are as on the trunk.

**Why.** `seating` now puts, of two stations left at one tick, the leaving with no answer before the one that has it. But an
answer is written beside one leaving alone, so the other is unanswered still as the answer is given.

**Mend, tried** (`Desk._after_consent`): the answer is written beside every withdrawal of that model's that has none and
was said at the same tick, on whichever station. Both rows are then as on the trunk; 296 tests green.

```diff
@@ -2276,9 +2276,21 @@ class Desk:
             if left is None and seat.world is not None:
                 left = seat.world.agents.get(seat.left_at)
             if left is not None:
-                left.door_act("asked", seat.model_name, rec.verdict)
-                if rec.verdict == consent.YES and isinstance(left, Harness):
-                    self._answered_yes |= {mark for mark in [_last_left(left)] if mark}
+                # (of two stations left at one tick the one answer is for both)
+                answered = [left]
+                if isinstance(left, Harness) and seat.world is not None:
+                    at = max((x.tick for _, x in _leavings_marked(left)), default=None)
+                    answered += [
+                        h
+                        for _, h in harness_mod.harnesses_of(self.world())
+                        if h is not left
+                        and h.model_name == seat.model_name
+                        and any(x.tick == at and not x.asked for _, x in _leavings_marked(h))
+                    ]
+                for h in answered:
+                    h.door_act("asked", seat.model_name, rec.verdict)
+                    if rec.verdict == consent.YES and isinstance(h, Harness):
+                        self._answered_yes |= {mark for mark in [_last_left(h)] if mark}
             seat.left_at, seat.left_harness = "", None
         if ok and seat.world is not None:
             # the game's one rule once more before a seat is taken: a yes in a second
```

**Of the trunk, and no must here:** the question is open, and the same model meanwhile leaves another station it holds,
thirty seconds on; then it says yes. The same error, here and on the trunk. Nobody is seated by it, and it is asked again;
it should be told in words. One rule would mend both: an answer is for every leaving said before it.

## Carried fault 627 (OBSERVED)

- **As its builder found it:** left at the officer's, a yes at the captain's, seated, stood down, `opt_out` again. Told that
  the question is put again; asked, at either station; seated nowhere unasked. By `opt_out` and the token; at the chat
  door, the API's and the runner's; and by the REPL's own command, turn by turn. The trunk seats it unasked at each.
- **A second and a third time,** each after another yes: a new leaving each time, and one question.
- **Is a leaving now not written that was? No.** The word said twice with no yes between is answered as before and not
  written again; it did nothing before.
- **A no is held to** (but for the musts): said again three times, asked for at both stations after each, refused.
- **The question left unanswered** is put again, as before. **Leaving at the question** is as before.
- **Saves at five moments** (before any leaving; left; seated by the yes; stood down; left again). Opened in the same
  program, all five ask; the trunk asks in two. In a program started again, the two with an unanswered leaving ask, and
  the others seat by the yes in them, as the report says. Both replays give the log and the leavings.
- **Package 152's line beneath:** my eighteen plays of leavings and stand-downs are the trunk's, row for row.

## What ran

With the mend in, slow tests in, none failed: **296** (game_replaced, leaving_in_a_broken_second).

## Not checked

The edge the builder names (two words alike in saves of one second). The second that breaks, but by its test.

## Probe

`ask` is a new program's first call at a station, and its answer.

```python
from freesail.agents import harness as H
from freesail.agents.remote import Reply; from freesail.agents.model import ToolCall
PL=("opt_out",{"reason":"Enough."}); DN=("stand_down",{"note":"All well."}); TK=("say",{"text":OPT_OUT_TOKEN})
def ans(b,t):
    for n,a in (("answer",{"text":t}),("library",{"topic":"primer 6","section":"watches"}),("journal",{"note":"The drill: a line in the journal."}),("stand_by",{"until":"eight bells"})):
        if b.phase=="consent": b.serve(n,a)
    return b
def ask(g,st,t=None):
    b,f=at(g,st); p=b.phase
    if t and p=="consent":
        try: ans(b,t); return f"{st}:{p}->{b.phase}",b
        except Exception as e: return f"{st}:{p}->ERROR {type(e).__name__}",b
    return f"{st}:{p}",b
LV=lambda w:[(k[:3],x.tick,x.how,x.asked) for k,h in w.agents.items() for x in H.leavings_on(h)]
def roads(w):
    d=json.loads(json.dumps(w.save())); o=[]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS): c=replay.replay(json.loads(json.dumps(d)),ship_factory,road=r); o.append((c.log.digest()==w.log.digest(),LV(c)==LV(w)))
    return o
print("== the fault as found")
for word in (PL,TK):
  for after in ("captain","officer"):
    s=S0(); g=s.g; s.b.serve(*word); a,c=ask(g,"captain","Yes."); g.driver.tick(30); c.serve(*DN); g.driver.tick(30); said=s.b.serve(*word); print(" ",word[0],a,"|",said[-105:],"|",ask(g,after)[0],LV(g.driver.world),roads(g.driver.world)); 
print("== a second and a third time, each after a yes")
s=S0(); g=s.g; s.b.serve(*PL)
for i in range(3): g.driver.tick(20); a,c=ask(g,"captain","Yes."); c.serve(*DN); g.driver.tick(20); x=s.b.serve(*PL); y=s.b.serve(*PL); print("  ",a,"|",x[30:95],"| again:",y[30:100],LV(g.driver.world))
print("== TWO STATIONS LEFT, one answer; then asked for again")
for gap in (0,30):
  for first in ("Yes.","No."):
    for order in ("officer first","captain first"):
      s=S0(); g=s.g; c,f=at(g,"captain"); read_whole(c,f); q=[s.b,c] if order.startswith("off") else [c,s.b]
      q[0].serve(*PL); g.driver.tick(gap) if gap else None; q[1].serve(*PL); g.driver.tick(gap) if gap else None
      r=[ask(g,"officer",first)[0]]; b=None
      for st in ("captain","officer","captain"): r.append(ask(g,st)[0])
      print("  gap",gap,first,order,r,LV(g.driver.world))
print("== after a no: said again, then asked for, thrice; the record's folder")
s=S0(); g=s.g; s.b.serve(*PL); r=[ask(g,"captain","No.")[0]]
for i in range(3): s.b.serve(*PL); r.append(ask(g,"captain")[0]); r.append(ask(g,"officer")[0])
print("  ",r,LV(g.driver.world))
print("== the question put, and the client gone without an answer")
for closes in (True,False):
    s=S0(); g=s.g; s.b.serve(*PL); b,f=at(g,"captain"); r=[b.phase]; (b.close() if closes else None); r.append(LV(g.driver.world)); r.append(ask(g,"captain")[0]); r.append(ask(g,"officer")[0]); s.b.serve(*PL); r.append(LV(g.driver.world)); r.append(ask(g,"captain")[0]); print("   closes",closes,r)
print("== a conditional answer, a word of leaving at the question")
for t in ("Yes, but only by day.",OPT_OUT_TOKEN):
    s=S0(); g=s.g; s.b.serve(*PL); a=ask(g,"captain",t)[0]; x=s.b.serve(*PL); print("  ",t[:20],a,"|",x[30:100],"|",ask(g,"captain")[0],LV(g.driver.world))
print("== API and runner")
for door in ("api","runner"):
    s=S0(); g=s.g; s.b.serve(*DN); cl=GameClient("http://localhost:8000","officer",http=g.http); cl.station(WEIGHTS,door); R_=Reply(calls=(ToolCall(*PL),)); cl.reply(R_); a,c=ask(g,"captain","Yes."); g.driver.tick(20); c.serve(*DN); x=cl.reply(R_); print("  ",door,a,"|",str(x.get("words"))[-100:],"|",ask(g,"captain")[0],LV(g.driver.world))
```
