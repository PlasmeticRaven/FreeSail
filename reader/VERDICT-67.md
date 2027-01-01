# Verdict 67: package 148's long line's successor (76f915597)

**76f915597bbd624187c8362e21d4b948eee0d984: NOT YET, for one must, ruled already: the owner's GO is lost where a
second hold comes after it. Its mend is tried. All else on the door's and consent's side is right.**

Its added lines only, above 0baa27271. Python 3.11. Every model is a stand-in; no program of any maker was started.

## THE MUST: the owner sets the clock going in the wait, and a second hold then leaves it standing

The clock runs; the director's `unseat` holds it for the last word; the owner sets it going; the director says the
order again, or another seat's hold comes. When every hold has ended the clock stands, and nothing sets it going.

| What is done in the wait (the clock ran before) | At the end: 0baa27271 | 76f915597 | with the mend |
|---|---|---|---|
| nothing | runs | runs | runs |
| the owner pauses | **runs** | stands | stands |
| the owner goes | runs | runs | runs |
| goes, then the order again | runs | **stands** | runs |
| goes, then another seat's hold | runs | **stands** | runs |
| pauses, then the order again | stands | stands | stands |
| pauses, goes, then the order again | runs | **stands** | runs |
| another's hold, which ends first | runs | runs | runs |
| another's hold, the owner pauses, it ends first | **runs** | stands | stands |
| the speed alone is set | runs | runs | runs |

Bold is wrong. So my should of Verdict 62 is mended: the owner's pause is kept in the three orders I tried (my early
word said four; it is three).

**Least mend, tried,** in `Desk._hold_for`: how the clock stood is marked anew at a hold that finds it set by somebody
else since.

```python
said = self._clock_said()
if not self._stand_downs or self._clock_was is None or self._clock_was[1] != said:
    self._clock_was = (bool(running()), said)
hold()
```

The two last-word test files are green with it, 31 tests.

## The rest (OBSERVED, but where it says READ)

- **The order said again.** In other words, or the same: "Held for the station's last word". With no reason: refused
  for its want of one. The station is told once, with the first reason, and stood down once. Both replays hold.
- **The owner's own `unseat` in the wait** ends it at once. Both replays hold.
- **The owner's exit in a director's stand-down.** Told by the director first and then ended: "Your station is stood
  down as it is, for the owner's exit from the game; nothing more is asked of you." Not asked again. The five
  sentences, printed by program, are the owner's as I know them. The builder's test has the other moment (not told
  yet); I ran it.
- **592, a refused `seat:` replayed.** Seven orders, six of them refused for six reasons, replayed with the consent
  folder gone, with a no written since, and unchanged: the play's words and log, by the transcript, the acts and the
  checkpoint.
- **The spent seat.** Told "nothing more is asked of you", stood down in that second, and given no turn after: two
  samples of its two. `seat_spent` once among the inputs; the three roads give the play's log. The trunk refuses such
  a save in words ("there are things in it that this one does not know").
- **A model that leaves in the spent wait** (for good, by the token, by `stand_down`): its own word stands in the
  record, the seat is over, and no `seat_spent` is written.
- **Once since a session last joined** (READ, and the builder's test run): the refusal's sentence is true, and the
  owner's own order is held to the same.
- **Consent.** No file of `docs/agents/consent/`, nor `docs/agents/ConsentBrief.md`, is touched. The owner's sentences
  and the brief have the digest of 0baa27271, whose clause I passed in Verdict 62.

## Edge

- READ: whether "a session has joined since" is read from the station's samples and seatings. Another model, or the
  owner's own seating, that takes the released station by hand between two starts moves them too, and the seat may then
  be started once more though none of its own sessions joined.

## Plants: seven, all caught

| Plant | Failed |
|---|---|
| an order said again is given at once | 5 |
| the owner's pause is not kept | 2 |
| the clock goes on while a hold stands | 1 |
| a spent seat waits for the minute's look | 4 |
| the exit leaves the director's words | 2 |
| a refused order is judged anew in a replay | 5 |
| started again without end | 4 |

## What ran

Slow tests in, none failed: **522** over twelve files (last_word_never_cut_short, orders_replayed_in_their_turn,
directors_last_word, seat_again, director_door, director, last_word, kept_seat, claude_door, agent_api,
seat_taken_again, seated_later).

## Not checked

The clock held by a fault or a save beside a last word; the harbour's page in a browser; the wide set; Linux's run;
the join with package 152's line.

## A word on Verdict 66

The officer's reader found a must on 8044b600f that I had before my eyes: after a `stand_down` at a second seating, the
first closing's save opened again gave no deck. I printed that row, held it for the rule, and did not say so. It is
not the rule: a stand-down is of its moment.

## Probe: the clock

`new` is a seat with its officer at the bridge, `bg` a call the bridge holds, `finish` the call that ends the wait.

```python
from types import SimpleNamespace as NS
def finish(u):
    for _ in range(3):
        if u.h.agent.released: break
        u.b.wait=2.0; u.b.serve("stand_by",{"until":"eight bells"}); u.desk.tend_stand_downs()
def clock(label,steps):
    u=new(); d=u.g.driver; d.go(); got,t=bg(u); tr=[]
    for s in steps:
        if s=="order": u.direct()
        elif s=="again": u.direct("unseat: officer, I said so already")
        elif s=="owner goes": d.go()
        elif s=="owner pauses": d.hold()
        elif s=="speed": d.set_compression(4.0)
        elif s=="other hold":
            o=NS(released=False,last_word="asked",kept_until=None,director_seat="")
            with u.desk.lock: u.desk._hold_for(u.g.world,[o])
        elif s=="other ends": o.last_word="done"; u.desk.tend_stand_downs()
        elif s=="done": t.join(10); finish(u)
        elif s=="tend": u.desk.tend_stand_downs()
        tr.append(f"{s}:{'runs' if d.running else 'held'}")
    if "other hold" in steps and "other ends" not in steps: o.last_word="done"; u.desk.tend_stand_downs()
    print(label,"|"," > ".join(tr),"| released",u.h.agent.released,"| AT THE END",'runs' if d.running else 'held'); d.hold()
clock("1 nothing said",["order","done"])
clock("2 the owner pauses",["order","owner pauses","done"])
clock("3 the owner goes in the wait",["order","owner goes","done"])
clock("4 goes, and the director says it again",["order","owner goes","again","done"])
clock("5 goes, and another seat's hold comes",["order","owner goes","other hold","done"])
clock("6 pauses, and the order again",["order","owner pauses","again","done"])
clock("7 pauses, goes, again",["order","owner pauses","owner goes","again","done"])
clock("8 another's hold ends first",["order","other hold","other ends","done"])
clock("9 another's hold ends first, the owner paused between",["order","other hold","owner pauses","other ends","done"])
clock("10 speed alone is set",["order","speed","done"])
```
