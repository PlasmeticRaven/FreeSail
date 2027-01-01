# Verdict 57: three of package 151's stack, by the code

| Hash | What | Verdict |
|---|---|---|
| f5cc130faebfeba0c5390c107a4ba8a89181434f | 514, a boat sent by the lookout's words, and recalled | **PASS** |
| f733cb427f12a7182843955b27d185f2f3a38a93 | 530, people parted from their own ship | **PASS**, one should |
| 3288567164544c4979697b66784f831eb65aeccd | 516 S-A, the director moves a person aboard | **NOT YET: two musts**, one should |

Each read as the diff against the one beneath it, in `freesail/` and `data/`. Tried at 328856716, which
holds all three, and beside it at e701175ab and the trunk's 8f8a5b2be. Python 3.11. Seats were held by
the repository's own stand-in model.

## MUST 1 (S-A): the director moves a person whom a model holds

OBSERVED. Our frigate and the Lynx, a stand-in seated as the Lynx's officer of the watch, Mr Newton.
`person: "Mr Newton" goes to the hold`: done, "aboard the Lynx: Mr Newton goes to the hold", and a
minute later he is in the hold. The order's own text says "a held station's person, refused". For the
same man `goes aboard the Amazon by the boat` is refused: "holds the officer of the watch's station (a
model); the director moves no held person".

READ. `orders.reach` looks the name up among OUR people only; the new form takes a person of any ship,
and has no check of its own, as `_goes_aboard_by_the_boat` has. Our own held people are refused, and
so is a captain of any ship.

**Least mend, tried** (both are then refused in words). In `_goes_within`, before `target` is chosen;
it asks for the man and not his name, since two ships may each have one of that name:

```python
for hull in {id(h): h for h in [world, *(getattr(world, "hulls", None) or {}).values()]}.values():
    for st, _who, holder in held_stations(hull):
        if hull.stations.holder(st) is person:
            raise WorldOrderError(
                f"{person.name} holds the {st}'s station ({holder}); the director moves no "
                "held person: his holder goes by his own word"
            )
```

## MUST 2 (S-A): a man taken off a ship that is gone is told he goes, and never comes

OBSERVED. The Nancy's mate aboard us, and the Nancy gone (foundered, and the same with her voyage
ended). `person: "Mr Cannon" goes to the cabin`: done. Ten minutes on he is on the quarterdeck still.
Every later order for him is refused, "Mr Cannon is on his way already", and the captain's `send for`
too, "is sent for already". It is the rescue the step was asked for (standard case 5).

READ. A move is finished by the list of his own ship's people (`People.tick`), and his ship is gone.
While she is only far off (tried at nine miles) he moves as he should.

The captain's `send for` has the same fault without S-A, at e701175ab. On the trunk it cannot be met,
because there he vanishes with his ship. So the mend belongs beneath, and serves both.

**Least mend, tried** (he comes to the cabin). In `People.tick`, the loop goes also over those aboard
whose ship is no more:

```python
hulls = getattr(self.world, "hulls", None) or {}
left = [p for p in self.visitors() if hulls and str(p.home or "") not in hulls]
for p in [*self.people, *left]:
```

## SHOULD (S-A): a dead man walks

OBSERVED. Our gunner killed by the game's own road (`_station_killed`): `goes to the cabin` is
answered "done: Mr Porter goes to the cabin; he is dead", and the log says "Mr Porter came to the
cabin". Mend: refuse `p.dead` in `goes_to`, beside the sick. By reading, `send_for` wants it as well,
and did before this.

## SHOULD (530): about a mile off, the line comes again and again

OBSERVED by calling the function with two ships at 0.99 and 1.01 miles by turns: 31 lines in an hour,
each of them notable. In the plays I ran the ships parted for good and it was said once. Two ships in
company at about a mile would meet it. Mend: let it be said again only after she has been well within
a pull, say half a mile.

## Your questions, one by one

- **Whom can the director's line move?** Ours, a visitor aboard us, another ship's man about his own
  ship. Refused in words: the player; our held people; any ship's captain; the sick; a man at a task;
  one on his way already; a prisoner confined or on his parole (by reading, both have a place of
  confinement); ashore or in a boat; a place that is none; nobody of that name. Not refused and should
  be: must 1, and the dead.
