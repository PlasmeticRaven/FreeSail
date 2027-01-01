# Verdict 86: package 148's `261b5c7b2` on the delta above `3b2c8e786` (651, 652's one part, 658)

**PASS.** No must. The must of Verdict 82 is closed by both its ways in, at every kind of door.

Read on Python 3.11 against the trunk's eighth merge beneath it (`bde2d05f9`, "before" below), and as my own join with package 152's `a8f518dcb` (504), which mends the same replay code and is sailing; the join is clean. Every model was a stand-in of mine; no command-line agent program was started. OBSERVED is what I ran; READ is what I only read.

## The seat's door comes while he is away (OBSERVED)

- **First way** (ordered aboard, he leaves, then its door comes), a budget of 2 samples: the model is seated aboard the ship, counted, and stood down at 2. The same by the bridge, the API door, the runner's door, and the desk's own road for the harbour's two command-line seats (a launch reserved and a stand-in's bridge with its key; no program started).
- **Second way** (`seat again` while he is away, then the API door): seated aboard the ship and counted on from 1 of 6, to 3 of 6 an hour later. Verdict 82's hash left it at 1 for good.
- **Still right:** the door in before he leaves (before, the two command-line seats lost their budget so); the same model's new program rejoining; the API door refused while the seat is only in the kept book.
- In every one the log, the director's log, the seat and its count are the play's by the transcript and by the acts.

## The replay's new hook, and the trunk's saves (OBSERVED)

- **Six saves of today's trunk** with a seat at another ship's captain: a budget of samples spent at a bell, one spent at another minute, one of hours on a bell; each saved during the seat and after its end. Opened here by the checkpoint, the journal, the transcript and the acts: 24 of 24 as played, every ship's log, the director's and the count. The trunk itself parts by the acts on both budgets of samples (658).
- **With 504's mend:** in the join the same three games, played there, come out as played by both roads, and four trunk saves with a struck ship's officer, an order's stand-down and two spent budgets open rightly by all roads. The two hooks give nothing twice.

## 652's emptying (OBSERVED)

- **The same model seated again loses nothing:** what lay unread is still its first notice.
- **Another model is not read it.** Before, it was the first thing that model was told.
- **Nothing else is emptied that I could find.** I gave the empty station a word of the captain's, a question and two leaves. The word goes into the station's journal and the rest are refused; none of them lay in the notices, before or now.
- **The save its builder had not made:** a second model was read "You are killed ..." on the older build, and the game saved after. It opens here by all four roads to the same log and the same record of replies, and its own next save replays. Only the sentence is gone from the turns as they are built again, by the journal and the transcript; the checkpoint has it still.

## Words

No word to a model is new, and no sentence of the owner's is touched (READ, in the diff). No consent file is in it.

## What ran

On the join, slow in, four workers: `test_seat_kept_while_he_is_away`, `test_notices_unread_at_a_release`, `test_seat_ends_on_a_bell`, `test_taken_captains_seat`, `test_unseat_replays_by_acts`, `test_directors_last_word`, `test_seat_hours_over_a_load`, `test_seat_again`, `test_kept_seat`: **221 passed**.

## Shoulds and edges

- A model whose person was killed, and who is seated there again itself, is told first "You are killed ... the station ends with him", and then goes on as the officer. That is the trunk's, and the part of 652 that waits for the owner.

## Not checked

A prize or a consort he commands; a seat ordered in the launch and the launch hoisted in (its test, run above); a real session started by the harbour; Windows; the whole suite.

## The probes

Run from the tree read, each under a time limit; the first argument is the tree. The set-up and the plays of both ways in are those of Verdict 82.

