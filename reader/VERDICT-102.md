# VERDICT 102: 676, a follow replayed by her id, `24076cc25`

**NOT YET.** One must, rare, with a mend of a line that I tried. What the hash is for is right on every ordinary road.

Python 3.11, Linux, with stand-ins only; no real agent program, model or client was started. All OBSERVED unless marked READ. "Before" is d79acd3c0, the commit under it. Founderings were put in by my probe's hand at a set tick.

## What you asked

**Saves made before the hash, with such a follow in them: right.** Nine games were made on d79acd3c0, each opened on the hash by its checkpoint, by its journal, and by the transcript and the acts, then run five minutes on.

| the game | before, by journal and both roads | the hash, by all |
|---|---|---|
| he commands the Fly; `follow Amazon` | the Fly is followed, and the logs part | as played |
| and orders given while she is followed | the same | as played |
| and back by `follow the ship` | the logs part | as played |
| Amazon, Fly, "the Amazon", there and back | the same as the first | as played |
| `follow Amazon` twice, then to the boat | the logs part | as played |
| `follow Amazon`, and she founders after, in play and replay | the Fly is followed | as played |
| he commands one ship; X, "the ship", Amazon, X | as played | as played |
| `follow "Amazon"` given as a world order | the Fly is followed | the right ship; one line too many: should 1 |
| she founders in the replay alone, before the follow | the Fly is followed, and it is said that the Amazon went down | **DOES NOT OPEN: the must** |

By checkpoint all nine are as played on both builds. Made on the hash, the nine answer the same.

**The forty saves hold no `follow` at all,** nor do any of the others I have kept, so they say nothing of it. The games above are in their place.

## The must: a save that opened does not open

He commands a second ship; in play he follows his first, who is afloat; in the replay she has foundered before that moment. By her id the replay now finds her, gone, and `World.follow` refuses. The refusal is not caught: the load ends with "No ship followed: the Amazon is gone from the sea", by the journal and by both roads, and with `--replay-anyway` too.

Before the hash the same save opened. The player was told that the replay parted, that the Amazon went down in it and was not lost in play, and `--until 600` was offered. Here nothing is offered; the save opens only to a player who thinks of an `--until` from before the follow.

It needs no checkpoint beside the save, and a replay that has already gone another way. So it is rare, and you may rule it an edge. I call it a must because a save that the trunk opens is refused, with no way said.

I looked for a commoner road to it, a save of an older build that let the player follow the sunk ship: 8c5e1d439 refuses that follow in play, so there is none there.

**LEAST MEND, tried in my probe:** take her id only where she is not gone (`hulls.gone`), and read the words otherwise. The save then opens with the very words it had before, and plays on ten minutes with no fault.

## Shoulds, holding nothing

1. **A follow given as a world order is replayed twice.** The save holds both the order and the line it wrote, and the replay gives both, so the followed ship's log has "Following the Amazon." one time too many, and the loader says that the replay parted. It is so before the hash, and in a game of one command too (`follow "X"`). Not this hash's; worth a fault's number. The director's own road to a follow writes the line and no order (READ), and should not have it.

## What ran

Slow in: `test_follow_replayed`, `test_ship_not_there`, `test_ship_gone_while_followed`, `test_nobody_commanding`: 98 passed.

**Not checked:** the whole suite; `test_observer` (cut by my own time limit); lint and types.

## The probe

