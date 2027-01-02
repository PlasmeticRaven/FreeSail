# VERDICT 96: package 152's line to its end, and package 148's 669

| hash | what | verdict |
|---|---|---|
| `01695b7a1` | the join | **PASS** (VERDICT-94) |
| `94889d012` | 667, a seat goes with its holder | **PASS** (VERDICT-95) |
| `e2224fdae` | 414, no door seats a model where the player sits | **PASS** |
| `c5fb34c6e` | 672, a save's stations seated in the order of play | **PASS** |
| `158330a08` | 669, an act made inside a second says so | **PASS** |

"The trunk" is 587809b65. OBSERVED is what I played, by stand-in models; READ is what I have from the code alone. Python 3.11, Linux; no real agent program, model or client was started.

## 414, played on `c5fb34c6e`, which holds it

**The three doors and the harbour (OBSERVED).** With the player at the officer's post:
- The MCP bridge, the API door and the local runner's door are each refused: "This station is held by the player." The bridge tells its model "No station is offered in this session: This station is held by the player.", and says the same if it calls again.
- It is so for a model whose yes is on record and for one never asked: no consent question is put.
- **A refusal leaves nothing.** The game's save is the same before and after it, the consent records are the same, and the desk holds no seat.
- Asking again for the lookout, and another model for the captain's station: let in as before. Both replays are the play's.
- A director's seat there is refused, as it was. A session of the harbour's is refused there and may be had for the lookout.
- A model that had the post, left, and comes back after the player has sat down is refused. On the trunk it was seated.

**An older save in which both had the station, NOT PLAYED BY ITS BUILDER (OBSERVED).** Made on the trunk, opened here by checkpoint and by journal, with a model that stood by and one that ordered:
- It opens with the log as played. The player has the post. The model's station stands there too, held, with nobody behind it, as any loaded station does.
- Its door is refused when it asks again, by the bridge and by the API, in the same sentence. It may have another station, and its yes stands.
- The station left held is opened a turn that nobody reads, and after an hour is nudged, as any loaded station whose door never comes. `stand down the officer` releases it, and the player keeps the post.
- **Nothing of its consent is left in a state the rules do not know.** No record is written or changed, and the model is asked nothing.
- Played on and saved, the log replays by both roads.

**A gap I looked for.** If the player could sit down while a model's consent conversation for that post is open, both would have it: nothing asks again when the conversation ends. I made it happen by the test's own hand. But the player's post is given only as a game begins (READ: `seat_player` has no other caller in play), before any door can ask. So it is an edge, and only worth a line if a player may one day sit down in the middle of a game.

## 672

**My own game that showed it (OBSERVED),** two models aboard the ship that is taken, four games:

| | the trunk | here |
|---|---|---|
| by transcript | 28 to 32 of her lines in another order | the play's |
| this build's save, by journal (by the transcript) | the same fault | the play's |

- **A save made on the trunk, opened here:** by checkpoint as played. By transcript the play's: that is "mended as it is opened". But THE LOADER GOES BY THE ACTS for a save of another build, and there 672 never showed. So for a player's older save the mend changes nothing; the sentence is true of the transcript alone.
- **This build's save, opened by the trunk's code:** it opens; by checkpoint as played; by journal as the trunk's own saves do there.

**Does any save that replayed rightly before now part? None that I could make.** Forty games by chance: officer, lookout, watcher and master, three models, stations taken, left and taken by another, some with the captain in the boat, and all who stand by woken in the same second.
- Made on the trunk: all forty replay there by both roads, and all forty here.
- Made here: all forty.

READ: a station taken again keeps its first seating in the save and its place in the list, so the two orders agree until a station is moved.

## 669

**(1) My fourth game of VERDICT-90: MENDED BY THIS HASH.** It is not the kind the builder set aside. On the trunk five of her lines stand in another order by the acts, from tick 1021; here none, and the three other games are right still. It is at the foot of this page. It builds the first action as it stands, with no seed of its own; run it with the tree as its one argument.

**In the game with two models aboard her,** by the acts, 12 to 14 of her lines were out of place on the trunk and 4 are here. Those four are from the strike that my probe's own hand gives between two ticks: an order of a player's wakes the lookout while it is being carried out. That is not an act inside a second, and it is as on the trunk.