```python
# another ship's captain (make on the trunk, open here)
# seats at another ship's captain: samples that end on the minute by a bell, off it, hours on a bell; saved before and after the end
import shutil
from test_harbour import Port,PageClient
MODE,OUT=sys.argv[2],pathlib.Path(sys.argv[3]); OUT.mkdir(parents=True,exist_ok=True)
AL=lambda w:{**{i:[(e.tick,e.kind,e.text) for e in h.log.all()] for i,h in w.hulls.items()},"director":[(e.tick,e.text) for e in D.log_of(w).entries]}
if MODE=="make":
    for nm,bud,until in (("samples-bell","2 samples","a glass"),("samples-off","3 samples","a notable event"),("hours","1 hours","eight bells")):
        P=Port(pathlib.Path(tempfile.mkdtemp())); C=PageClient(P.app); C.__enter__(); C.post("/api/harbour/start",json={"scenario":"data/scenarios/encounter.yaml"}); w=P.driver.world; g=Game(pathlib.Path(tempfile.mkdtemp()),world=w); consent.Record(W,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent"); w.consent_records_dir=str(g.tmp/"consent"); w.scenario.director={"models":[W],"seats":2,"seats_in_voyage":6}; D.set_brief(w,"quiet-passage",source="the test"); g.driver.tick(1800 if nm=="hours" else 120)
        print(order(g,f"seat: {W} as captain of Two Brothers for {bud}")[0]); b=M.Bridge(GameClient("http://localhost:8000","captain",ship="Two Brothers",http=g.http),W,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); read_whole(b,b.serve("state",{})); sit=lambda:[b.serve("stand_by",{"until":until}) for _ in range(4)]; sit()
        n=0; t0=w.clock.tick
        while director_seats(w) and w.clock.tick<t0+9000:
            g.driver.tick(60); sit()
            if n==3: replay.save_to_file(w,OUT/f"{nm}-during.json"); a=AL(w)
            n+=1
        end=w.clock.tick; e0=AL(w); replay.save_to_file(w,OUT/f"{nm}-after.json"); json.dump([a,end,LOG(w,1)],open(OUT/f"{nm}-during.log","w")); json.dump([e0,end,LOG(w,1)],open(OUT/f"{nm}-after.log","w")); print(nm,"ended",end,end%60,LOG(w,1),"| own roads",[x[1:3] if isinstance(x,tuple) else x for x in roads(w)],flush=True)
else:
    for f in sorted(OUT.glob("*.json")):
        a,end,l=json.load(open(f.with_suffix(".log"))); a={k:[tuple(x) for x in v] for k,v in a.items()}; o=[]
        for road in ("checkpoint","journal",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(f,t/f.name)
            if road=="checkpoint": shutil.copy(f.with_suffix(".checkpoint"),t/(f.stem+".checkpoint"))
            try:
                w=replay.load_report(t/f.name,ship_factory)[0] if road in("checkpoint","journal") else replay.replay(replay.load_file(f),ship_factory,road=road)
                x=AL(w); bad=[k for k in a if x.get(k)!=a[k]]; o.append((road,"as played" if not bad else (bad,str(next(((p,q) for p,q in zip(a[bad[0]],x.get(bad[0],[])) if p!=q),(len(a[bad[0]]),len(x.get(bad[0],[])))))[:230]),{k:SS.used_words(w,k,v) for k,v in director_seats(w).items()}))
            except Exception as e: o.append((road,"RAISED",repr(e)[:200]))
        print(f.stem,*o,sep="\n    ",flush=True)

# the command-line seats, at the desk
for via in ("claude","codex"):
  for first in ("its session comes while he is away","its session comes, then he leaves"):
    g,w,ship=game(); w.scenario.director={"models":[W],"seats":2,"seats_in_voyage":6}; desk=g.driver.desk
    print("== via",via,"|",first,order(g,f"seat: {W} as officer for 2 samples via {via}")); 
    if not director_seats(w): continue
    key,seat=next(iter(director_seats(w).items()))
    if first.endswith("away"): away(g); g.driver.tick(60)
    try:
        kw=dict(harbour_mcp=desk.reserve_harbour_mcp("officer","",W,director_seat=key)) if via=="claude" else dict(mcp_seat=seat["number"],mcp_game=desk.mcp_game_key(w))
        b=M.Bridge(GameClient("http://localhost:8000","officer",http=g.http),W,wait=0.0,slice_s=0.05,tell_owner=lambda t:None,**kw); read_whole(b,b.serve("state",{}))
    except Exception as e: print("   REFUSED",type(e).__name__,str(e)[:260]); continue
    if not first.endswith("away"): away(g)
    print("   ",b.phase,st(w)); r=""
    for _ in range(8):
        for _ in range(4): r=b.serve("stand_by",{"until":"a notable event"})
        g.driver.tick(600)
    print("   80 minutes on",st(w),LOG(w,1),r.replace("\n"," ")[:130],"| roads",roads(w),flush=True)

# the notices, and the older save
# notices that lie in a released station: who is given them
import random,shutil
V="made-up-the-second-7"; MODE=sys.argv[2]; OUT=pathlib.Path(sys.argv[3]); OUT.mkdir(parents=True,exist_ok=True)
def gm():
    t=pathlib.Path(tempfile.mkdtemp()); g=Game(t)
    for m in (W,V): consent.Record(m,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent")
    g.world.consent_records_dir=str(t/"consent"); return g,g.world
def kill(g,w):
    h=w.agents[OFF]; p=next(p for p,x in w.needs.stationed() if x is h); s=w.ship.extra["crew"].by_id[p.sailor_id]
    with g.driver.lock: w.health.hit(s,True,random.Random(1),w.clock.tick,how="a round shot")
def samples(c,s0=0): return [(t["content"].get("stamp"),t["content"].get("notices")) for t in c.turns(since=0).get("turns",[]) if isinstance(t.get("content"),dict) and "notices" in t["content"]] if False else None
def seated(g,m,door="api"):
    c=GameClient("http://localhost:8000","officer",http=g.http); a=c.station(m,door); return c,a
def read(g,a_key):
    d=g.http.get("/api/agents/officer/turns",params={"since":0,"wait":0.0,"key":a_key}).json(); return [n[:150] for t in d.get("turns",[]) if isinstance(t.get("content"),dict) for n in (t["content"].get("notices") or [])]
from freesail.core.world import World
_w=World._second
def _s(self):
    _w(self)
    if MODE!="play" and self.is_followed and self.clock.tick==150:
        h=self.agents.get(OFF); p=next((p for p,x in self.needs.stationed() if x is h),None)
        if p is not None: self.health.hit(self.ship.extra["crew"].by_id[p.sailor_id],True,random.Random(1),150,how="a round shot")
World._second=_s
if MODE=="play":
    for how in ("killed","a word while it is empty","an order of the captain's to it while it is empty"):
        for who in (W,V):
            g,w=gm(); c,a=seated(g,W); g.driver.tick(120); h=w.agents[OFF]
            if how=="killed": kill(g,w)
            else:
                c.release("its session ended"); g.driver.tick(60)
                for o in (("tell the officer of the watch keep a sharp lookout to leeward","ask the officer of the watch how she heads") if how.startswith("a word") else ("the officer of the watch may tack ship","you may reef topsails")): print("    ",o,"->",w.submit(o).text[:130])
            lay=list(h.agent.notices); g.driver.tick(60)
            try: c2,a2=seated(g,who)
            except Exception as e: print(how,who,"REFUSED",str(e)[:150]); continue
            g.driver.tick(700); print(how,"| seated next:","the same" if who==W else "another","| lay unread:",[x[:110] for x in lay],"| read by the one seated:",read(g,a2["key"])[:5],flush=True)
elif MODE=="make":
    g,w=gm(); c,a=seated(g,W); g.driver.tick(180); c2,a2=seated(g,V); g.driver.tick(700); print("the second was read",[x[:60] for x in read(g,a2["key"])][:2]); c2.reply(Reply("",(ToolCall("stand_by",{"until":"a glass"}),))); g.driver.tick(1000); c2.turns(); c2.reply(Reply("",(ToolCall("stand_by",{"until":"a glass"}),))); g.driver.tick(300)
    replay.save_to_file(w,OUT/"stale.json"); json.dump([[(e.tick,e.kind,e.text) for e in w.log.all()],w.agents[OFF].transcript,w.state()],open(OUT/"stale.log","w"),default=str)
else:
    rows,tr,_=json.load(open(OUT/"stale.log")); rows=[tuple(x) for x in rows]
    for road in ("checkpoint","journal",replay.BY_TRANSCRIPT,replay.BY_ACTS):
        t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(OUT/"stale.json",t)
        if road=="checkpoint": shutil.copy(OUT/"stale.checkpoint",t)
        if road in("checkpoint","journal"): c,rep=replay.load_report(t/"stale.json",ship_factory); wd=[x[:130] for x in rep.words]
        else: c=replay.replay(replay.load_file(OUT/"stale.json"),ship_factory,road=road); wd=[]
        L=[(e.tick,e.kind,e.text) for e in c.log.all()]; print(road,"log as played",L==rows,"transcript the same",json.loads(json.dumps(c.agents[OFF].transcript,default=str))==tr,"| stale in its turns",any("You are killed" in json.dumps(x.content,default=str) for x in c.agents[OFF].turns),wd,flush=True); c.run(600); print("    its own save",roads(c))
```
