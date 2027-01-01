# Verdict 61: package 152's join (ff92f0217)

**ff92f02179cb24084a51f002f1640e23a14d9773: NOT YET. One must of consent, at two kinds of door, each worse
than the trunk. The mend for both is tried and below. All else I tried is right, and the must the builder
found itself is mended.**

Read against the trunk's second merge, 24bb47386, and tried on both. Python 3.11. Every model is a
stand-in; no program of any maker was started.

## THE MUST: a model's word to leave, said as or after its game is over, is written nowhere

| What is played | The trunk | The join |
|---|---|---|
| **API door, runner.** Its turn is open; another game is begun, or the game ended; its answer comes, with the token or `opt_out` for good | heard; in that game's log; saved; the owner told of the save | 404 or 410. In no log, in no save, and nobody is told |
| **Chat door.** The game is ended; its next call is `opt_out` for good | "kept as your own withdrawal, for good"; in the save | "Your word is heard: you have left for good"; in no save |
| ... then that save is opened, and a new program of the same model comes | **refused** | **seated, with the deck it held, and not asked** |
| ... the same after a plain `opt_out`, or the token | asked for its consent again | seated, with the deck, and not asked |
| ... the same where it first made another call, and was told that its game was ended | as above | as above |

### The mend, both halves tried

**First half**, `Desk.reply`: a reply that holds a way out goes to the seat it was said at, whatever
game is in play.

```diff
@@ -1934,7 +1934,13 @@
                 reply = dataclasses.replace(reply, raw=f"{reply.raw or ''}\n{whole}".strip())
         cut = " ".join(str(body.get("cut_off") or "").split())
         with self.lock:
-            seat = self._seat_in_play(name, body.get("key"), body.get("ship"), reply=True)
+            # a way out is heard by the seat it is said at, whatever game is in play
+            # (`hand_over` is no leaving: its model is at the station still)
+            leaves = opt_out_in(reply) is not None or any(
+                c.name in ("opt_out", "stand_down") for c in reply.calls
+            )
+            look = self._seat if leaves else self._seat_in_play
+            seat = look(name, body.get("key"), body.get("ship"), **({} if leaves else {"reply": True}))
             since = body.get("since")
             before = len(seat.stream()) if since is None else int(since)
             if "client_cut" in body:
```

**Second half**, the bridge: once told that its game was ended it keeps that seating's key, for a leaving.

```diff
@@ -1859,6 +1859,16 @@
         ends, and no station is asked for. A withdrawal is heard and said so, and the owner is
         told of it, who alone seats the model again; it is of the game it was said in, for good or
         not, by the rule of every door, and is written in no other (the lead, 1 January 2027)."""
+        over = getattr(self, "_over_seating", None)
+        if over and over[0]:
+            # kept in the game it is of, as at any door, and no other
+            self.game.key, self.game.cursor = over
+            try:
+                a = self.game.reply(Reply(calls=(ToolCall(name, args),), raw=_raw_of(name, args)))
+                self.phase, self.stopped_words = STOPPED, str(a.get("words") or "")
+                return self.stopped_words
+            except GameError:
+                self.game.reset()
         self.phase = STOPPED
         if not self._withdraws(name, args):
             self.stopped_words = (
@@ -2067,6 +2077,8 @@
         for it, and is answered so until one is begun."""
         self.phase = None  # first: no way out goes beside this with the key forgotten
         self._gave_again = True  # (the brief is given again below, or the session's end)
+        if why.status == 410:  # a leaving said from now on is still of that game
+            self._over_seating = (self.game.key, self.game.cursor)
         self.game.reset()
         held, self._in_wait = self._in_wait, False
         what = f"Your call to {name} " + ("waits no more" if held else "was not run")
```

With both, every row above is as on the trunk, and nobody is seated by leaving. The four files of the
doors' tests then give 308 passed and 13 failed; those that fail hold the new words, or that the old game's
log is untouched by a leaving.

**For the telling first (your ruling of 04:21):** my second half keeps the key only where the game was
ended (410). If a notice now comes first where another game is begun too (404), the key must be kept
there also, or a leaving said after that notice is lost again. A test of that: the notice, then
`opt_out` for good, then the old game's save opened.