```python
# 676: saves with `follow` in them.  T make F | T open F
import sys; T,MODE,F=sys.argv[1:4]; sys.path[:0]=[T,T+"/tests"]
import json,pathlib,tempfile,shutil
from test_between_hulls import _brig_alongside
from test_ship_changed import fly_taken_up
from freesail.core import replay
from freesail.core.world import World
from freesail.api.session import ship_factory
from freesail.world.knowledge import players_person
from freesail.world.water import WaterState
F=pathlib.Path(F); F.mkdir(parents=True,exist_ok=True); AT=[0,""]; whole=World._second
def second(self):
    whole(self)
    if AT[0] and self.is_followed and self.clock.tick==AT[0]:
        h=self.first_hull if AT[1]=="first" else self.hulls.get(AT[1])
        if h is not None:
            with self.as_hull(h): h.water._founder(WaterState(),AT[0])
World._second=second
L=lambda w:json.loads(json.dumps({k:[(e.tick,e.kind,e.text) for e in h.log.all()] for k,h in [("first",w.first_hull),*[(i,x) for i,x in w.hulls.items() if x is not w.first_hull]]}))
def S(w): p=players_person(w); return [w.clock.tick,str(w.followed),str(w.players.id),p and str(p.hull)]
def say(w,o):
    e=w.submit(o); print("    >",o,"|",e.kind,e.text[:90]); w.run(40)
def put(w,n):
    replay.save_to_file(w,F/(n+".json")); a=[L(w),S(w)]; w.run(300); (F/(n+".txt")).write_text(json.dumps([a,[L(w),S(w)]])); print(n,a[1],[x["line"]["data"] for x in w.inputs if (x.get("line") or {}).get("kind")=="driver.follow"],flush=True)
def cmd():
    AT[0]=0; w=fly_taken_up()[0]; w.run(60); return w
if MODE=="make":
    w=cmd(); w.follow("Amazon"); w.run(90); put(w,"a-first")
    say(w,"heave the log"); say(w,"make sail"); put(w,"b-first-orders")
    w.follow("the ship"); w.run(60); say(w,"make sail"); put(w,"c-back-by-the-ship")
    w.follow("Amazon"); w.run(50); w.follow("Fly"); w.run(50); w.follow("the Amazon"); w.run(50); put(w,"d-there-and-back")
    w=cmd(); e=w.world_order('follow "Amazon"',"the owner"); print("   world order",e.text[:100]); w.run(90); say(w,"heave the log"); put(w,"e-by-world-order")
    w=cmd(); w.follow("Amazon"); w.run(60); w.follow("Amazon"); w.run(30); say(w,"go to the boat"); put(w,"f-then-to-the-boat")
    w,_v,b=_brig_alongside(); w.run(60); w.follow("X"); w.run(60); w.follow("the ship"); w.run(60); w.follow("Amazon"); w.run(60); w.follow("X"); w.run(40); put(w,"g-one-command")
    w=cmd(); w.follow("Amazon"); w.run(60); AT[:]=[w.clock.tick+30,"first"]; w.run(200); put(w,"h-first-sinks-followed"); (F/"h.at").write_text(str(AT[0]))
    w=cmd(); w.follow("Amazon"); w.run(200); put(w,"i-first-sinks-in-the-replay")
else:
    for p in sorted(F.glob("*.json")):
        a,b=json.loads((F/(p.stem+".txt")).read_text()); AT[:]=[int((F/"h.at").read_text()),"first"] if p.stem[0]=="h" else [[x for x in json.loads(p.read_text())["inputs"] if (x.get("line") or {}).get("kind")=="driver.follow"][0]["tick"]-20,"first"] if p.stem[0]=="i" else [0,""]
        for how in ("checkpoint","journal","transcript","acts"):
            t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(p,t/"a.json"); how=="checkpoint" and shutil.copy(p.with_suffix(".checkpoint"),t/"a.checkpoint")
            try:
                wd=[]
                if how in("checkpoint","journal"): w,r=replay.load_report(t/"a.json",ship_factory); wd=[x[:260] for x in r.words if "parted" in x or "gone" in x or "down" in x]
                else: w=replay.replay(json.loads(p.read_text()),ship_factory,road=replay.BY_TRANSCRIPT if how=="transcript" else replay.BY_ACTS)
                one=(L(w)==a[0],S(w)==a[1] or S(w)); w.run(300); two=(L(w)==b[0],S(w)==b[1] or S(w)); print(p.stem,how,"opens",one,"on",two,wd,flush=True)
            except Exception as e: print(p.stem,how,"RAISES",type(e).__name__,str(e)[:330],flush=True)
```