**(2) Saves across the copies (OBSERVED).**
- **A save of before, opened here:** by each road as the trunk reads it.
- **This hash's save with the word in it, opened by the trunk's code:** it opens, is not refused, and is read as if the word were not there. Twenty-four saves by checkpoint, by journal and as another build's: all as played, and played on and saved, all as played. In the game with two aboard, where the trunk's own replay by the acts parts, it parts there by the same lines as it always did.
- **With package 152's line merged in, in a scratch copy** (c5fb34c6e with 158330a08, no conflict): the same saves, and its own, are all as played. Opened by the trunk's code they are as VERDICT-95 has it: every ship's log is as played when the save is opened, and the director's log lacks the seat that moved.

**(3) Models that order, and that only speak, at the whole minute (OBSERVED).** A captain and our officer who order, a lookout who only hails, and all who only stand by; on the ship followed and on one not followed; in the prize, on a visit, and at home; before, over and after the taking. On this hash and on the merged copy, apart from the four lines above, and from 672's own fault where 672 is not merged, both roads give the play.

**The test changed, by name: `test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it`: YES.** The new word is taken apart only where a station leaves, which one game does inside the second and the other between two. Everything else it compared it compares still.

## The rest: a list, holding nothing

1. 414: the gap above, if a player may ever sit down in the middle of a game.
2. 414: an older save's station, held under the player with nobody behind it, stays so until it is stood down. The player is not told that it is there.
3. An order given by hand between two ticks that wakes another station, by the acts: four lines, the trunk's own.

## What ran

On the merged scratch copy, slow in: `test_acts_made_inside_the_second`, `test_captain_away`, `test_clock_fault`, `test_players_station_at_the_door`, `test_taken_captains_seat`, `test_replies_placed`, `test_between_hulls`, `test_kept_seat`, `test_unseat_replays_by_acts`, `test_seat_on_another_ship_replays`, `test_seat_kept_while_he_is_away`, `test_agent_api`: 483 passed.

## Not checked

The known truths, the trials, the long suite, Windows. The harbour's page itself. An order made by a runner inside the game's own process, which 669 sets aside by its own account.

## The fourth game

```python
# the models on her ORDER at every whole minute, between two ticks; before the taking, over it, after it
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
W1,W2,W3="made-up-of-the-renard-8","made-up-of-the-cutter-9","made-up-lookout-7"
def R(w): return next(h for h in w.hulls.values() if getattr(h.ship,"name","")=="Renard")
LOG=lambda w:[x.text for x in D.log_of(w).entries if x.kind=="director.seat"]
idle=Reply(calls=(call("stand_by",until="1 minute"),)); N=[0]
def order(c,words):
    try:
        if c.turns(wait=0).get("floor")=="model": N[0]+=1; c.reply(Reply(calls=(call("submit_order",text=words[N[0]%len(words)]),))); return 1
        return 0
    except Exception as e: return 0
STEP=1
def say(c):
    try:
        if c.turns(wait=0).get("floor")=="model": c.reply(idle)
    except Exception: pass
for case in ("live","drop then seat again, taken"):
  for bud in ("60 samples","1 hours"):
    t=pathlib.Path(tempfile.mkdtemp())
    for m in (W1,W2,W3): consent.Record(m,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent")
    g=Game(t,first_action()); w=g.world; w.consent_records_dir=str(t/"consent"); w.scenario.director={"models":[W1,W3],"seats":3,"seats_in_voyage":9}; D.set_brief(w,"quiet-passage",source="the test"); g.driver.tick(60); r=R(w)
    with g.driver.lock: w.world_order(f"seat: {W1} as captain of Renard for {bud}","the director"); w.world_order(f"seat: {W3} as lookout of Renard for 90 samples","the director")
    mk=lambda st,m,ship="": (lambda c:(c.station(m,"api"),c)[1])(GameClient("http://localhost:8000",st,http=g.http,ship=ship))
    c1,c2=mk("captain",W1,"Renard"),mk("officer",W2); c3=c2
    cap=r.agents["captain"]; fired=0; struck=0; dropped=ag=False; lent=False; gave=[0,0,0]
    while w.clock.tick<2600:
        g.driver.tick(1); tk=w.clock.tick; now=any(e.kind=="action.fired" and e.tick==tk for e in w.log.tail(12)); fired+=now
        if not lent and cap.open_sample is not None: lent=True; c1.reply(Reply(calls=(call("hand_over",note="By the book."),)))
        if tk%60==STEP: [say(c) for c in (c1,c2,c3)]
        if tk>900 and not struck:
            struck=tk
            with w.as_hull(r): r.submit("strike the colours")
        if case!="live" and struck and not dropped: dropped=True; c1.release("the door closed")
        if dropped and not ag and SS.ended_seats(w): ag=True; g.driver.lock.acquire(); print("  ",w.world_order("seat again: captain of Renard","the director").data.get("result")); g.driver.lock.release()
        if tk%60==0:
            if not cap.agent.released: gave[0]+=order(c1,["hand over" if 0 else "ask the lookout what is in sight","sound the well"])
            gave[2]+=order(c2,["sound the well","ask the lookout what is in sight"])
        if struck==0 and fired>=3 and not cap.agent.released and not struck and tk>2300: break
    tkn="captain, taken in the prize" in r.agents
    print("==",case,bud,"taken",tkn,"struck",struck,"orders given at whole minutes (captain, lookout, ours)",gave,"seats",[(k,SS.used_words(w,k,v)) for k,v in director_seats(w).items()],[(k,h.agent.released,h.agent.samples) for k,h in r.agents.items()],[x[:90] for x in LOG(w)[-3:]])
    d=json.loads(json.dumps(w.save()))
    for q in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try:
            x=replay.replay(json.loads(json.dumps(d)),ship_factory,road=q); a=[(e.tick,e.text[:90]) for e in r.log.all()]; b=[(e.tick,e.text[:90]) for e in R(x).log.all()]
            print("   ",q,"ours",x.log.digest()==w.log.digest(),"hers",R(x).log.digest()==r.log.digest(),next(((p,q2) for p,q2 in zip(a,b) if p!=q2),""),"same lines but for their order",sorted(a)==sorted(b),"n parted",sum(p!=q2 for p,q2 in zip(a,b)),"dir",LOG(x)==LOG(w),flush=True)
        except Exception as e: print("   ",q,"ERR",repr(e)[:200],flush=True)
```