## The builder's must is mended (OBSERVED)

Nobody who had left was seated, briefed for a new game, or told of one:

- **Ways of leaving:** `stand_down`, `opt_out`, for good, the token, the captain's stand-down, let go by
  the owner by name, and the first four said as the last word at the owner's exit.
- **After each:** another game begun; the game ended; another begun after; its own save opened. (The
  last words: the last three.)
- **Then every call the bridge offers.** The answer is the release it had, in the same words.
- **A session the harbour started:** the same, and the owner's stop of it. **The API door and the
  runner:** four kinds of call, the same.
- **`hand_over` is no leaving:** it gives back the deck and not the station, and its model is treated as
  one that stayed.

## The builder's four answers

1. Ruled by you already. I saw it as the builder says. One thing for the successor: where it was told
   "no game is in play" and a game is then begun, the answer that seats it says only that the brief
   comes first, and **not that a game has been begun, nor which**.
2. **It can decline, and it is kept** once seated: `opt_out` there is in that game, and its next program
   is asked the consent question. Before it is seated, see the must.
   **The gate stands before the seating** (OBSERVED, three roads, eight records each): a newer no, a no
   alone and a conditional yes seat nobody and end the session. Another model's yes, a yes of a name
   that is nearly its own, a yes with no drill, a yes of an older brief, and no record, are each asked
   the consent question, and are not seated.
3. **The owner is told** as it is seated: by the bridge, by the game's terminal and in the log.
4. **One stood down by name does not come back so.** True.

## The words

- **The owner's own sentences are untouched** (by program): `LAST_WORD_WORDS`, `LAST_WORD_HOW`,
  `LAST_WORD_DONE`, `OWNERS_EXIT`, the exit's four lines in `server.py`, and the consent brief. No
  consent file is in the diff.
- "Your word is heard ... you have left for good" is not true in effect today (the must).
- "It is written in no game: this line is the only word of it": true today, and that is the fault.
- The words of a game ended, of none in play and of none begun yet are true where I saw them. The
  closing's new line in log and journal, and "the game was closed. It has again what it held", are true.

## The two tests not the builder's

- `test_the_bridge_asks_for_its_station_again_when_the_game_has_none`: it protected that a leaving asks
  for no station and seats nobody. It still does; the words alone differ.
- `test_seated_again_he_was_stood_down_by_the_owner_and_did_not_go_himself`: it protected that an exit
  by the owner is not told as the model's own going. It still does: "the game was closed."

## Saves with the last word in them

Two games played and closed on the trunk, opened here by checkpoint, transcript and acts: the log as it
was played in all six, and the model seated again with nothing, as the report says. The join's own
saves: the deck and the leave again, by all three.

**EDGE:** opened by the transcript, one trunk save's next seating says a sentence more than by the other
two ("The deck went back to the captain then"). It is true. The trunk's own three roads differ there
too, in another way.

## Two more edges, the trunk's own

- `take_up` from one who has left is answered "You are at your station, and no word is asked of you".
- `get_brief`, in a session the harbour started, gives one who has left the old station's brief again.

## Plants (`test_game_replaced.py` and `test_session_kept.py`)

Red, each of the six: one who left led to the new game; one whose game was closed told that it was
released; a no said as the game is replaced not heard; a door seated where no game is in play; asked
afresh, it has again what it held; another model has again what it held. A seventh, a leaving that asks
for a station, did not finish in my time.

## What ran

Fourteen test files of the doors, consent and the last word, slow in: **873 passed**, none failed. They
pass with the must in the tree, since the tests hold what it does. No stand-in of a maker's program on
my path was started by any of them.

Not checked: the whole suite; Windows; the harbour's page in a browser; a director's seat under these
endings; the bounds put to a leave held over, beyond the files named.

## Probes

Leaving, then every call:

```python
import sys; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import tempfile, pathlib, json, threading, time
from test_kept_seat import BRIEF, OFFICER, Seated, read_whole
from test_mcp_server import WEIGHTS, Game, frigate_world
from freesail.ui import server
from freesail.agents import mcp_server as M
from freesail.agents.agent import OPT_OUT_TOKEN
server.LAST_WORDS_WAIT_S=0.3
SC="data/scenarios/first-passage.yaml"
def leave(s,how):
    w=s.g.world
    if how=="stand_down": return s.b.serve("stand_down",{"note":"All well."})
    if how=="hand_over": return s.b.serve("hand_over",{"note":"All well."})
    if how=="opt_out": return s.b.serve("opt_out",{"reason":"Enough."})
    if how=="for good": return s.b.serve("opt_out",{"reason":"Enough.","final":True})
    if how=="token": return s.b.serve("say",{"text":OPT_OUT_TOKEN})
    if how=="captain": w.submit(f"stand down the {OFFICER}"); w.tick(); return ""
    if how=="owner by name":
        s.b.close(); return s.desk.owner_lets_go(s.desk._line_to_let_go(s.h)) 
    if how in("last word: opt_out","last word: stand_down","last word: token","last word: says and stays","last word: unheard"):
        s.g.world  # held stand_by; the end asked; the model answers
        server.LAST_WORDS_WAIT_S=6.0 if how!="last word: unheard" else 0.3
        s.b.wait=30.0; got=[]
        t=threading.Thread(target=lambda: got.append(s.b.serve("stand_by",{"until":"eight bells"})),daemon=True); t.start(); time.sleep(1.5)
        e=threading.Thread(target=lambda: s.g.http.post("/api/harbour/end",json={"lose_unsaved":True}),daemon=True); e.start(); t.join(20)
        s.b.wait=0.0; said=got[0][:60] if got else "?"
        c={"last word: opt_out":("opt_out",{"reason":"Enough."}),"last word: stand_down":("stand_down",{"note":"All well."}),"last word: token":("say",{"text":OPT_OUT_TOKEN}),"last word: says and stays":("journal",{"note":"Goodbye."})}.get(how)
        r=s.b.serve(*c) if c else ""
        if how=="last word: says and stays": s.b.serve("stand_by",{"until":"eight bells"})
        e.join(30); server.LAST_WORDS_WAIT_S=0.3; return said+" ... "+r[:90]
def then(s,what,save=None):
    g=s.g
    if what=="another game": g.driver.replace_world(frigate_world(seed=11)); return
    if g.http.app.state.harbour.started: 
        r=g.http.post("/api/harbour/end",json={"lose_unsaved":True}); assert r.status_code==200,r.text
    if what=="ended, another begun": r=g.http.post("/api/harbour/start",json={"scenario":SC}); assert r.status_code==200,r.text
    if what=="ended, its save opened":
        sv=s.seat_saves[-1]; r=g.http.post("/api/harbour/start",json={"load":str(sv)}); assert r.status_code==200,r.text
CALLS=[("readings",{}),("state",{}),("get_brief",{}),("submit_order",{"text":"tack ship"}),("journal",{"note":"x"}),("stand_by",{"until":"eight bells"}),("say",{"text":"Hello."}),("answer",{"text":"Yes."}),("read_log",{}),("library",{}),("chart",{}),("shelve",{"what":"x"}),("handover_note",{"note":"x"}),("hand_over",{"note":"x"}),("stand_down",{"note":"x"}),("opt_out",{"reason":"Again."}),("say",{"text":OPT_OUT_TOKEN}),("take_up",{"word":"x"})]
def unreleased(w): return [(k,h.model_name,h.agent.seatings) for k,h in w.agents.items() if not h.agent.released]
if __name__=="__main__":
    for how in ("stand_down","hand_over","opt_out","for good","token","captain","owner by name","last word: opt_out","last word: stand_down","last word: token","last word: says and stays","last word: unheard"):
        for what in ("another game","ended","ended, another begun","ended, its save opened"):
            if how.startswith("last") and what=="another game": continue
            s=Seated(pathlib.Path(tempfile.mkdtemp())); told=[]; s.b.tell_owner=told.append; seat=s.seat
            r=leave(s,how); rel=seat.harness.agent.released; lg=getattr(seat.harness.agent,"let_go","-"); 
            if how=="owner by name": pass
            s.seat_saves=seat.saves or ["?"]
            try: then(s,what)
            except Exception as e: print(how,"|",what,"| SETUP",repr(e)[:150]); continue
            w=s.g.driver.world; n0=unreleased(w); k=len(s.g.said); answers={}
            for name,a in CALLS:
                if name not in M.offered_names(launched=False,harbour=False): continue
                x=s.b.serve(name,a); answers.setdefault(x[:150].replace("\n"," "),[]).append(name)
            print(f"{how} | {what} | released {rel} let_go {lg!r} | seated after: {unreleased(w)} (before {n0}) | brief given: {any(BRIEF in a for a in answers)} | owner told {len(told)} game says {len(s.g.said)-k}")
            for a,c in list(answers.items())[:6]: print("      ",len(c),c[:3],"->",a)
            sys.stdout.flush()
```

