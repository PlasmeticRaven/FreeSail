# Verdict 71: package 148's long line (a159aa3c2), and its small things (12c993def)

**a159aa3c274b78f498f731e7c028a8cf33fce3ff: PASS. My must of Verdict 67 is mended. One should, on its join with package
152: a station of a game that was replaced in the wait is waited for at the next game's exit.**

**12c993def0b620404a83f478091ca09a3a90dc33: PASS. My should of Verdict 59 is in.**

Python 3.11. Every model is a stand-in; no program of any maker was started.

## a159aa3c2, the two commits above 76f915597

**The clock, fourteen orders (OBSERVED).** The ten of Verdict 67, all as the owner last left it. And four more:

| In the wait, the clock having run before | At the end |
|---|---|
| goes; the order again; pauses | stands |
| goes; the order again; goes; another's hold | runs |
| pauses; another's hold; goes; the order again | runs |
| another's hold; goes; that hold ends first | runs |

The owner's pause is kept in every order that ends with it. The fault's hold and the save's I read, and ran their tests.

### With package 152's line (my own trial join above 8c9ded9f8)

Two conflicts, both of place: both sides' fields in `remote.py`; both sides' methods in `harbour.py`, with the one
`stop_door` of this line.

**The game ended at the harbour while a director's order waits (OBSERVED):** before the station is told; told and silent;
told, its note written, come back. In each:

- one line in the log, "The game was closed with the officer of the watch at the station.", and no word of the director's
  standing it down; the order is kept in the save as not given;
- the deck is held over once, and a new program of the same model has it again, under the same seat, which goes on;
- told by the director and then ended, it hears the owner's exit sentence;
- both replays of the opened game are as played.

**It leaves while it is told:** its own word stands, nothing is held over, and the next program is asked its consent.

**Another game begun in its place in the wait:** the order is given in neither game, the clock stands, and the old chat's
leaving is written in the old game alone.

### SHOULD, on the join: the exit waits for a game that is over

OBSERVED. In that last play the old officer stays marked as asked. At the exit of the NEW game its own station is asked,
comes back, and the game goes on waiting for "the officer of the watch", who is of the game before: two minutes, and then
"closing without a last word from the officer of the watch", which the owner cannot understand. On this line alone it is as
on the trunk (the old station is asked there too); with 152 joined it is the one thing left of it, for 152 asks nobody of
a game that is over.

Least mend, tried on the join, in `tend_stand_downs`, where a replaced game's hold is let go:

```python
for x in waits["seats"]:  # and nobody of that game is waited for at an exit
    x.last_word = x.last_word_why = ""
```

With it nobody is waited for but the new game's own.

**A test that the join must change:** `test_the_owners_exit_in_a_directors_stand_down_is_told_in_the_owners_exit_words`
(both cases) asks for "the game was ended" in the reason; 152's word is "the game was closed". The same thing is
protected.

## 12c993def, the small things

- **My should (READ, and its tests run):** after a replay by the acts the record of acts is the play's, whole and in its
  order, asserted in every case.
- **The release given with the order, played (OBSERVED),** each by both roads, and the acts' own save replayed once more:
  an `unseat` once; twice; three times; a note between; a note before and after; a new seat in the same turn; seated and
  unseated again; a word said after. All eight as played, the record whole. On 119e6d63b four of the eight part by the
  acts.

## Two small edges of 605, in one line each

- After a station's own save, with nothing played since, the exit saves the same file again and says so.
- An order given in the game's first second, the clock not yet run, is lost at a Ctrl-C and nothing is said.

## Plants

| Plant | |
|---|---|
| a159aa3c2: the clock is marked at the first hold alone | 3 failed |
| a159aa3c2: a fault's stopping is not counted | 1 failed |
| a159aa3c2: a replaced game's hold waits its time | 1 failed |
| 12c993def: the release is not given with the order | 1 failed |
| 12c993def: the order's own act is left out of the record | 4 failed |
| 12c993def: the release, given early, is not marked as given | **none**: given a second time it changes nothing in these plays, the record included |

## What ran

Slow tests in, none failed: **294** on a159aa3c2 (last_word_never_cut_short, directors_last_word,
orders_replayed_in_their_turn, seat_again, last_word, director_door, kept_seat); **59** on 12c993def
(unseat_replays_by_acts, director_door). On the join with the should's mend, five files: 411 passed, and the two named
above failed for 152's word.