- **Replay.** One game with all three in it (two people moved, a recall, a parting told) was saved and
  read back by its checkpoint and, that taken away, by replay: the same log, line for line, both
  times. A copy taken while a man was on his way finished the move alike.
- **Anything new kept on a world?** One thing: whom she has been told of (`_parted_told`, 530). It is
  in the checkpoint, and nothing was told twice after it. S-A uses the move in hand that was there.
- **Do the two new forms shadow an older one?** No. 57 orders were given to the tree beneath and to
  this one. Ten answers differ, as they were meant to but for the first edge below: `the frigate` with two in sight is now refused
  and both are named (two orders); the two new forms; five hails of a boat; and `call the boat`, no
  order as before, which now suggests `recall the boat`. `call the watch`, `call all hands`, `call the
  surgeon` and every other hail read as they did.
- **The two raises in `stations.py`:** both give the new sentence for our own boat, and the old one for
  all else I tried: the deck, the masthead, the boatswain, `the boats`.
- **The recall with hands in her:** twelve of fifteen men under way, and then the second load of three:
  the men are back in their watches, and the two ships' count is whole both times.
- **What a seated model is shown:** the parting is the deck's, so a captain below is not told (by
  reading). It names the ship as the deck knows her, "the frigate" for one unnamed.

## Edges (they hold nothing)

- `hail the launch of the Juno`, or `the boat of the brig`, is answered of OUR launch: "is not away".
- An old save that sent the boat to "the frigate" with two in sight would part there if replayed by its
  orders on this build. Its checkpoint is not touched.

## What ran

22 test files on 328856716, the three new ones among them, without the slow tests: **1,740 passed**,
none failed; 61 slow ones were left out.

## Not checked

The slow tests; Windows; the stack beneath (the tow's must is player A's); a held person of another
ship who is a visitor aboard us (the mend asks for the man wherever he stands). No agent program,
outside model or service was started.

## Probes

Must 1:

```python
import sys; sys.path.insert(0, sys.argv[1]); 
from tests.test_known_by_their_ship import two_frigates, _mate_aboard_us
from tests import test_crews as TC
from freesail.agents import Harness, SamplingPolicy
from freesail.agents.fake import Fake
from freesail.agents import agent as AG
from freesail.world import orders as WO
import inspect
def said(w,t):
    r=w.world_order(t,"the test"); return r.data.get("result"), r.text[:330]
from freesail.agents import reply
pol=SamplingPolicy.in_lockstep(600,"notable","urgent")
def seat(hull, kind):
    st=getattr(AG,kind)
    st=st(pol,10**6,world=hull)
    h=Harness(hull,st,Fake([reply("")],loop=True)); h.start(); return h
for kind in ("officer","captain","watcher"):
    w,_v,lynx=two_frigates()
    try: seat(lynx, kind)
    except Exception as e: print(kind,"seat:",repr(e)[:200]); continue
    w.run(5)
    for st,p,who in WO.held_stations_everywhere(w): print("  held:",st,p,who)
    st=[x for x in WO.held_stations_everywhere(w) if x[2]=="a model"][0]
    p=lynx.people.find(st[1]) if st[1] else None
    if p is None: continue
    print(kind,p.name,"at",p.where,"hull",p.hull==lynx.id, "ours of that name:", w.people.find(p.name))
    for words in ("goes to the hold","goes ashore","goes aboard the "+w.players.ship.name+" by the boat"):
        t=f'person: "{p.name}" {words}'
        c=w if words.startswith("goes to") else __import__("freesail.core.replay",fromlist=["x"]).trial_copy(w,raising=True)
        print("   ",words,"->",said(c,t))
    w.run(70); print("    a minute on he is", p.where)
```

Must 2, the checkpoint of 530, and the mile:

```python
import sys; sys.path.insert(0, sys.argv[1]); 
from tests.test_known_by_their_ship import _mate_aboard_us
from tests.test_parted_from_her_own import beside_the_juno, sent_across, _make_sail, _till_told, _parted
from freesail.core import replay
def said(w,t):
    r=w.world_order(t,"the test"); return r.data.get("result"), r.text[:200]
which=sys.argv[2]
if which=="gone":
    w,hull,mate=_mate_aboard_us(); print(w.vessels.find("Nancy").put_out()); w.run(130)
    print("her hull still there:", str(hull.id) in w.hulls, "he:", mate.where, mate.hull==w.players.id)
    print(said(w,f'person: "{mate.name}" goes to the cabin')); w.run(600); print("ten minutes on:", mate.where, mate.pending)
    print(said(w,f'person: "{mate.name}" goes to the gunroom')); print(w.submit(f"send for {mate.name}").text[:200])
    print(w.submit(f"where is {mate.name}").text[:200]); print(w.submit("fill away").kind, w.submit(f"send the boat to the Lizard").text[:100])
if which=="told":
    w=beside_the_juno(); b,g=w.people.find("the boatswain"),w.people.find("the gunner"); sent_across(w,b,g); _make_sail(w); print(_till_told(w))
    n=len(_parted(w)); print("told:", w.people.__dict__.get("_parted_told"))
    c=replay.trial_copy(w,raising=True); print("told in the copy:", c.people.__dict__.get("_parted_told")); w.run(600); c.run(600); print("own", len(_parted(w))-n, "copy", len(_parted(c))-n, [e.text for e in w.log]==[e.text for e in c.log])
    import pickle
if which=="wobble":
    from freesail.world.geo import destination
    from freesail import units
    w=beside_the_juno(); b=w.people.find("the boatswain"); sent_across(w,b)
    from freesail.world import crews as K
    v,h=K.station_world(w,"Juno"); n0=len(_parted(w))
    for i in range(60):
        h.__dict__  # the two kept in company about a mile apart: she moves .99 to 1.01
        d=1.0+(0.01 if i%2 else -0.01)
        p=destination(w.position,230.0,d*units.NAUTICAL_MILE)
        try: w.people.world  ; import unittest.mock as mk
        except Exception: pass
        import freesail.world.geo as G
        real=G.bearing_and_distance
        G.bearing_and_distance=lambda a,b,_d=d: (real(a,b)[0], _d*units.NAUTICAL_MILE)
        out=w.people._parted_from_her_own(); G.bearing_and_distance=real
        if i<4: print(out)
        n0+=len(out)
    print("lines in an hour about a mile:", n0)
```

The places, the founder, the copy on the way:

```python
import sys; sys.path.insert(0, sys.argv[1]); 
from tests.test_known_by_their_ship import two_frigates, _mate_aboard_us
from freesail.agents import Harness, SamplingPolicy, reply
from freesail.agents.fake import Fake
from freesail.agents import agent as AG
from freesail.world import orders as WO
from freesail.core import replay
from freesail.world import people as PP
def said(w,t):
    r=w.world_order(t,"the test"); return r.data.get("result"), r.text[:330]
pol=SamplingPolicy.in_lockstep(600,"notable","urgent")
# A. places
w,_v,lynx=two_frigates(); sur=w.people.find("the surgeon")
for words in ("goes to the deck","goes to the masthead","goes to the cockpit","goes to the magazine","goes to the sick berth","to the quarterdeck","comes on deck","comes to the cabin","goes to the surgeon's cabin","goes to the gunroom","goes to the shore","goes to the Lynx","goes to the yards"):
    c=replay.trial_copy(w,raising=True); r=said(c,f'person: "{sur.name}" {words}'); c.run(70); print(words,"|",r,"|",c.people.find("the surgeon").where)
# B. a visitor whose own ship founders while aboard us: goes about, and send for
from freesail.world.water import WaterState
w,hull,mate=_mate_aboard_us()
with w.as_hull(hull): hull.water._founder(WaterState(), w.clock.tick)
w.run(70); print("founder", mate.hull==w.players.id, mate.where, str(hull.id) in w.hulls)
c=replay.trial_copy(w,raising=True); m=next(p for p in c.registry.persons() if p.name==mate.name)
print(said(c,f'person: "{mate.name}" goes to the cabin')); c.run(130); print("director's:", m.where, m.pending)
c=replay.trial_copy(w,raising=True); m=next(p for p in c.registry.persons() if p.name==mate.name)
with c.as_hull(c.players): print(c.submit("go to the cabin").text[:80])
print(c.submit(f"send for {mate.name}").text[:160]); c.run(130); print("send for:", m.where, m.pending)
# C. replay by acts and by checkpoint
w,_v,lynx=two_frigates(); sur=w.people.find("the surgeon"); hers=lynx.people.find("the surgeon")
print(said(w,f'person: "{sur.name}" goes to the cabin'),said(w,f'person: "{hers.name}" goes to the cabin'))
w.run(20); c=replay.trial_copy(w,raising=True); w.run(100); c.run(100)
print("checkpoint mid-way same:", [e.text for e in w.log]==[e.text for e in c.log], c.people.find("the surgeon").where)
# dead, asleep, ashore, in boat
w,_v,lynx=two_frigates(); sur=w.people.find("the surgeon"); sur.dead=True; print("dead:",said(w,f'person: "{sur.name}" goes on deck'))
```