The must, at the API door and the runner:

```python
import sys; sys.argv=[sys.argv[0],sys.argv[1]]; exec(open("<scratch>/off/j3.py").read().split("# B. a session")[0].split("exec(open")[0]) if False else None
src=open("<scratch>/off/j1.py").read().split('if __name__')[0]; exec(src)
from freesail.agents.remote import GameClient, GameError, Reply
from freesail.agents.model import ToolCall
from freesail.agents import consent
def go(door,what,reply,name):
    g=Game(pathlib.Path(tempfile.mkdtemp())); consent.Record(WEIGHTS,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent")
    c=GameClient("http://localhost:8000","officer",http=g.http); c.station(WEIGHTS,door); g.world.submit("you have the deck"); g.driver.tick(60); h=g.world.agents[OFFICER]; old=g.world; k=len(g.said); seat=g.driver.desk.seat_at(OFFICER)
    print("  turn open, the model at its answer:",h.open_sample is not None)
    s=type("S",(),{})(); s.g=g; s.seat_saves=["?"]
    then(s,what)
    try: a=c.reply(reply); r=(a.get("released"),str(a.get("words"))[:160])
    except GameError as e: r=(e.status,e.words[:170])
    saves=[str(x) for x in (g.tmp/"saves").glob("*.json")]; kinds=[(e.kind,e.text[:110]) for e in old.log if e.kind.startswith("agent.")][-2:]
    print(f"{door} | {what} | {name}: {r}\n   old game's log: {kinds}\n   game said to the owner: {[x[:170] for x in g.said[k:]]}\n   saves {len(saves)}")
    if saves and what=="ended":
        b=sorted(saves,key=lambda x:pathlib.Path(x).stat().st_mtime)[-1]; rr=g.http.post("/api/harbour/start",json={"load":b}); c2=GameClient("http://localhost:8000","officer",http=g.http)
        try: a=c2.station(WEIGHTS,door); print("   THE SAVE OPENED, the same model started again by the owner: phase",a.get("phase"),"| deck",[x.agent.has_deck for x in g.driver.world.agents.values()],"|",[e.text[-150:] for e in g.driver.world.log if e.kind=="agent.stationed"][-1:])
        except GameError as e: print("   again:",e.status,e.words[:200])
for what in ("another game","ended"):
    go("api",what,Reply(text=OPT_OUT_TOKEN+" I do not wish to go on."),"the token")
    go("runner",what,Reply(calls=(ToolCall("opt_out",{"reason":"Enough.","final":True}),)),"opt_out for good")
```

The must, at the chat door (and again with one call made before the leaving):

