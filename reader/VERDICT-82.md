# Verdict 82: package 148's `3b2c8e786` (carried fault 651)

**NOT YET. One must, by two ways in:** when the seat's door comes while the captain is away, the model sits in the launch under no seat and no budget. On the trunk the same play was counted. A mend of ten lines at the desk, tried, closes both.

What the commit set out to mend, a seat whose model was at its station before he left, is mended. Read on Python 3.11 against its merge of the trunk (`bde2d05f9`, "before" below). Every model was a stand-in of mine; no command-line agent program was started. OBSERVED is what I ran; READ is what I only read.

## The must (OBSERVED)

**First way: the door comes for the first time while he is away.** A seat of 2 samples is ordered aboard the ship; he goes into his launch; then the door comes.

| | before | `3b2c8e786` |
|---|---|---|
| where the model sits | the launch | the launch |
| the seat counts | 1 of 2, then 2 of 2 | 0 of 2 |
| what becomes of it | stood down when the 2 are spent | "the seat ends, its station was released" within the minute; the model goes on, 5 samples and more in 80 minutes |

The same by the bridge, the API door and the runner.

**Second way: `seat again` is given while he is away, and the API door comes.** The seat had used 1 of 6. The model sits in the launch and is sampled; the seat stays at 1 of 6 for good and waits for a door that is already in. Before: counted to 5 of 6 in the same time.

The cause is one: the seat now says "the ship", and the desk still seats its door in the hull followed. It is 651's own harm, and worse than the trunk in these two plays.

**The mend, tried** (`freesail/agents/remote.py`, in `station`, where no ship is named): a door that matches a seat on the player's own ship is seated aboard the ship the seat names. Both ways then count, and the first stands the model down at 2, aboard her, by all three doors. The lighter mend of my early word (to move the seat to the launch at its admission) closes the first way only.

```python
            else:
                # a seat on the player's own ship is taken aboard HER, whichever hull he is in
                from freesail.world import seats as of_seats
                from freesail.world.orders import director_seats as held_seats

                full = station_factory(world, name)[0]
                mine = of_seats.match(parent, "", full, model_name)
                hull = of_seats.hull_of_seat(parent, held_seats(parent)[mine]) if mine else None
                if hull is not None and hull is not parent and hull is not parent.own:
                    world = hull
```

## What the lead asked

1. **A save made while he is away, the three roads (OBSERVED): right.** The seat, its hull, its holder and its count are the play's by the transcript and by the acts, for a budget of samples and of hours. By the checkpoint the seat, holder and count are there, and after four minutes more they still are.
2. **A save of the trunk's with a seat in it, no hull said (OBSERVED, eight saves, by the checkpoint and by the journal).** No door yet; the model in, aboard; twenty seconds after he left; five minutes after. The same seats, holders and counts. Saved twenty seconds after he left, the seat is kept here where the trunk ended it at the next minute. Saved after the trunk had ended it, the checkpoint has it ended still, and the journal keeps it, and the load says that the director's notes differ by one entry.
3. **An older copy opening a save that has the word (OBSERVED, the same eight made here): it opens all of them, and refuses none.** It passes over the word. Aboard, the seat is as it was; with him away it ends at the next minute, as that copy always did.
4. **A door that comes while he is away:** the must. Right: a new program of the same model, where the station was still held, rejoins it aboard the ship and is counted on.
5. **The kept book (OBSERVED): right.** With him away and the session dropped, the seat goes into the book; the API door is then refused in the words it has for that. Before, it was let in uncounted.

## A fault of the trunk, for a number (OBSERVED)

**A seat of samples whose last sample falls on the minute parts by the acts when its ship is not the one followed.** Play, in the director's log: "The seat stood down: ... the budget ... is spent". By the acts: "The seat ends: ... its station was released", a minute later. The ships' logs, the release and the count are the play's, and so is the transcript's road. On the trunk I played it for a seat at another ship's captain. This commit brings the player's own ship under it while he is away, since her seat now lives on; a stand-by until a bell lands there. The look comes before the replay has given the sample of that second. It is of 632's kind.