The 57 orders, run on each tree:

```python
import sys, json; sys.path.insert(0, sys.argv[1]); sys.path.insert(1,sys.argv[1]+"/tests")
from freesail.agents import director as D
from freesail.core import replay
from tests.test_crews import hove_to_world
SHIP='ship: a frigate "{}" of Britain at {}, bound for Falmouth, intent: bound for Falmouth'
w=hove_to_world(); D.set_brief(w,"quiet-passage",source="the test")
for t in (SHIP.format("Juno","49 29.85 N 5 30.4 W"),SHIP.format("Cygnet","49 29.7 N 5 30.8 W"),'ship: a merchant brig "Nancy" of Britain at 49 30.4 N 5 29.6 W, bound for Falmouth, intent: bound for Falmouth','ship "Juno": order heave to for a watch','ship "Cygnet": order heave to for a watch','ship "Nancy": order heave to for a watch'):
    assert w.world_order(t).data.get("result")=="done", t
w.run(125)
m=[p for p in w.people.all if p.role in("mate","first lieutenant","boatswain","gunner")]; a,b=m[0].name,m[1].name
L=[f"send the boat to the Juno with {a}",f"send the boat to the Juno with {a}, {b}",f"send the boat to the Juno with {a} and {b}",f"send the boat to the Juno, with {a}",f"send the boat to the brig with {a}",f"send the boat to the brig, with {a} and {b}",f"send {a} to the Juno",f"send {a}, {b} to the Juno",f"send {a} and {b} to the brig",f"send the boat to the frigate with {a}",f"send the launch to the Cygnet with {a}",f"send the boat aboard the brig for the mate",f"send the boat to the nearest sail with {a}",f"send the boat to the nearer frigate with {a}",f"send the boat to the farther frigate with {a}",f"send the boat to the other frigate with {a}","send the boat to the shore","send the boat ashore","send the boat to the mark","send the boat to the quay, and wait","send the boat to the cask",f"send the boat to the sail to larboard with {a}",f"send the boat to the frigate on the larboard beam with {a}",f"send the boat to the brig bearing NE with {a}","the boat alongside","come alongside","back to the ship","recall the boat","call the boat back","recall the hands","call the watch","call all hands","call the surgeon","recall","call the boat","hail the boat","hail the boat: come back","hail the launch","hail the brig: what ship?","hail the boats","hail the launch of the Juno","hail the Juno","hail the frigate: what ship","hail the boat of the brig","hail boatswain","hail the boatswain: aloft there","hail the deck","hail the masthead","hail the cutter ahead: what ship?","hail the cutter","hail the fishing boat",f"transfer ten hands to the Juno",f"send the boat to the Juno with a letter",f"send ten hands to the brig in the boat","say to the boat: come back","the boat to the Juno, with ten hands","send the boat to the Juno with ten men, and the boatswain"]
out={}
for t in L:
    c=replay.trial_copy(w,raising=True); e=c.submit(t); c.run(4)
    out[t]=(e.kind, e.text[:260], str(c.dealings.boat.to_hull if c.dealings.boat.away else ""))
json.dump(out,open(sys.argv[2],"w"))
```

The save and its two roads:

```python
import sys, tempfile, pathlib; sys.path.insert(0, sys.argv[1]); sys.path.insert(1,sys.argv[1]+"/tests")
from freesail.core import replay
from freesail.api.session import ship_factory
from tests.test_parted_from_her_own import beside_the_juno, sent_across, _make_sail, _till_told
from freesail.world import crews as K
w=beside_the_juno(); b,g=w.people.find("the boatswain"),w.people.find("the gunner")
sur=w.people.find("the surgeon"); h=K.station_world(w,"Juno")[1]; hers=h.people.find("the surgeon")
for p in (sur,hers): print(w.world_order(f'person: "{p.name}" goes to the cabin',"the test").data.get("result"))
print(w.submit(f"send the boat to the Juno with {b.name}").kind); w.run(90); print(w.submit("recall the boat").kind)
w.run(600); print(w.submit(f"send the boat to the Juno with {b.name} and {g.name}").text); w.run(3600); print(b.hull,w.dealings.boat.away); _make_sail(w); print(_till_told(w)); w.run(300)
f=pathlib.Path(tempfile.mkdtemp())/"s.json"; replay.save_and_say(w,f)
L=lambda x:[(e.tick,e.kind,e.text) for e in x.log]
c,r=replay.load_report(f,ship_factory); print(r.how, getattr(r,"road",None), L(c)==L(w)); 
for q in f.parent.glob("*"): 
    if q!=f: print("set aside",q.suffix); q.unlink()
c,r=replay.load_report(f,ship_factory); print(r.how, getattr(r,"road",None), L(c)==L(w), len(L(w)))
hh=c.hulls[h.id]; print("places", c.people.find("the surgeon").where, hh.people.find("the surgeon").where, c.people.__dict__.get("_parted_told"))
```

The recall with hands; the dead man:

```python
import sys; sys.path.insert(0, sys.argv[1]); sys.path.insert(1,sys.argv[1]+"/tests")
from tests.test_company_moved import cutter_and_the_fly_taken_up, TR, _until_home
from freesail.core import replay
w,cutter,fly,me=cutter_and_the_fly_taken_up(); g0,r0=len(TR._hands(cutter)),len(TR._hands(fly)); print("giver",g0,"receiver",r0)
e=w.submit("transfer fifteen hands from the Sherbourne to the Fly"); print(e.text[:200])
for wait in (40,None):
    c=replay.trial_copy(w,raising=True); cu=c.hulls[cutter.id]; fl=c.hulls[fly.id]
    if wait: c.run(wait)
    else:
        n=0; seen=[]
        while n<4000:
            c.run(10); n+=10
            got=len(TR._hands(fl))-r0
            if got and cu.dealings.boat.hands and any(j.kind=="boat_to" and j.payload.get("stage")=="alongside" for j in cu.dealings.jobs): break
        c.run(20); print("second load away at",n,"landed",got)
    b=cu.dealings.boat; print("phase",b.phase,"hands",len(b.hands),"loads",len(b.loads))
    with c.as_hull(cu): r=c.submit("recall the boat")
    print(r.text); t=c.clock.tick
    for _ in range(300):
        if not cu.dealings.boat.away: break
        c.run(10)
    print("home after",c.clock.tick-t,"away",cu.dealings.boat.away,"in her",len(cu.dealings.boat.hands),"giver",len(TR._hands(cu)),"receiver",len(TR._hands(fl)), "sum kept", len(TR._hands(cu))+len(TR._hands(fl))==g0+r0)
```

```python
import sys; sys.path.insert(0, sys.argv[1]); sys.path.insert(1,sys.argv[1]+"/tests")
from tests.test_known_by_their_ship import two_frigates
def said(w,t):
    r=w.world_order(t,"the test"); return r.data.get("result"), r.text[:200]
w,_v,lynx=two_frigates(); g=w.people.find("the gunner")
# killed as the game kills (a sailor's wound), and the person's own state after
crew=w.ship.extra["crew"]; s=next(x for x in crew.sailors if x.id==g.sailor_id); s.hurt="killed"; s.hurt_how="a shot"
from freesail.crew import health
hs=[v for v in w.ship.extra.values() if hasattr(v,"_station_killed")]+[getattr(w,n) for n in dir(w) if not n.startswith("__") and hasattr(getattr(w,n,None),"_station_killed")]
print(len(hs)); hs[0]._station_killed(g,s); w.run(5)
print("dead",g.dead,g.where,g.aboard); print(said(w,f'person: "{g.name}" goes to the cabin')); w.run(70); print(g.where,[e.text for e in w.log][-1])
```