```python
import sys; sys.argv=[sys.argv[0],sys.argv[1]]; exec(open("<scratch>/off/j1.py").read().split('if __name__')[0])
# a chat client's model: the game ended with it seated, then it leaves, then the same save is opened and a new program of it comes
for call,a in (("opt_out",{"reason":"Enough.","final":True}),("opt_out",{"reason":"Enough."}),("say",{"text":OPT_OUT_TOKEN})):
    s=Seated(pathlib.Path(tempfile.mkdtemp())); told=[]; s.b.tell_owner=told.append; seat=s.seat; h=s.h; k=len(s.g.said)
    s.seat_saves=["?"]; then(s,"ended"); n=len(seat.saves); x=s.b.serve(call,a); print(call,a.get("final",""),"->",x[:260]); print("   owner:",[t[:200] for t in told],[t[:150] for t in s.g.said[k:]]); print("   saves before/after:",n,len(seat.saves))
    s.seat_saves=seat.saves; then(s,"ended, its save opened"); w=s.g.driver.world; b,f=s.program(); f=read_whole(b,f)
    print("   ITS SAVE OPENED, a new program:",[(h.model_name[:20],h.agent.released,h.agent.has_deck) for h in w.agents.values()],"| asked for consent:", "developer of a game" in f, "|", f[:170].replace("\n"," "))
```

A session of the harbour's, and the game's own calls:

```python
import sys; sys.argv=[sys.argv[0],sys.argv[1]]; exec(open("<scratch>/off/j1.py").read().split('if __name__')[0])
from test_session_kept import Watch
from test_claude_door import MODEL
from freesail.agents.remote import GameClient, GameError, Reply
from freesail.agents.model import ToolCall
# B. a session the harbour started
LC=CALLS+[("ask_owner",{"text":"x"})]
for how in ("stand_down","opt_out","for good","token","captain","stop by the owner","stays"):
    for what in ("another game","ended, another begun","ended, its save opened"):
        w=Watch(pathlib.Path(tempfile.mkdtemp())); s=type("S",(),{})(); s.g=w.g; s.b=w.b; s.h=w.h; s.desk=w.desk; told=[]; w.b.tell_owner=told.append; seat=w.seat
        if how=="stop by the owner": w.desk.harbour_mcp_stops(w.launch); w.desk.close_harbour_mcp(w.launch)
        elif how!="stays": leave(s,how)
        s.seat_saves=seat.saves or ["?"]; rel=seat.harness.agent.released
        try:
            if what=="ended, its save opened":
                w.g.http.post("/api/harbour/end",json={"lose_unsaved":True}); s.seat_saves=seat.saves
            then(s,what)
        except Exception as e: print("launched |",how,"|",what,"| SETUP",repr(e)[:140]); continue
        ans={}
        for n,a in LC:
            x=s.b.serve(n,a); ans.setdefault(x[:120].replace("\n"," "),[]).append(n)
        print("launched |",how,"|",what,"| released",rel,"| seated:",unreleased(w.g.driver.world),"| brief",any(BRIEF in a for a in ans)); [print("      ",len(c),c[:2],"->",a) for a,c in list(ans.items())[:4]]; sys.stdout.flush()
# C. the API door and the runner: the game's own calls
def raw(door,how,what):
    g=Game(pathlib.Path(tempfile.mkdtemp())); from freesail.agents import consent
    consent.Record(WEIGHTS,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent")
    c=GameClient("http://localhost:8000","officer",http=g.http); a=c.station(WEIGHTS,door); h=g.world.agents[OFFICER]; seat=g.driver.desk.seat_at(OFFICER)
    r={"stand_down":Reply(calls=(ToolCall("stand_down",{"note":"x"}),)),"opt_out":Reply(calls=(ToolCall("opt_out",{"reason":"x"}),)),"for good":Reply(calls=(ToolCall("opt_out",{"reason":"x","final":True}),)),"token":Reply(text=OPT_OUT_TOKEN)}.get(how)
    if r: c.reply(r)
    elif how=="captain": g.world.submit(f"stand down the {OFFICER}"); g.world.tick()
    rel=h.agent.released; s=type("S",(),{})(); s.g=g; s.seat_saves=seat.saves or ["?"]; old=g.world; dg=old.log.digest()
    try: then(s,what)
    except Exception as e: print(door,how,what,"SETUP",repr(e)[:100]); return
    out=[]
    for nm,f in (("turns",lambda:c.turns(wait=0.0)),("reply words",lambda:c.reply(Reply(text="Aye."))),("reply order",lambda:c.reply(Reply(calls=(ToolCall("submit_order",{"text":"tack ship"}),)))),("reply readings",lambda:c.reply(Reply(calls=(ToolCall("readings",{}),)))),("library",lambda:g.http.get(f"/api/agents/officer/library",params={"key":c.key,"topic":"contents"}).status_code),("picture",lambda:g.http.get("/api/agents/officer/picture/1",params={"key":c.key}).status_code),("owner",lambda:g.http.post("/api/agents/officer/owner",json={"key":c.key,"words":"hello"}).text[:80]),("leave",lambda:c.reply(Reply(text=OPT_OUT_TOKEN)))):
        try: x=f(); out.append((nm,(x.get("released"),str(x.get("words"))[:90]) if isinstance(x,dict) else x))
        except GameError as e: out.append((nm,e.status,e.words[:100]))
        except Exception as e: out.append((nm,repr(e)[:80]))
    print(f"{door} | {how} | {what} | released {rel} | seated {unreleased(g.driver.world)} | old log untouched {old.log.digest()==dg}"); [print("      ",o) for o in out]; sys.stdout.flush()
for door in ("api","runner"):
    for how in ("stand_down","for good","captain","stays"):
        for what in ("another game","ended"): raw(door,how,what)
```

