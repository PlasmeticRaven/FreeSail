# VERDICT 104: package 148's one tip, `08dde8dae`

**NOT YET.** One must, sent as an early word: 687 and the guard together leave a new way to the player's own captain's station. The mend is small and I tried it. All the rest I was asked passes.

Python 3.11, Linux, with stand-ins only; no real agent program, model or client was started. All OBSERVED unless marked READ. "The trunk" is a6d52d2ef, the one under it. The scene is the tests' own: Falmouth's lesson, the captain in the launch, a model given the seat at her coxswain's.

## The must: its door, come again after the seat has ended

The model SITS at the launch's coxswain's. She is hoisted in, and it is stood down and told. Then its door comes again and names `captain`:

| the door comes | trunk | the hash |
|---|---|---|
| within the minute | back to its old place in the boat's hull | refused: "This station is held by the player." |
| 61 seconds on, and half an hour on | the same | **SEATED AT THE SHIP's CAPTAIN, AS CAPTAIN BOWEN,** with no seat and no budget |

By the API door and by the runner, the same program asking again or a new one; by the bridge, a new chat. (The chat that goes on is only told that it is released, which is right.)

WHY (READ): the guard asks for a seat that is gone with its boat. At the minute's look the seat ends, 687 having released the station, and the guard has nothing to see. The door is then any door with no seat, and by 414's rule such a one may take command.

I call it a must because a model that was given a boat's tiller is put in the player's own person, counted by nothing, and on the trunk in the same sitting it is not.

**A correction to my early word.** On the trunk too, when the game has been SAVED AND LOADED after she is hoisted in, that door is seated as Captain Bowen: the desk has forgotten. So the hash is worse than the trunk in one sitting, and the same as it after a load.

**LEAST MEND, tried in my probe** (`Desk.station`, before the door is admitted): where this desk has a RELEASED seat at that name, of this model, whose hull is out of the game, and no director's seat answers, ask `_check_player_station` as the guard does. Then all three doors are refused at 61 seconds; the same model's door to a seat at the officer's is let in; and, the launch out again and a new seat given at her coxswain's, its door is let in there. IT DOES NOT HOLD AFTER A LOAD, for the desk does not remember. To close that too, something must stay in the save that says the seat went with its boat; that is a choice for you, and I would take the small mend now.

## The guard: a seat still standing, and no model come yet

| the road | |
|---|---|
| she is hoisted in; the bridge, the API door, the runner name `captain` | refused; nobody seated; the seat untouched |
| an hour late | refused |
| the launch out again, he in her | let in, at her coxswain's, where it belongs |
| he in another boat, the cutter | refused (on the trunk it was seated at the cutter's tiller under the launch's seat) |
| the model has another seat too, the officer's | let in at the officer's; refused at the captain's |
| the director gives it up by `unseat: captain` | given up, and said so |
| a game of before 651 (e2402acfd), the seat with no hull on it: saved with her away, in the second she is hoisted in, and later | refused, by checkpoint and by journal |
| the same saves of the trunk's | refused, by both |

## The saves

Eleven made on the hash, eleven on the trunk, eleven on e2402acfd: the seat standing, the model sitting, in the second she is hoisted in, a minute after, and with the model still at work after; and the officer's. Each by checkpoint, journal, transcript and acts.

- **The second she is hoisted in, a model seated, made here:** by checkpoint and by the acts as played. By the transcript, which is the road its journal goes by, it parts there: your 705. I see it on the trunk too, at the same line ("The captain's station has the deck (Mr Lawson) ..." in the play, "Order: come alongside." in the replay).
- **The trunk's own games in which the model was left in the boat and went on working:** by checkpoint and by the acts as played. Nothing it did after is lost.
- **A game that admitted the door at the player's captain's in play:** every log and station as played, by every road. By the journal the director's line has other words, "as captain of Amazon" for "as captain of the Amazon's launch (Mr Lawson)". They are the truer, and the builder says so of the master's. By the checkpoint, the play's.
- **Games of before 651:** logs as played, but for 705 by the transcript. By the journal the seat now has its hull written on it, which is 651's.
- **The forty saves, the trunk's forty, and the trunk's thirty-two of the seats ordered while he is away,** each by checkpoint and by journal: as played, but for eight of the thirty-two, whose journal has the minute the launch's seat ended wrong. That is the trunk's own (VERDICT-97). I did not play these on.

## The two tests of truth 7-998

I see them as the builder does. What they protect, that a model's own leaving after its boat is gone is kept and never hindered, is still asked. What changed in them is the owner's answer.

## Shoulds, holding nothing

