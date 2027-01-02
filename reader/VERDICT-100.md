# VERDICT 100: the frigate's rooms on the saves' road, `cfc7b9a03`

**PASS.** No must. Nothing is refused that should open, and nothing I opened was then wrong.

Read: the delta 0a9fe775c..cfc7b9a03 where it touches saves: `core/replay.py`, `world/stands.py`, `ship/schema.py`, `agents/tools.py`, the frigate's file. "The trunk" is e4fc39032, today's, with the frigate's first part merged; "the older copy" is 8c5e1d439, this morning's trunk, before it. OBSERVED is what I played, with stand-ins for the model and the painter; READ is from the code alone. Python 3.11, Linux; no real agent program, model or client was started.

## The saves, by each road (OBSERVED)

Thirteen games, each made on the hash, on the trunk and on the older copy: saved in the cabin, the gunroom, the galley, the sick berth, on the quarterdeck, in the hold, and in a brig's cabin; and the clearing scenes below. Each was opened by its checkpoint, by its journal and by its acts, held to the log and to where the captain is, then run two minutes on and held again. Then the captain went to the gunroom, and that game was saved and opened once more. 156 opens.

| the save | opened on | what the player meets |
|---|---|---|
| made in a room, on the hash | the hash | the game as saved, in the room, by all three; two minutes on, the same; its next save opens the same |
| from before the rooms: the trunk's and the older copy's | the hash | the log as it was; the captain is in the room where the save has them, and now has a view of it; the gunroom can be stood in; by all three |
| made in a room, on the hash | the trunk | opens by all three, the checkpoint too; the same log, the same place; no view from it (from the galley, the forecastle's, as that build has it); two minutes on the same; what it saves, it opens |
| the brig's | any | as it was: no rooms, nothing changed |

I also opened the hash's rooms on the older copy, in an earlier set of the same games without the clearing: its checkpoint is not used, and the player is told why in that copy's words ("it holds a thing of a kind a checkpoint may not hold, 'ChannelSpec'"); the journal then gives the same game to the same log. That is the frigate's first part and not the rooms.

The builder's table is true where I tried it. I did not try its two older builds.

## Cleared for action (OBSERVED)

| the save | by all three roads, on the hash |
|---|---|
| made in the cabin, then opened, and `clear for action` given there | opens with the walls up; when she is clear, the cabin is stood in with its walls down |
| made in the cabin while she is clearing | as saved |
| made in the cabin, the gunroom and on deck when she is clear; opened, and `secure the guns` given there | as saved, walls down; and they are down still when the guns are secured |
| made in the cabin after the guns are secured | as saved, walls down |
| the same made on the trunk or the older copy | the same view: what the save says of her clearing is read, and it was always there |

## A model who looks (OBSERVED)

A stand-in at the captain's station asked `ship_view` twice from the deck and from each room, then the game was saved.

- On the hash it is shown each room. On the trunk it is told to come on deck, from all but the galley.
- Opened on either build, whichever made it, by checkpoint, journal and acts: the log and the station's notes are as played. So an older game's "come on deck to see her" is not turned into a picture, nor the other way.

## The fifteen lines of `core/replay.py` (READ, and played above)

They are right. A hull that lacks any of the four figures gets those it lacks, and none it has is overwritten; only where her file can be read and has the same length of waterline; a file that is gone or broken leaves her as saved, and the save opens. They are run once, when a build new to the game takes it up. Saved by a build with the walls and no rooms, she gets the rooms. The figures go in and out of a checkpoint as plain tuples, and a hull without them is saved as before.

## The rest: a list, holding nothing

1. **WITHDRAWN, 2 January 2027, on the owner's word.** I wrote here that once cleared her cabin is bare for the rest of the voyage, and that it was worth a fault's number. That is so of this hash, which has no order to undo it; but the order is built: `secure from action` (680), at 6a27b6ae1 on `claude/ships-from-action`, which is not in this hash. I joined the two in a scratch copy (OBSERVED): cleared, then `secure from action`; the log says "The bulkheads are up, and the cabin furniture in its place", and the view has the cabin whole at that moment. Saved cleared, half secured, with the walls up, five minutes on, and half cleared a second time, each opens as saved by checkpoint, by journal and by the acts. The join has three small conflicts (`evolutions/runner.py`, `tools/checkpoint_names.py`, `tests/test_held_work.py`); in the first both sides are to be kept, and the other two I did not settle. No fault is wanted.
2. **Her log and the view part for some ten minutes as she clears.** "The bulkheads are down and the cabin furniture struck below" was written at tick 325; the walls are down in the view from tick 920, when the whole clearing ends. The docstring of `bulkheads_down` says so. With 680 joined it is so still, and the mend is small (READ, not tried): 680 keeps what stands cleared part by part, so let `stands.bulkheads_down` ask whether `bulkheads` is among `action_scripts.parts_cleared(ship)`.
3. **Her stern windows in an older save.** By its checkpoint she keeps the older, slightly smaller windows, and by its journal she has the new ones: they are in her profile, which the fifteen lines leave alone. The cabin takes its windows from the same figures (READ), so within and without agree. An edge.
4. An older save whose ship's file is named by a whole path into an older copy's folder that is still there is given what THAT file says, and so no rooms. My first probe did it by its own paths. In the game the path is `data/ships/...`, and it does not arise.

## What ran

Slow in, on the hash, `test_deck_places` whole: 37 passed. And of `test_deck_places`, `test_hull_frigate`, `test_older_checkpoints`, `test_checkpoint_of_a_ship`, `test_checkpoint_rulings`, `test_below` and `test_rooms`, those chosen by words for saves, files, pages and models: 149 passed, 8 skipped, 1 failed. The failure was my own environment's, which hid `node` from it; with `node` it passes, in the 37. The skips were not looked into.

**Not checked:** the page, the painter and the drawing (the view's reader's); a real picture; the whole suite; lint and types; the saves of 3feaec1bd and 978512eeb; a ship of another's with rooms, taken or in company.

## The probe

```python
# the frigate's rooms: saves by each road.  T make F | open F
import sys; T,MODE,F=sys.argv[1:4]; sys.path[:0]=[T,T+"/tests"]
import json,pathlib,tempfile,shutil,hashlib,pickle
from datetime import datetime
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.api import queries
from freesail.api.session import make_world,ship_factory
from freesail.world.knowledge import players_person
F=pathlib.Path(F); F.mkdir(parents=True,exist_ok=True)
DR=("bulkheads_m","cabin_m","gunroom_m","galley_m")
def new(ship="frigate-36.yaml"):
    return make_world(7,"data/ships/"+ship,Scenario(wind_from_deg=0.0,wind_speed_kn=8.0,gustiness=0.0,variability=0.0,region="mediterranean-west",position={"lat_deg":37.45,"lon_deg":-0.9},start_time=datetime(1805,6,14,12,0),ship_heading_deg=90.0))
def st(w):
    s=queries.snapshot(w); p=players_person(w); h=w.ship.spec.hull
    return dict(tick=w.clock.tick,where=p.where,stand=s.get("stand"),cleared=bool(w.ship.extra.get("cleared")),head=s["ship"]["heading"],sp=s["ship"]["speed_through_water"])
L=lambda w:json.loads(json.dumps([(e.tick,e.kind,e.text) for e in w.log.all()]))
def has(w): h=w.ship.spec.hull; return [k[:-2] for k in DR if getattr(h,k,None) is not None]
def put(w,n,note=""):
    replay.save_to_file(w,F/(n+".json")); a=[st(w),L(w)]; w.run(120); (F/(n+".txt")).write_text(json.dumps([a,[st(w),L(w)]])); print(n,a[0],note,has(w),flush=True)
def go(w,o,run=5): e=w.submit(o); print("    >",o,"|",e.text[:150]); w.run(run)
if MODE=="make":
    for i,p in enumerate(("cabin","gunroom","galley","sick berth","quarterdeck","hold")):
        w=new(); w.run(5); go(w,f"go to the {p}"); put(w,f"{i}-{p.replace(' ','_')}")
    w=new(); w.run(5); go(w,"go to the cabin"); put(w,"6a-cabin-to-be-cleared")
    w=new(); w.run(5); go(w,"clear for action",400); go(w,"go to the cabin"); put(w,"6b-walls-down-not-clear")
    w.run(900); go(w,"go to the cabin"); put(w,"7a-cleared-cabin"); go(w,"go to the gunroom"); put(w,"7b-cleared-gunroom"); go(w,"go to the quarterdeck",20); put(w,"7c-cleared-deck"); go(w,"secure the guns",400); go(w,"go to the cabin"); put(w,"8-secured-cabin")
    w=new("brig.yaml"); w.run(5); go(w,"go to the cabin"); put(w,"9-brig-cabin")
else:
    for p in sorted(F.glob("*.json")):
        a,b=json.loads((F/(p.stem+".txt")).read_text())
        for how in ("checkpoint","journal","acts"):
            t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(p,t/"a.json"); how=="checkpoint" and shutil.copy(p.with_suffix(".checkpoint"),t/"a.checkpoint")
            try:
                if how=="acts": w=replay.replay(json.loads(p.read_text()),ship_factory,road=replay.BY_ACTS); H,wd="",[]
                else: w,r=replay.load_report(t/"a.json",ship_factory); H,wd=r.how,[x[:330] for x in r.words if "could not" in x or "part" in x and "played in part" not in x]
                def c(x): s=json.loads(json.dumps(st(w))); d={k:(x[0][k],s[k]) for k in s if s[k]!=x[0][k]}; l=L(w); return ("log" if l==x[1] else ("LOG DIFFERS",next(((u,v) for u,v in zip(x[1],l) if u!=v),(len(x[1]),len(l)))),d or "state")
                one=c(a); h=has(w); w.run(120); two=c(b); w.submit("go to the quarterdeck"); w.run(10); w.submit("go to the gunroom"); w.run(10); s=st(w)["stand"]
                if p.stem[0] in "06": w.submit("go to the quarterdeck"); w.run(30); ee=w.submit("clear for action").kind; w.run(1100); w.submit("go to the cabin"); w.run(5); s=(s,"cleared there",ee,st(w)["stand"])
                if p.stem[0]=="7": w.submit("go to the quarterdeck"); w.run(30); ee=w.submit("secure the guns").kind; w.run(400); w.submit("go to the cabin"); w.run(5); s=(s,"secured there",ee,st(w)["stand"])
                q=t/"again.json"; replay.save_to_file(w,q); z=replay.load_report(q,ship_factory)[0]; x=(L(z)==L(w),st(z)==st(w))
                print(p.stem,how,H,"| opens as saved",one,"| two minutes on",two,"| file has",len(h),"| gunroom:",s,"| its own save again",x,wd,flush=True)
            except Exception as e: print(p.stem,how,"RAISES",type(e).__name__,str(e)[:300],flush=True)
```