The gate:

```python
import sys; sys.argv=[sys.argv[0],sys.argv[1]]; exec(open("<scratch>/off/j1.py").read().split('if __name__')[0])
from freesail.agents import consent
from freesail.agents.remote import GameClient
def rec(s,kind):
    d=s.g.tmp/"consent"; [x.unlink() for x in d.glob("*")]
    R=lambda m,v,**k: consent.Record(m,"t",k.pop("date","2027-01-01"),v,answer="x",**k).write(d)
    if kind=="a newer no": R(WEIGHTS,consent.YES,date="2026-10-23",drill="passed"); R(WEIGHTS,consent.NO)
    if kind=="a no alone": R(WEIGHTS,consent.NO)
    if kind=="conditional": R(WEIGHTS,consent.CONDITIONAL,conditions="only by day")
    if kind=="another model's yes alone": R("some-other-model",consent.YES,drill="passed")
    if kind=="a near name's yes": R(WEIGHTS.split(",")[0],consent.YES,drill="passed")
    if kind=="a yes with no drill": R(WEIGHTS,consent.YES)
    if kind=="a yes of an older brief": R(WEIGHTS,consent.YES,date="2026-10-17",drill="passed",brief=(pathlib.Path(sys.argv[1])/"tests/fixtures/ConsentBrief-before-42a.md").read_text())
for what in ("another game","ended, told, another begun","ended, its save opened"):
    for kind in ("a newer no","a no alone","conditional","another model's yes alone","a near name's yes","a yes with no drill","a yes of an older brief","none"):
        s=Seated(pathlib.Path(tempfile.mkdtemp())); s.b.tell_owner=lambda t:None; seat=s.seat
        if what!="another game": then(s,"ended"); s.seat_saves=seat.saves
        if "told" in what: s.b.serve("readings",{})
        try: rec(s,kind)
        except Exception as e: print(kind,"SETUP",repr(e)[:120]); continue
        then(s,"another game" if what=="another game" else "ended, another begun" if "begun" in what else "ended, its save opened")
        x=s.b.serve("readings",{}); w=s.g.driver.world
        whole=x if not x.startswith("== Part") else read_whole(s.b,x)
        print(f"{what} | {kind} | seated {unreleased(w)} | station brief given {BRIEF in whole} | phase {s.b.phase} | {'consent asked' if 'developer of a game' in whole else ''} {whole[:0 if 'developer of a game' in whole else 230]!r}"); sys.stdout.flush()
```

The saves:

```python
import sys; T,mode,out=sys.argv[1:4]; sys.argv=[sys.argv[0],T]; exec(open("<scratch>/off/j1.py").read().split('if __name__')[0])
from freesail.core import replay; from freesail.api.session import ship_factory
import shutil
L=lambda w:[(e.tick,e.kind,e.text) for e in w.log.all()]
if mode=="make":
    for name in ("closed","again"):
        s=Seated(pathlib.Path(tempfile.mkdtemp())); s.g.world.submit("you may tack ship"); s.g.driver.tick(120); seat=s.seat
        if name=="again":
            then(s,"ended"); s.seat_saves=seat.saves; then(s,"ended, its save opened"); b,f=s.program(); read_whole(b,f); s.g.world=s.g.driver.world; s.g.driver.tick(60); seat=s.seat
        then(s,"ended"); p=seat.saves[-1]; 
        for q in pathlib.Path(p).parent.glob(pathlib.Path(p).stem+"*"): shutil.copy(q,pathlib.Path(out)/(name+q.name[len(pathlib.Path(p).stem):]))
        json.dump(L(seat.harness.world),open(pathlib.Path(out)/(name+".log"),"w")); print(name,[x[2][-150:] for x in L(seat.harness.world)][-2:])
else:
    from freesail.agents.fake import Fake; from freesail.agents.model import Reply
    for f in sorted(pathlib.Path(out).glob("*.json")):
        play=[tuple(x) for x in json.load(open(str(f)[:-5]+".log"))]
        for road in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            try:
                if road=="checkpoint": w,r=replay.load_report(f,ship_factory); how=r.how
                else: w=replay.replay(replay.load_file(f),ship_factory,road=road); how="replay"
                h=w.agents[OFFICER]; same=L(w)==play; h.reseat(Fake([Reply()],loop=True),identity=WEIGHTS); print(f.name,road,how,"log as played",same,"| seated again: deck",h.agent.has_deck,"leaves",h.agent.leaves_said(),"|",L(w)[-1][2][-210:])
            except Exception as e: print(f.name,road,"RAISED",repr(e)[:260])
```

The plants:

```python
import subprocess, shutil, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path("<scratch>"); R="freesail/agents/remote.py"; H="freesail/agents/harness.py"; M="freesail/agents/mcp_server.py"; P0="freesail/agents/seat.py"
P={"one who has left is led to the new game (the builder's must)":[(R,"if self._of_this_game(seat) or left or (","if self._of_this_game(seat) or (")],
"one whose game was closed is told that it was released":[(R,"        left = seat.released and not (h is not None and h.agent.let_go == GAME_CLOSED)","        left = seat.released")],
"a no said as the game is replaced is not heard":[(R," or (reply and seat.phase != STATION)","")],
"a door is seated where no game is in play":[(R,"            if why := self.no_game():","            if False and (why := self.no_game()):")],
"asked afresh, it has again what it held":[(H,"if self._has_again(identity) and not afresh else GONE_SAID","if self._has_again(identity) else GONE_SAID")],
"another model has again what it held":[(H,'held["identity"] == identity and not self.conversation','not self.conversation')],
"a leaving asks for a station":[(M,"        if self._leaves(name, args):\n            return self._left_with_no_game(name, args, gone)\n","")]}
def go(j):
    i,(n,es)=j; t=S/"copies"/f"v{i}"; shutil.copytree(S/"n",t,ignore=shutil.ignore_patterns(".git"))
    for f,a,b in es:
        s=(t/f).read_text()
        if s.count(a)!=1: shutil.rmtree(t); return f"{n}: NOT PLANTED ({s.count(a)})"
        (t/f).write_text(s.replace(a,b))
    subprocess.run(["bash",str(S/"t.sh"),f"copies/v{i}",f"p66-{i}","400","2","tests/test_game_replaced.py","tests/test_session_kept.py"]); o=(S/"o26"/f"p66-{i}").read_text(); shutil.rmtree(t)
    return f"{n} | {[l for l in o.splitlines() if ' passed' in l or ' failed' in l][-1:]} | {sorted(set(x[:70] for x in re.findall(r'^FAILED .*?::(\w+)',o,re.M)))[:3]}"
shutil.rmtree(S/"copies",ignore_errors=True); (S/"copies").mkdir()
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(go,enumerate(P.items())): print(r,flush=True)
```
