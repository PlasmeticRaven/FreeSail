# VERDICT 88: package 152's `ac723cd92` (carried fault 426, and VERDICT-85's third edge)

**NOT YET, by one must.** It is in the third edge's mend (`holder_of_seat`). Carried fault 426 is closed on the replay's side.

Read: 943899178 and ac723cd92, against the trunk beneath them, 3961c1a3f. OBSERVED is what I played, by stand-in models; READ is what I have from the code alone.

## The must: a seat held again after its ship was taken is counted by nothing

OBSERVED, on the scene of the strike, at the door that spends the owner's key:

1. The director gives a model a seat of 6 samples as captain of the Renard. Its session drops with 2 used.
2. She strikes to our officer's model, which has her as prize master. Later the prize master leaves her.
3. The director says `seat again: captain of Renard`. It is carried out, and the model is told: "Taken again under the director's seat: 2 of 6 samples used on the owner's key."
4. Two hours on, that model had taken **16 more samples**. The seat still said "2 of 6 samples", and nobody stood it down.

The same happens where `seat again:` came BEFORE she was taken and the session came only after the prize master had gone. There a seat of 6 samples and a seat of 1 hour both ran on, uncounted, for the two hours I played. One of the four games is right: a seat of hours held again AFTER the prize master had gone was stood down at its hour.

On the trunk, in the same four games, the seat or its entry in the book is gone within two minutes of the taking, and where I asked `seat again:` after that it was refused.

Why a must: a budget the director gave on the owner's key is told to the model and then not kept, which the trunk does not do. It needs a drop, a taking and the prize master's leaving, so it is rare.

WHY (READ). After the taking `holder_of_seat` answers with the kept station, "captain, taken in the prize", which is released for good. It goes on doing so when a live session has the seat again, so every look at the budget sees a released station with 2 samples. Two places let the seat live so long:
- `_book_stands` finds the kept station released and left by nobody since, so the book's entry stands;
- the `waits` clause of `enforce` finds the same, so a seat held again is not ended by the taking.

LEAST MEND, tried in a scratch copy: `_book_stands` answers False where the holder has `_kept_as`, and the `waits` clause does not hold for one. In the four games the seat or the entry then ends within two minutes of the taking, as on the trunk, and every replay was the play's. The five seats' files named below under "What ran" passed on it.

## What is right

**426, the replay's side. OBSERVED.** A captain let go and seated again on a visit, as the same model and as another; saved while away, when just home, and twenty minutes after coming home.
- The new mark: by checkpoint, by transcript and by acts he has his ship as he comes home, and both logs are the play's, at the save and fifteen minutes on.
- The trunk's six saves, made by the trunk's own code: by the same three roads each is as it was played, with her rules' captain in his place at home, and goes on so. A checkpoint of one still away goes on as it was.
- Two of them read as another build's: opened by the acts.

**The third edge itself. OBSERVED.** One model in both ships, hers under a seat of 28 samples, of 60, and of 1 hour. The prize master is left alone and the seat ends at the next look, in the log's own words. This build's twelve saves are the play's by each road.

**The trunk's saves of it, twelve, made by the trunk's code.**
- By checkpoint: all as played, and ten minutes on the seat and the prize master are still as the trunk held them (or stood them down).
- By acts: both ships' logs are the play's. The director's log has the new line, and the loader says "1 entry differs". Where the trunk still held the seat, the seat is ended too.
- By transcript: once she is taken, these do not give the play. I opened two of them on the trunk and they do not there either.
- Opened by checkpoint, played on past the hour, saved and replayed by the acts: both ships' logs are the play's.

**Everything that asks `holder_of_seat`, in the minute between the taking and the look. OBSERVED.**

| asked | the trunk | here |
|---|---|---|
| samples used | 31 of 28 | 21 of 28 |
| the budget line | says nothing of the taking | "its station was stood down by the handover: the seat ends with that" |
| `seat again:` | refused | refused, and says why |
| `unseat:` | **stands the prize master down** | gives the seat up, and leaves the prize master |

A NEW `seat:` after the prize master has gone is counted from its own admission and stood down when spent, in samples and in hours.

## The rest: a list, holding nothing

- An older copy of the game does not know the new mark. By transcript it gives him nothing and the game runs otherwise; by checkpoint and by acts it is right. It is an older copy reading a newer save.
- The trunk's own, and here too: a seat spent on its samples and stood down by the minute's look is, by the acts, "The seat ends: its station was released" in the director's log, where the play says the budget is spent. The ships' logs are the play's.

## How my six saves missed 148's seam

My stand-in models on the other ship only ever said `stand_by` between ticks at the whole minutes. That writes no line in her log, so an act given too early had no line to put out of place. A brief should ask for a model that ORDERS at the whole minute.

## What ran

Python 3.11, Linux, stand-ins only; no real agent program, model or client was started.
- `test_captain_away.py`, `test_taken_captains_seat.py`, slow in: 37 passed.
- `test_captain_away_from_a_prize`, `test_kept_seat`, `test_seat_again`, `test_seat_ends_on_a_bell`, `test_seat_hook`, `test_seat_hours_over_a_load`, `test_seat_taken_again`, `test_seated_later`, `test_unseat_replays_by_acts`, slow in: 216 passed.
- On my scratch mend: `test_taken_captains_seat`, `test_seat_again`, `test_seat_taken_again`, `test_seat_hours_over_a_load`, `test_kept_seat`, slow in: 195 passed.

