# VERDICT 90: package 152's `d3588a45b`, the delta from `ac723cd92`

**PASS.** My must of VERDICT-88 is closed, and I found no new one.

Read: d78c22705 and d3588a45b. "The trunk" is 3961c1a3f, the tenth merge. OBSERVED is what I played, by stand-in models; READ is what I have from the code alone.

## The must (OBSERVED)

My four games of VERDICT-88 (`seat again:` before the taking and after it, by samples and by the hour):
- the seat, or its entry in the director's book, is gone by two minutes after the taking;
- `seat again:` is refused after that;
- no model is told of a budget that nobody counts;
- every replay, by transcript and by acts, is the play's.

A NEW `seat:` after the prize master has gone is still counted from its own admission and stood down when spent, by samples and by the hour.

## The trunk's twelve saves of the taking (OBSERVED)

By checkpoint, by transcript and by acts: line for line what ac723cd92 gave, as VERDICT-88 has it. Three of them, and one from before the taking, opened by checkpoint, played on past the hour, saved and replayed by the acts: both ships' logs are the play's.

## The harbour's part, played (OBSERVED)

A harbour of the game's own, tended at every second, on the first action. The start of a door was recorded and no process was started. The seat was at the owner's-key door.

| the case | doors started for the seat after the taking | the door already started |
|---|---|---|
| the session live as she is taken | none | stopped at the next minute |
| the session dropped, the seat in the book | none | it had ended |
| dropped, `seat again:` given, the second door started and not yet come | none | stopped at the next minute |

- In each case `seat again:` was refused in the second of the taking, with the prize master there and after they had gone.
- A door that comes while the prize master has the station is refused, as held by another.

## "A door of the owner's own hand takes it with no budget": is that the trunk's way?

**After the minute's look, yes.** On the trunk the same door gets the same words ("yes and the drill passed. The station follows.") and no budget.

**In the minute between the taking and the look it differs, and only if the prize master has left within that minute.** On the trunk such a door was admitted under the old seat; here it takes the station with no budget. That holds for the harbour's own second door too, if it arrives just then: it is on the owner's key, uncounted, until the next minute, when the harbour stops it. So it costs a minute at most. An edge.

## A model on the other ship that ORDERS at the whole minute (OBSERVED)

Her captain, under a director's seat, and our officer each gave orders between two ticks at the whole minutes, before the taking and over it. Four games, live and dropped, by samples and by the hour; her captain gave one to three orders in each, ours four.
- By transcript: both logs are the play's in all four. On the trunk hers is in none.
- By acts: our log and the director's are the play's in all four, hers in three. In the fourth, five of her lines stand in another order, from a second that is not a whole minute (1021). The trunk parts at that same line.

## The rest: a list, holding nothing

Neither of the first two comes from this delta.

1. **Two models aboard the ship that is taken.** By transcript, lines of hers that fall in one second come in another order (about 30 in a game); none is lost. I saw it with a captain and a lookout, four games. On the trunk those games lose lines as well. I think the cause is that the taken captain's station goes to the end of her stations when it is kept, and the replay seats them in the save's order; I have not proved it. I passed 504's mend in VERDICT-85 and did not see it then, because my plays had one model aboard her.
2. **By the acts, the second of the taking.** If her captain is woken by an urgent event in that second, that line and "station is unbound" change places. The same on the trunk.
3. The edge of the minute, above.

## What ran

Python 3.11, Linux, stand-ins only; no real agent program, model or client was started. `test_taken_captains_seat`, `test_seat_again`, `test_seat_taken_again`, `test_seat_hours_over_a_load`, `test_unseat_replays_by_acts`, `test_seat_ends_on_a_bell`, slow in: 85 passed.

## Not checked

The long suite. The officer's reader's line (d78c22705) beyond its tests. A command-line agent's seat in the harbour: the harbour asks the same question before it starts either kind (READ), but I played the owner's-key door only. The join with package 148's 8e09df20f. A ship taken twice.

## The probe of the harbour