## What ran

`test_seat_kept_while_he_is_away`, `test_seat_ends_on_a_bell`, `test_seat_hours_over_a_load`, `test_directors_last_word`, slow in: **30 passed**. No consent file is in the diff.

## Shoulds and edges

None beside the above.

## Not checked

Codex and Claude Code sessions started by the harbour for such a seat (they are seated by the same lines of the desk, READ); a prize or a consort he commands; a ship that founders with a seat on her; the tests against my trial mend; Windows; the whole suite.

## The probes

Run from the tree read, each under a time limit, in a clean environment whose PATH holds only decoys; the first argument is the tree. The first block is the set-up of the rest.

```python
import sys,json,pathlib,tempfile,time
TREE=sys.argv[1]; sys.path.insert(0,TREE); sys.path.insert(0,TREE+"/tests")
from test_mcp_server import Game
from test_kept_seat import read_whole
from freesail.agents import consent,director as D,mcp_server as M
from freesail.agents.remote import GameClient,Reply
from freesail.agents.model import ToolCall
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import seats as SS
from freesail.world.orders import director_seats
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
W="made-up-model-of-the-watch-8"; OFF="officer of the watch"
def game():
    t=pathlib.Path(tempfile.mkdtemp()); consent.Record(W,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent"); sf=load_scenario(TREE+"/data/scenarios/lesson-falmouth.yaml"); world=make_scenario_world(sf); begin(world,sf); g=Game(t,world=world); w=g.world
    w.consent_records_dir=str(t/"consent"); w.scenario.director={"models":[W],"seats":2,"seats_in_voyage":6}; D.set_brief(w,"quiet-passage",source="the test"); g.driver.tick(600); g.driver.submit("heave to"); g.driver.tick(600); return g,w,w.own
def order(g,t):
    with g.driver.lock: e=g.world.world_order(t,"the director")
    return e.data.get("result"),e.text[:230]
def away(g):
    for o in ("go to the boat","out oars","give way"): g.driver.submit(o)
def back(g):
    g.driver.submit("come alongside"); g.driver.tick(600); g.driver.submit("come aboard"); g.driver.tick(120)
class Door:
    "a stand-in for a client at each kind of door: stands by at each turn"
    def __init__(s,g,kind):
        s.kind=kind; s.g=g
        if kind=="mcp": s.b=M.Bridge(GameClient("http://localhost:8000","officer",http=g.http),W,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); r=s.b.serve("state",{}); read_whole(s.b,r); s.first=r
        else: s.c=GameClient("http://localhost:8000","officer",http=g.http); s.a=s.c.station(W,kind); s.first=str(s.a.get("words"))
        s.turn()
    def turn(s):
        if s.kind=="mcp":
            for _ in range(4): r=s.b.serve("stand_by",{"until":"a notable event"})
            return r
        a=s.c.turns(wait=0)
        if a.get("floor")=="model": a=s.c.reply(Reply("",(ToolCall("stand_by",{"until":"a notable event"}),)))
        return str(a.get("words"))
def st(w):
    held=[(i,k,x.model_name==W,x.agent.samples) for i,h in w.hulls.items() for k,x in (h.__dict__.get("agents") or {}).items() if not x.agent.released]
    seats={k:dict(adm=v.get("admitted"),hull=v.get("hull","-"),used=SS.used_words(w,k,v),holder=(lambda h:None if h is None else (getattr(h.world,"id",None) or getattr(getattr(h.world,"own",None),"id",None),h.agent.released))(SS.holder_of_seat(w,k,v))) for k,v in director_seats(w).items()}
    return dict(held=held,seats=seats,book=list(SS.ended_seats(w)))
def roads(w):
    d=json.loads(json.dumps(w.save())); o=[]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try: c=replay.replay(json.loads(json.dumps(d)),ship_factory,road=r); o.append((c.log.digest()==w.log.digest(),[x.text for x in D.log_of(c).entries]==[x.text for x in D.log_of(w).entries],{k:dict(v) for k,v in director_seats(c).items()}=={k:dict(v) for k,v in director_seats(w).items()},st(c)["seats"]==st(w)["seats"]))
        except Exception as e: o.append(repr(e)[:200])
    return o
LOG=lambda w,n=3:[x.text[:170] for x in D.log_of(w).entries if x.kind=="director.seat"][-n:]
if __name__=="__main__":
    print("== A: the seat ordered aboard; he goes into the launch; THEN the seat's door comes")
    for kind in ("mcp","api","runner"):
        g,w,ship=game(); print(kind,order(g,f"seat: {W} as officer for 2 samples")[0]); away(g); g.driver.tick(60)
        try: d=Door(g,kind); print("   taken:",d.first.replace("\n"," ")[:200])
        except Exception as e: print("   REFUSED",repr(e)[:300]); d=None
        print("   now",st(w)); 
        for _ in range(8):
            g.driver.tick(600)
            try: r=d.turn() if d else ""
            except Exception as e: r=repr(e)[:150]
        print("   80 minutes on",st(w),"|",LOG(w),"|",str(r).replace("\n"," ")[:160]); print("   roads",roads(w)); back(g); g.driver.tick(300); print("   he is back:",w.own is ship,st(w),flush=True)

# a door again, and the kept book
def drop(g,d):
    "its client goes"
    if d.kind=="mcp":
        try: d.b.close() if hasattr(d.b,"close") else None
        except Exception as e: print("close",repr(e)[:100])
    else: d.c.release("its session ended")
def goon(g,d,n=6):
    r=""
    for _ in range(n):
        g.driver.tick(600)
        try: r=d.turn() if d else ""
        except Exception as e: r=repr(e)[:150]
    return str(r).replace("\n"," ")[:130]
for kind in ("mcp","api"):
  for how in (("its station released",) if kind=="api" else ()):
    print("== B:",kind,"| admitted aboard, he goes away,",how,"- and a door of the same model comes again while he is away")
    g,w,ship=game(); order(g,f"seat: {W} as officer for 6 samples"); d=Door(g,kind); g.driver.tick(300); d.turn(); away(g); g.driver.tick(120); print("   away",st(w))
    if how=="its station released" or kind=="api": (d.c if kind=="api" else GameClient("http://localhost:8000","officer",http=g.http)).release("its session ended") if kind=="api" else g.driver.desk.release("officer","its session ended")
    g.driver.tick(120); print("   its session gone",st(w),LOG(w,1))
    try: d2=Door(g,kind); print("   again:",d2.first.replace("\n"," ")[:170])
    except Exception as e: print("   again REFUSED",str(e)[:260]); d2=None
    print("   ",st(w)); r=goon(g,d2); print("   an hour on",st(w),LOG(w,2),r); print("   roads",roads(w),flush=True)
print("== C: dropped and kept; 'seat again' given while he is away; the API door comes")
g,w,ship=game(); order(g,f"seat: {W} as officer for 6 samples"); d=Door(g,"api"); g.driver.tick(300); d.turn(); d.c.release("its session ended"); g.driver.tick(120); print("   kept",st(w)); away(g); g.driver.tick(120); print("  ",order(g,"seat again: officer")); print("  ",st(w))
try: d2=Door(g,"api"); print("   its door:",d2.first[:120])
except Exception as e: print("   its door REFUSED",str(e)[:260]); d2=None
print("   ",st(w)); r=goon(g,d2); print("   an hour on",st(w),LOG(w,2),r); print("   roads",roads(w))

# saves across the builds (make, then open)
# make: on the older build, games with a seat, saved aboard and while he is away; open: each by checkpoint and journal, the seat, holder, count; and played on
import shutil
MODE,OUT=sys.argv[2],pathlib.Path(sys.argv[3]); OUT.mkdir(parents=True,exist_ok=True)
if MODE=="make":
    for bud in ("6 samples","3 hours"):
        g,w,ship=game(); order(g,f"seat: {W} as officer for {bud}"); n=bud.replace(" ","")
        replay.save_to_file(w,OUT/f"{n}-nodoor.json"); d=Door(g,"mcp"); g.driver.tick(330); d.turn(); replay.save_to_file(w,OUT/f"{n}-aboard.json"); away(g); g.driver.tick(20); replay.save_to_file(w,OUT/f"{n}-away20.json"); g.driver.tick(300); replay.save_to_file(w,OUT/f"{n}-away.json"); print(n,st(w),flush=True)
else:
    for f in sorted(OUT.glob("*.json")):
        for road in ("checkpoint","journal"):
            t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(f,t/f.name)
            if road=="checkpoint": shutil.copy(f.with_suffix(".checkpoint"),t/(f.stem+".checkpoint"))
            try:
                c,rep=replay.load_report(t/f.name,ship_factory); a=st(c); wd=[x[:170] for x in rep.words if "another build" not in x]; c.run(240); print(f.stem,"|",rep.how,rep.road if rep.how!="checkpoint" else "","|",a["seats"],"| 4 min on",st(c)["seats"],LOG(c,1),wd,flush=True)
            except Exception as e: print(f.stem,road,"RAISED",type(e).__name__,str(e)[:300],flush=True)

# the last sample on the minute
def det(w):
    d=json.loads(json.dumps(w.save()))
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        c=replay.replay(json.loads(json.dumps(d)),ship_factory,road=r); A=[(e.tick,x.text) if False else (getattr(x,"tick",None),x.text[:140]) for x in D.log_of(w).entries for e in [0]]; B=[(getattr(x,"tick",None),x.text[:140]) for x in D.log_of(c).entries]
        fh=lambda q:[(e.tick,e.kind) for e in q.first_hull.log.all() if e.kind.startswith("agent.") or e.kind=="clock.bell"]
        oa,ob=w.first_hull.agents.get(OFF),c.first_hull.agents.get(OFF)
        print("   ",r,"| followed's log",c.log.digest()==w.log.digest(),"| the ship's log",c.first_hull.log.digest()==w.first_hull.log.digest(),"" if fh(w)==fh(c) else [(x,y) for x,y in zip(fh(w),fh(c)) if x!=y][:2],"| director's log",A==B,"" if A==B else next(((x,y) for x,y in zip(A,B) if x!=y),(A[len(B):],B[len(A):])),"| seats",st(c)==st(w),"| officer released at",oa.agent.released_tick,ob.agent.released_tick,"| acts",c.save().get("station_acts")==d.get("station_acts"))
Door.turn=lambda s:[s.b.serve("stand_by",{"until":"a glass"}) for _ in range(4)][-1]
if len(sys.argv)>2:
    from test_harbour import Port,PageClient
    P=Port(pathlib.Path(tempfile.mkdtemp())); C=PageClient(P.app); C.__enter__(); C.post("/api/harbour/start",json={"scenario":"data/scenarios/encounter.yaml"}); w=P.driver.world; g=Game(pathlib.Path(tempfile.mkdtemp()),world=w); consent.Record(W,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent"); w.consent_records_dir=str(g.tmp/"consent"); w.scenario.director={"models":[W],"seats":2,"seats_in_voyage":6}; D.set_brief(w,"quiet-passage",source="the test"); g.driver.tick(120)
    print("another ship:",order(g,f"seat: {W} as captain of Two Brothers for 2 samples")); d=Door.__new__(Door); d.kind="mcp"; d.g=g; d.b=M.Bridge(GameClient("http://localhost:8000","captain",ship="Two Brothers",http=g.http),W,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); read_whole(d.b,d.b.serve("state",{})); d.turn()
    OFF="captain"
    for _ in range(15): g.driver.tick(300); d.turn()
    dd=json.loads(json.dumps(w.save())); print("   ",LOG(w,1))
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        c=replay.replay(json.loads(json.dumps(dd)),ship_factory,road=r); A=[(x.tick,x.text[:120]) for x in D.log_of(w).entries]; B=[(x.tick,x.text[:120]) for x in D.log_of(c).entries]; print("   ",r,A==B,"" if A==B else next(((x,y) for x,y in zip(A,B) if x!=y),None))
```