## Not checked

The real join, which the builder names; the wide set; Linux's run.

## Probe: the game ended or replaced while an order waits

`new` is an officer under a director's seat at the bridge; `bg` a call the bridge holds.

```python
from freesail.agents import mcp_server as M
from freesail.agents.remote import GameClient
from freesail.ui import server as SV; SV.LAST_WORDS_WAIT_S=4.0
ML=("agent.","world.order","director")
def nb(g,at="officer"):
    b=M.Bridge(GameClient("http://localhost:8000",at,http=g.http),WEIGHTS,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); return b,b.serve("state",{})
def lines(w,k=0): return [e.text[:150] for e in list(w.log)[k:] if e.kind.startswith("agent.") and "consent" not in e.text]
def post(g,p,**j): r=g.http.post(p,json=j); return r
def st(w): h=w.agents.get(OFFICER); return None if h is None else dict(released=h.agent.released,deck=h.agent.has_deck,held_over=bool(getattr(h.agent,"held_over",None)),seats=list(director_seats(w)))
def deck(u): u.g.world.submit("you have the deck"); u.g.world.submit("you may tack ship"); u.b.serve("stand_by",{"until":"eight bells"})
def newest(u): return sorted((u.tmp/"saves").glob("*.json"),key=lambda x:x.stat().st_mtime)[-1]
for when in ("before it is told","told, silent","told, wrote, came back","told, then leaves"):
    u=new(); u.b.wait=0.0; deck(u); u.b.wait=6.0; k=len(u.g.world.log); w=u.g.world
    if when=="before it is told": u.direct()
    else:
        got,t=bg(u); u.direct(); t.join(8); print("   told:",(got or ["-"])[0][:70])
    import threading as th
    res=[]; e=th.Thread(target=lambda: res.append(post(u.g,"/api/harbour/end",lose_unsaved=True).status_code),daemon=True); e.start(); time.sleep(0.6)
    if when=="told, wrote, came back": u.b.serve("journal",{"note":"Last."}); print("   back:",u.b.serve("stand_by",{"until":"eight bells"})[:110])
    if when=="told, then leaves": print("   leaves:",u.b.serve("opt_out",{"reason":"Enough."})[:90])
    e.join(15); p=newest(u); print(when,"| end",res,"| old game:",st(w),"| lines",lines(w,k)[-3:],"| orders kept",[x for x in w.inputs if "after_last_word" in x],"| waits",len(u.desk._stand_downs))
    r=post(u.g,"/api/harbour/start",load=str(p)); g=u.g; w2=g.driver.world; print("   opened",r.status_code,st(w2)); b,f=nb(g); print("   a new program:",b.phase,st(w2),"|",[x[:230] for x in lines(w2)[-1:]]); g.driver.tick(130); print("   two minutes on:",st(w2),[x.text[:110] for x in D.log_of(w2).entries][-2:])
    d=json.loads(json.dumps(w2.save())); print("   replays:",[replay.replay(d,ship_factory,road=q).log.digest()==w2.log.digest() for q in (replay.BY_TRANSCRIPT,replay.BY_ACTS)])
print("== another game begun in its place while the order waits")
u=new(); u.b.wait=0.0; deck(u); w=u.g.world; u.g.driver.go(); u.direct(); r=post(u.g,"/api/harbour/start",scenario="data/scenarios/first-passage.yaml",lose_unsaved=True); print("start",r.status_code,"| waits",len(u.desk._stand_downs)); u.desk.tend_stand_downs(); print("  after a tend: waits",len(u.desk._stand_downs),"clock",u.g.driver.running,"| old",st(w))
b,f=nb(u.g,"captain"); print("  a station of the new game:",b.phase); print("  last words awaited now:",u.desk.last_words_awaited()); n=u.desk.ask_last_word(); print("  exit asks",n,"awaits",u.desk.last_words_awaited())
b.serve("stand_by",{"until":"eight bells"}); b.wait=2.0; b.serve("stand_by",{"until":"eight bells"}); b.serve("stand_by",{"until":"eight bells"}); print("  the new one has come back; awaited still:",u.desk.last_words_awaited())
k=len(w.log); print("  the old chat:",u.b.serve("readings",{})[:120],"|",u.b.serve("opt_out",{"reason":"Enough."})[:120]); print("  old log:",lines(w,k),"| old",st(w))
```