```python
# the harbour that starts the seat's door (its start recorded, no process): is any started for a seat ended by the taking?
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import json,pathlib,tempfile
from own_page import PageClient
from test_harbour import PLACEHOLDER,Port
from test_replies_placed import call
from freesail.agents import consent,director as D
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.world import seats as SS
from freesail.world.orders import director_seats
M,M2="placeholder-two","made-up-of-the-cutter-9"
def R(w): return next(h for h in w.hulls.values() if getattr(h.ship,"name","")=="Renard")
idle=Reply(calls=(call("stand_by",until="a notable event"),))
def turn(c):
    try:
        a=c.turns(wait=0)
        if a.get("floor")=="model": c.reply(idle)
    except Exception: pass
DROP=60
key_in_book=lambda w:bool(SS.ended_seats(w))
for case in ("live","live, the prize master goes at once","drop, taken before the look","drop, look, seat again, taken, the prize master goes at once"):
    port=Port(pathlib.Path(tempfile.mkdtemp()),{"doors":{"api":{"model":PLACEHOLDER,"models":[{"name":M,"dialect":"openrouter"}]}}}); begun=[]; told=[]
    class FD:
        def __init__(s,i): s.id,s.running,s.station,s.ship=i,True,"captain","Renard"
        def stop(s): s.running=False; stopped.append((port.driver.world.clock.tick,s.id))
    stopped=[]
    def start_door(kind,station,ship="",*,seat="",seat_model="",by=""):
        i=f"d{len(begun)+1}"; begun.append((port.driver.world.clock.tick,i,kind,station,ship)); port.harbour.doors[i]=FD(i); return {"id":i}
    port.harbour.start_door=start_door; port.harbour._stop_seat_door=lambda door:door.stop()
    td=port.harbour._tell_director; port.harbour._tell_director=lambda w,x,*a:(told.append((w.clock.tick,x[:230])),td(w,x,*a))[1]
    with PageClient(port.app) as c:
        r=c.post("/api/harbour/start",json={"scenario":"data/scenarios/first-action.yaml"}); assert r.status_code==200,r.text
        w=port.driver.world
        for m in (M,M2): consent.Record(m,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(port.records)
        w.consent_records_dir=port.records; w.scenario.director={"models":[M],"seats":3,"seats_in_voyage":9}; D.set_brief(w,"quiet-passage",source="the test")
        tend=port.harbour.tend_seats; tick=port.driver.tick; tick(60)
        print("==",case,D.direct(w,f"seat: {M} as captain of Renard for 300 samples",by="t")[:60]); tend()
        c1=GameClient("http://localhost:8000","captain",http=c,ship="Renard"); c1.station(M,"api"); c2=GameClient("http://localhost:8000","officer",http=c); c2.station(M2,"api"); r=R(w); turn(c2)
        cap=r.agents["captain"]; dropped=ag=struck=False; stuck=0
        def drop():
            port.harbour.doors["d1"].running=False; c1.release("the door closed")
        fired=0; lent=False; early="before" in case
        while w.clock.tick<2400 and r.agents["captain"] is cap:
            tick(1); t=w.clock.tick; now=any(e.kind=="action.fired" and e.tick==t for e in w.log.tail(12)); fired+=now
            if not cap.agent.released and cap.open_sample is not None:
                if t%7==0: c1.reply(idle if lent else Reply(calls=(call("hand_over",note="By the book."),))); lent=True
            if t>900 and not struck:
                struck=t
                with w.as_hull(r): r.submit("strike the colours")
            tk0=any("possession" in e.text for e in w.log.tail(5))
            if struck and not dropped and (("drop, look" in case) or (early and (t%60)==30 and t>struck+DROP)): dropped=True; drop()
            if "again" in case and struck and not ag and key_in_book(w): ag=True; print("  ",D.direct(w,"seat again: captain of Renard",by="t")[:80])
            if t%11==0: turn(c2)
            tend()
        tk=w.clock.tick; n=len(begun); print("   taken",tk,"held",[(k,v.get("waits")) for k,v in director_seats(w).items()],"book",list(SS.ended_seats(w)),"begun",begun)
        tend(); print("   seat again at once:",D.direct(w,"seat again: captain of Renard",by="t")[:170]); tend()
        c3=GameClient("http://localhost:8000","captain",http=c,ship="Renard")
        def come(x):
            try: print("  ",x,str(c3.station(M,"api").get("words"))[-120:]); return True
            except Exception as e: print("  ",x,"REFUSED",str(e)[:150])
        tick(1); tend()
        if "at once" in case:
            c2.release("the door closed"); print("   seat again, the prize master gone within the minute:",D.direct(w,"seat again: captain of Renard",by="t")[:200]); tend(); come("the door comes in the minute, the prize master gone:"); print("   ",[(k,h.agent.released,h.agent.samples) for k,h in r.agents.items()])
        else: come("the door comes, the prize master there:")
        for _ in range(130): tick(1); tend()
        "at once" in case or c2.release("the door closed"); tend(); print("   the prize master gone; seat again:",D.direct(w,"seat again: captain of Renard",by="t")[:170])
        for _ in range(200): tick(1); tend()
        print("   begun after the taking:",begun[n:],"stopped",stopped,"held",list(director_seats(w)),"book",list(SS.ended_seats(w)),"\n   told",[x for x in told if x[0]>=tk-70])
        "at once" in case or come("a door by hand:"); tick(5)
        from freesail.core import replay; from freesail.api.session import ship_factory
        d=json.loads(json.dumps(w.save()))
        for q in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
            x=replay.replay(json.loads(json.dumps(d)),ship_factory,road=q); print("   ",q,x.log.digest()==w.log.digest(),R(x).log.digest()==r.log.digest(),[y.text for y in D.log_of(x).entries if y.kind=="director.seat"]==[y.text for y in D.log_of(w).entries if y.kind=="director.seat"],flush=True)
```