## 672: forty games by chance

`make <folder> 0 40`, and `open <folder>` on another tree.

```python
# 672: is any order of seating that replayed rightly before now parted? stations taken, left, taken by another, moved; all woken in one second
import sys; T,MODE,F=sys.argv[1:4]; sys.path[:0]=[T,T+"/tests"]
import json,pathlib,tempfile,random,shutil
from test_mcp_server import Game
from test_crews import hove_to_world
from freesail.agents import consent
from freesail.agents.remote import GameClient,Reply
from freesail.agents.model import ToolCall
from freesail.api.session import ship_factory
from freesail.core import replay
F=pathlib.Path(F); F.mkdir(parents=True,exist_ok=True)
MS=["made-up-one-1","made-up-two-2","made-up-three-3"]; ST=["officer","lookout","watcher","master"]
ROWS=lambda w:json.loads(json.dumps([(i,e.tick,e.kind,e.text) for i,h in w.hulls.items() for e in h.log.all()]))
def cmpr(a,b): return "ALL" if a==b else ("ORDER only" if sorted(map(str,a))==sorted(map(str,b)) else "LINES",str(next(((p,q) for p,q in zip(b,a) if p!=q),(len(b),len(a))))[:230])
if MODE=="make":
    for s in range(int(sys.argv[4]),int(sys.argv[5])):
        R=random.Random(s); t=pathlib.Path(tempfile.mkdtemp()); g=Game(t,hove_to_world()); w=g.world; w.consent_records_dir=str(t/"consent")
        for m in MS: consent.Record(m,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent")
        C={}; did=[]
        for step in range(9):
            st=R.choice(ST)
            if st in C and R.random()<.6: C.pop(st).release("its session ended"); did.append("-"+st)
            elif st not in C:
                try: c=GameClient("http://localhost:8000",st,http=g.http); c.station(R.choice(MS),"api"); C[st]=c; did.append("+"+st)
                except Exception as e: did.append("x"+st)
            if step==R.randint(2,6):
                for o in ("go to the boat","out oars","give way"): w.submit(o)
                did.append("boat")
            n=R.choice([0,0,60,120,61])
            for _ in range(n+ (60-w.clock.tick%60 if n==60 else 0)):
                g.driver.tick(1)
                if w.clock.tick%60==1:
                    for c in C.values():
                        try:
                            if c.turns(wait=0).get("floor")=="model": c.reply(Reply("",(ToolCall("stand_by",{"until":"1 minute"}),)))
                        except Exception: pass
        for _ in range(200):
            g.driver.tick(1)
            if w.clock.tick%60==1:
                for c in C.values():
                    try:
                        if c.turns(wait=0).get("floor")=="model": c.reply(Reply("",(ToolCall("stand_by",{"until":"1 minute"}),)))
                    except Exception: pass
        d=json.loads(json.dumps(w.save())); (F/f"{s}.json").write_text(json.dumps([d,ROWS(w)])); rec=d.get("agents") or []
        r=[cmpr(ROWS(replay.replay(json.loads(json.dumps(d)),ship_factory,road=q)),ROWS(w)) for q in (replay.BY_TRANSCRIPT,replay.BY_ACTS)]; print(s,r,did if r!=["ALL","ALL"] else "",[(x["station"]["name"][:7],x.get("stationed_tick"),x.get("stationed_seq")) for x in rec],flush=True)
else:
    for p in sorted(F.glob("*.json"),key=lambda p:int(p.stem)):
        d,rows=json.loads(p.read_text()); r=[cmpr(ROWS(replay.replay(json.loads(json.dumps(d)),ship_factory,road=q)),rows) for q in (replay.BY_TRANSCRIPT,replay.BY_ACTS)]; print(p.stem,r,flush=True)
```