1. **The guard where the player holds ANOTHER post** (the builder's "not run"). I seated the player as officer of the watch after the seat was given: the door is let in at the ship's captain with NO budget, and the seat stands beside it unused. On the trunk it was let in under the seat's budget. By the API door that spends the owner's key uncounted, which is what you ruled against for a seat kept after its session dropped. Least mend (READ): refuse a door whose only seat is gone with its boat in every case, and not only where the station is the player's.
2. In the cutter, "This station is held by the player" is said of the cutter's tiller, which is Mr Pope's. The refusal is right and its reason is not.
3. A seat at the coxswain's that is gone with her is given up by `unseat: captain` and not by `unseat: coxswain` once he is home, as on the trunk.

## What ran

Slow in: `test_seat_at_one_name_on_two_hulls`, `test_boat_hoisted_in_with_a_model_seated`, `test_ship_not_there`, `test_clock_fault`, `test_boat_command`, `test_players_station_at_the_door`, `test_seat_kept_while_he_is_away`, `test_seat_orders_while_he_is_away`, `test_kept_seat`: 346 passed.

**Not checked:** two boats away at once with a seat in each; the second key, beyond its own test; the harbour's own sessions, beyond reading that they are refused the captain's; the whole suite; lint and types.

## The probes: the must, and the saves

```python
# 148: every road by which a door may come to the player's captain's after a boat's seat.  T H  (T: the tree; H: the tree whose tests' helpers are used)
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import json,pathlib,tempfile,shutil
from test_directors_last_word import UNTIL,WEIGHTS
from test_kept_seat import read_whole
from test_seat_kept_while_he_is_away import _into_the_launch,_seated
from freesail.agents import mcp_server as M, director as D
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import seats
from freesail.world.orders import director_seats
TMP=lambda: pathlib.Path(tempfile.mkdtemp())
def order(g,x):
    with g.driver.lock: e=g.world.world_order(x,"the director")
    return e.data.get("result"),e.text.replace("World order (the director): ","")[:170]
def start(seatwords="coxswain",n=50):
    g,ship,_=_seated(TMP(),""); g.world.scenario.director["seats"]=4; b=_into_the_launch(g,ship); g.driver.tick(30); r=order(g,f"seat: {WEIGHTS} as {seatwords} for {n} samples"); return g,ship,b,r
def home(g,ship):
    g.driver.submit("come alongside")
    while g.world.own is not ship and g.world.clock.tick<6000: g.driver.tick(1)
def who(w): return [(str(i),k,h.model_name[-10:],"rel" if h.agent.released else "HELD",getattr(h.station,"person","")) for i,x in w.hulls.items() for k,h in (x.__dict__.get("agents") or {}).items()]
SE=lambda w:{k:(s.get("hull"),s.get("what"),"adm" if s.get("admitted") is not None else "") for k,s in director_seats(w).items()}
DL=lambda w:[x.text[:130] for x in D.log_of(w).entries if x.kind=="director.seat"]
def door(g,st,kind="mcp",ship="",m=WEIGHTS):
    try:
        if kind=="mcp":
            b=M.Bridge(GameClient("http://localhost:8000",st,http=g.http,ship=ship),m,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); t=read_whole(b,b.serve("state",{}))
            if "No station is offered" not in t: read_whole(b,b.serve("state",{})); b.serve("stand_by",UNTIL); return b,"SEATED "+b.phase
            return b,t[:230]
        c=GameClient("http://localhost:8000",st,http=g.http,ship=ship); a=c.station(m,kind); return c,"SEATED "+str(a.get("phase"))
    except Exception as e: return None,"REFUSED "+str(e)[:230]
def report(n,g,r): print(f"  {n}: {r}\n     who {who(g.world)}\n     seats {SE(g.world)} {DL(g.world)[-1:]}",flush=True)
# --- the must
# the model HAS sat at the launch's coxswain's, and is stood down as she is hoisted in; then its door again, soon and late
for kind in ("mcp","api","runner"):
    for late in (5,61,1800):
        for again in ("the same program","a new one"):
            g,ship,b,r=start(); c,x=door(g,"captain",kind); g.driver.tick(20); home(g,ship); g.driver.tick(late)
            if again=="the same program":
                if kind=="mcp": t=c.serve("state",{}).replace("\n"," ")[:200]; t2=c.serve("state",{}).replace("\n"," ")[:160]; x=(t,t2)
                else:
                    try: x=str(c.station(WEIGHTS,kind))[:260]
                    except Exception as e: x="REFUSED "+str(e)[:200]
            else: x=door(g,"captain",kind)[1]
            print(f"{kind}, {late} s on, {again}: {str(x)[:420]}\n      who {who(g.world)} seats {SE(g.world)}",flush=True)
# --- the mend tried
# the mend tried: a released station of this model's at this name whose hull is out of the game is asked as a harbour's session is
from freesail.agents import remote as R
was=R.Desk.station
def station(self,name,body):
    with self.lock:
        w=self.world(); n=R.station_name(name); s=self.seat_at(n,str(body.get("ship") or "")); hid=str(getattr(getattr(getattr(s,"harness",None),"world",None),"id","") or "")
        if s is not None and s.released and hid and hid not in w.hulls and s.model_name==body.get("model_name") and not seats.match(w,"",n,s.model_name): self._check_player_station(w,w,n)
    return was(self,name,body)
if len(sys.argv)>2: R.Desk.station=station
```