## Not checked

The long suite. The must through a real harbour (I played it at the door the harbour's sessions use). A seat at a station other than captain's. A ship taken twice. 504's mend (a8f518dcb), read in VERDICT-85.

## The probe of the must

```python
# a director's seat at her captain's; its session drops; she is taken by a model of ours; he leaves her; then the seat's door
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import json,pathlib,tempfile
from test_mcp_server import Game
from test_replies_placed import first_action,call
from freesail.agents import consent,director as D
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import seats as SS
from freesail.world.orders import director_seats
W1,W2="made-up-of-the-renard-8","made-up-of-the-cutter-9"
def renard(w): return next(h for h in w.hulls.values() if getattr(h.ship,"name","")=="Renard")
def st(w,R): return dict(hers={k:(h.model_name[11:],h.agent.released,h.agent.samples) for k,h in R.agents.items()},seats={k:(v.get("admitted"),SS.used_words(w,k,v),(lambda h:h and (h.model_name[11:],h.agent.released,getattr(h,"_kept_as","") or h.station.name))(SS.holder_of_seat(w,k,v))) for k,v in director_seats(w).items()},book=list(SS.ended_seats(w)))
idle=Reply(calls=(call("stand_by",until="a notable event"),))
def turn(c):
    try:
        a=c.turns(wait=0)
        if a.get("floor")=="model": c.reply(idle)
        return str(a.get("words"))[:110]
    except Exception as e: return "ERR "+str(e)[:110]
LOG=lambda w:[x.text[:150] for x in D.log_of(w).entries if x.kind=="director.seat"]
for road in ("seat again BEFORE she is taken","seat again AFTER the prize master has gone","a new seat after he has gone","no drop"):
  for bud in ("6 samples","1 hours"):
    t=pathlib.Path(tempfile.mkdtemp())
    for m in (W1,W2): consent.Record(m,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent")
    g=Game(t,first_action()); w=g.world; w.consent_records_dir=str(t/"consent"); w.scenario.director={"models":[W1],"seats":3,"seats_in_voyage":9}; D.set_brief(w,"quiet-passage",source="the test"); g.driver.tick(60)
    def order(x):
        with g.driver.lock: e=w.world_order(x,"the director")
        return e.data.get("result"),e.text[:190]
    print("==",road,bud,order(f"seat: {W1} as captain of Renard for {bud}")[0]); c1=GameClient("http://localhost:8000","captain",http=g.http,ship="Renard"); c1.station(W1,"api"); c2=GameClient("http://localhost:8000","officer",http=g.http); c2.station(W2,"api"); R=renard(w); turn(c1); turn(c2)
    while w.clock.tick<2700 and "captain, taken in the prize" not in R.agents and not (R.agents.get("captain") and R.agents["captain"].model_name==W2):
        g.driver.tick(11); tk=w.clock.tick; turn(c2)
        if road=="no drop" or tk<600: turn(c1)
        elif R.agents["captain"].agent.released is False: c1.release("its session ended")
        if road.startswith("seat again B") and 700<tk<712: print("  ",order("seat again: captain of Renard"))
        if 900<tk<912:
            with w.as_hull(R): R.submit("strike the colours")
    print("   taken",w.clock.tick,st(w,R)); g.driver.tick(130); turn(c2); print("   two minutes on",st(w,R),LOG(w)[-1:])
    print("   seat again now:",order("seat again: captain of Renard")) if "AFTER" in road else None
    try: c2b=next(s for s in g.driver.desk.seats.values() if s.harness is R.agents["captain"]); g.driver.desk.release(c2b.station,"its session ended",c2b.key,c2b.ship)
    except Exception as e: R.agents["captain"].stand_down("its own word","the captain"); print("   (by hand)",repr(e)[:80])
    g.driver.tick(61); print("   the prize master gone",st(w,R))
    if "AFTER" in road: print("  ",order("seat again: captain of Renard"))
    if "new seat" in road or road=="no drop": print("  ",order(f"seat: {W1} as captain of Renard for {bud}"))
    try: c3=GameClient("http://localhost:8000","captain",http=g.http,ship="Renard"); a=c3.station(W1,"api"); print("   the door:",str(a.get("words"))[-150:])
    except Exception as e: print("   the door REFUSED",str(e)[:200]); continue
    print("  ",st(w,R))
    for _ in range(16): g.driver.tick(300); r=turn(c3)
    print("   80 minutes on",st(w,R),LOG(w)[-2:],r)
    d=json.loads(json.dumps(w.save()))
    for q in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        c=replay.replay(json.loads(json.dumps(d)),ship_factory,road=q); x=renard(c); print("   ",q,c.log.digest()==w.log.digest(),x.log.digest()==R.log.digest(),LOG(c)==LOG(w),flush=True)
```