## 414: the doors, and the older save

```python
# 414. doors | race | make F | open F
import sys; T,MODE=sys.argv[1:3]; sys.path[:0]=[T,T+"/tests"]
import json,pathlib,tempfile,shutil,re
from test_mcp_server import Game
from test_kept_seat import read_whole
from freesail.agents import consent,director as D,mcp_server as M
from freesail.agents.remote import GameClient,Reply
from freesail.agents.model import ToolCall
from freesail.agents.seat import seat_player
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import seats as SS
from freesail.world.orders import director_seats
W,V="made-up-model-of-the-watch-8","made-up-the-second-7"; OOW="officer of the watch"
def gm(w=None,ms=(W,V)):
    t=pathlib.Path(tempfile.mkdtemp()); g=Game(t,w)
    for m in ms: consent.Record(m,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent")
    g.world.consent_records_dir=str(t/"consent"); return g,g.world
def asks(g,st,door,m=W,ship=""):
    c=GameClient("http://localhost:8000",st,http=g.http,ship=ship)
    try: a=c.station(m,door); return c,a.get("phase")+" | "+str(a.get("words"))[-110:]
    except Exception as e: return None,"REFUSED "+str(e)[:200]
def both(w): p=w.player_seat; h=w.agents.get(OOW); return dict(player=p and (p.station.name,not p.agent.released),model=h and (h.model_name,"released" if h.agent.released else "HELD",h.agent.samples,str(h.agent.released_reason)[:90]))
def bare(w): d=json.loads(json.dumps(w.save(),default=str)); d.pop("sail_salt",None); return d
def roads(w):
    d=json.loads(json.dumps(w.save())); o=[]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try: c=replay.replay(json.loads(json.dumps(d)),ship_factory,road=r); o.append((c.log.digest()==w.log.digest(),both(c)==both(w)))
        except Exception as e: o.append(repr(e)[:160])
    return o
if MODE=="doors":
    for door in ("mcp","api","runner"):
        for known in (1,0):
            g,w=gm(ms=(W,V) if known else ()); seat_player(w,"officer",door="browser"); g.driver.tick(60); a=bare(w); rec=sorted(p.name for p in (g.tmp/"consent").glob("*")) if (g.tmp/"consent").exists() else []
            if door=="mcp":
                b=M.Bridge(GameClient("http://localhost:8000","officer",http=g.http),W,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); r=b.serve("state",{}).replace("\n"," ")[:420]; r2=b.serve("stand_by",{"until":"eight bells"}).replace("\n"," ")[:200]; r=r+" || then: "+r2
            else: _,r=asks(g,"officer",door)
            rec2=sorted(p.name for p in (g.tmp/"consent").glob("*")) if (g.tmp/"consent").exists() else []
            print(door,"on record" if known else "no record","|",r,"\n    the save unchanged",bare(w)==a,"records unchanged",rec==rec2,"desk seats",len(g.driver.desk.seats),both(w))
            c,r=asks(g,"lookout",door); print("    asks again, the lookout:",r[:140]); c,r=asks(g,"captain",door,V); print("    another, the captain:",r[:140]); g.driver.tick(300); print("    roads",roads(w),flush=True)
    g,w=gm(); w.scenario.director={"models":[W],"seats":2,"seats_in_voyage":4}; D.set_brief(w,"quiet-passage",source="t"); seat_player(w,"officer",door="browser")
    with g.driver.lock: e=w.world_order(f"seat: {W} as officer for 5 samples","the director")
    print("a director's seat there:",e.data.get("result"),e.text[:230])
    for st in (OOW,"lookout"):
        try: print("the harbour's session",st,"taken",bool(g.driver.desk.reserve_harbour_mcp(st,"",W)))
        except Exception as e: print("the harbour's session",st,"REFUSED",e)
elif MODE=="race":
    for door in ("api","mcp"):
        g,w=gm(ms=()); c,r=asks(g,"officer",door); print(door,"asked, no record:",r[:160]); 
        try: seat_player(w,"officer",door="browser"); print("   the player sits down meanwhile:",both(w))
        except Exception as e: print("   the player REFUSED",str(e)[:200]); continue
        n=0
        try:
            for txt in ["Yes."]+["I would say so."]*9:
                a=c.reply(Reply(txt,())) if door=="api" else c.reply(Reply(txt,())); n+=1; 
                if a.get("phase")=="station" or a.get("released"): break
            print("   after",n,"answers:",a.get("phase"),"|",str(a.get("words"))[-200:].replace("\n"," "))
        except Exception as e: print("   after",n,"answers REFUSED",str(e)[:250])
        print("  ",both(w),"records",[p.name for p in (g.tmp/"consent").glob("*")],flush=True)
    # a model already passed whose drill is asked anew; and a model seated, released, the player sits, its door comes back
    g,w=gm(); c,r=asks(g,"officer","api"); c.release("its session ended"); seat_player(w,"officer",door="browser"); print("released, the player sits, its door comes again:",asks(g,"officer","api")[1][:160],both(w))
elif MODE=="make":
    F=pathlib.Path(sys.argv[3]); F.mkdir(parents=True,exist_ok=True)
    for n in ("held","ordering"):
        g,w=gm(); seat_player(w,"officer",door="browser"); g.driver.tick(60); c,r=asks(g,"officer","api"); print(n,r[:120],both(w))
        for _ in range(6):
            g.driver.tick(150)
            try:
                if c.turns(wait=0).get("floor")=="model": c.reply(Reply("",(ToolCall("submit_order",{"text":"sound the well"}),) if n=="ordering" else (ToolCall("stand_by",{"until":"a glass"}),)))
            except Exception as e: print("  ",str(e)[:100])
        replay.save_to_file(w,F/(n+".json")); (F/(n+".txt")).write_text(json.dumps([[(e.tick,e.kind,e.text) for e in w.log.all()],both(w)])); print("  ",both(w),roads(w),flush=True)
else:
    for p in sorted(pathlib.Path(sys.argv[3]).glob("*.json")):
        was=json.loads(p.with_suffix(".txt").read_text())
        for how in ("checkpoint","journal"):
            t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(p,t/"a.json"); how=="checkpoint" and shutil.copy(p.with_suffix(".checkpoint"),t/"a.checkpoint")
            w,r=replay.load_report(t/"a.json",ship_factory,replay_anyway=True); L=json.loads(json.dumps([(e.tick,e.kind,e.text) for e in w.log.all()])); print("==",p.stem,r.how,r.road,"log as played",L==was[0],both(w),[x[:200] for x in r.words if "held" in x or "player" in x])
            g,w=gm(w); g.driver.tick(300); print("   5 min on",both(w))
            for door in ("api","mcp"): print("   its door",door,":",asks(g,"officer",door)[1][:200])
            print("   it asks for the lookout:",asks(g,"lookout","api")[1][:130]); g.driver.tick(4000); print("   an hour on",both(w),[(e.tick,e.kind,e.text[:120]) for e in w.log.all() if e.tick>1000 and e.kind.startswith("agent") and "officer" in e.text][-3:])
            e=g.driver.submit("stand down the officer"); print("   'stand down the officer':",getattr(e,"text",e) if not isinstance(e,str) else e, both(w)); 
            print("   its door after that:",asks(g,"officer","api")[1][:170],both(w)); g.driver.tick(200); print("   roads",roads(w),flush=True)
```
