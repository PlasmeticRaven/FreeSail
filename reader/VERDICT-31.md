# The reader's thirty-first verdict: the kept seat (package 152, step 2 (b), 738f1b27)

Read at 738f1b27, beside the builder's join 7b0066f5, on Python 3.11.18. OBSERVED unless I say READ. Every client was a program of mine; no real client, model or command-line agent was started. No consent file is touched.

**NOT YET: two musts, four shoulds.** The first must is a model's consent. The keeping itself, the word and the ways out do as they say.

## MUST

**M1. A kept station seats a model past its own consent.** The model holds the officer's station and its door closes. Then something changes, and a new chat of the same model name calls, without the word:

| meanwhile | at the join | at 738f1b27 |
|---|---|---|
| it has left this game **for good** at the watcher's | refused: "It is not seated again in this game, at any station" | the station and its brief |
| it has opted out at the watcher's | the consent question again | the station and its brief |
| a **no** is on record since | no station offered | the station and its brief |
| the owner starts it with `--ask-again`; or the record has been taken away | the consent question | the station and its brief |

Before, a closed door released the station, and `harness_mod.seating`, `consent.decide` and `ask_again` were always met. A held seat goes to `_ask_for_the_word` and `_attach` above all three. The guide's own words on `--ask-again` (section 3) and on leaving for good are false for that half hour. *Ruled since:* the three are asked first, and the right word never outranks them.

**M2. At the desk's own door an order is run before the word.** A program that has been asked, and sends one reply with `submit_order` and then `hand_over`, has the order given: the game answered it "The jib is already furled." `_a_way_out` lets the whole reply by if any call in it is a way out. The bridge sends one call at a time, so no model meets it there. *Least mend:* run the ways out of such a reply and nothing else.

## Carried fault 416, one scene, as asked

A model sits at the officer's station; its program neither closes nor says anything. The same model name calls `opt_out` with `final` at the watcher's station and is told that it has left for good. A new program of that name calls `state` for the officer's. **It is given the officer's station and its brief** (at 738f1b27 it is asked for the word first, gives none, and is given them). The same after a plain opt-out, after a no on record since, and with `--ask-again`. **It is so on the trunk 26809f6c, at 7b0066f5 and at 738f1b27.** GRAVE.

It bears on M1's mend. A program that is **killed** tells the game nothing, so its seat is never "kept": I saw it with the real bridge program ended by SIGTERM and by SIGKILL. A mend for kept seats alone would leave every killed door on this road.

## SHOULD

**S1. The words of the letting go are wrong for the officer.** "The officer of the watch's station **of the watch** of the Amazon is let go, at your word." The line is parted at its first " of the "; part it at its last.

**S2. The guide still says the old thing in one place, and leaves out another.** `Harness.md` section 11, "Close the door": "Quit Claude Desktop, close Claude Code, …: the door releases the station". For a chat client that is no longer so. And it nowhere says that a door that is *killed* starts no half hour: that station stays held with no end, as on the trunk, and the owner's line for another ship does not reach it (READ). *Least mend:* "a chat client's is kept half an hour (section 3)", and one sentence on a killed door.

**S3. The older program's key is not tested on the road of the right word.** With `_ask_for_the_word` planted to leave the old key standing, fourteen chosen tests pass. The two older tests of a refused key now go by the road of the brief, which makes a new key again. The code is right: I saw the older program refused after the right word. *Least mend:* the same test once with the word.

**S4. M2's line has no test.** With it mended, and as it stands, the seventeen chosen tests are green.

## (a) Who is given the brief whole

| | |
|---|---|
| the right word | the station as it was; no brief; the deck, the stand-by and the seating kept; three times running with the real program |
| no word; a wrong one; another tool first; the word of another seating | the brief whole, first, and a new word |
| our watcher with the word of the watcher of another ship, and the other way | the brief whole |
| the word after the half hour; after the owner let it go | the brief whole, a new word |
| a program already asked, and the station then let go; then the word | told that the station is released, and by whom; that program is offered nothing more |
| a second program while the first lives | asked; with the word it is seated, and the first is refused from then on. The first one's closing does not touch it |
| two programs racing, one with the word and one without, 40 times | always one of the two seated; the other refused |
| the word given twice | "no word is asked of you. Nothing was done." |
| a door that does not say it can be asked | the brief whole, as before |
| another model's name | refused, and told how the station is let go |

I found no road through the bridge to a kept station without the word or the brief. At the desk's own door, M2. A session of the harbour's and a director's seat I read, and did not run.

## (b) The consent conversation

**Untouched.** No line of `docs/agents/consent/`, `docs/agents/ConsentBrief.md` or `freesail/agents/consent.py` differs from the join, nor from f35ec208, so `CONSENT_REMINDER` and `consent.TOLD[YES]` stand.

I ran the whole conversation at both commits, at the officer's and at the watcher's, and laid the two printings side by side, some 600,000 characters each: closed in the question, a second program in the question, "No.", "Yes, but only for an hour.", "Yes.", a question back, `opt_out`, the token. **Word for word the same,** records too, but for the word at the end of the station's brief after a yes. A door closed in the question ends it at once, with no record; nothing of it was kept, given a word or taken up.

## (c) A wrong try

- **One try.** Thirty wrong ones made thirty new words. The old word just after a wrong one does nothing. Being asked and not answering changes nothing.
- **No nearer and no farther.** The answer has the same shape for a guess with the first word right and for nonsense, and took 13.3 ms for both.
- **Nowhere written.** I looked for the three words of a morning (given, wrong, new) in fourteen places, at each step: the page's state, its log and its rows, the window, the terminal's lines, the journal, the transcript, the turns, a save, a checkpoint and every file. None. Nor is it in the asking itself.

## (d) The ways out

`opt_out`, `opt_out` with `final`, `stand_down`, the token in a `say` and the token in `take_up`: each as a new program's first call and again after being asked. All ten released the station at once. `hand_over` gives the deck back at once, and the word is still asked for afterwards.

## (e) The owner's letting go

The line lets a kept station go in that second, by the page, in capitals too, for six stations of our ship; another ship's, and the console's prompt, are the builder's tests, read, and passed here. The window says so (S1). While the station is held and not kept it is the order it always was. With a word more, with "please", without the ship, or inside a standing order it goes to the game. The player's own seat and a model's order in the same words: the builder's tests, read, and passed here.

## (f) The guide

Section 3 tells truly what happens at a cut, after the half hour and after a restart. It says the known gap plainly: a new chat may share the program, no word is asked there, and the owner should start it with `brief`. It is untrue where M1 and S2 say.

## (g) The six older tests

Each still protects what the table says, with one thing more given up than the table names: S3. The one it names, a quick reconnect let off the brief for being quick, is given up on the safer side, for a new chat was let off too.

Six plants: a keeping that saves nothing, any word taken for the right one, another model let in, a station never kept: caught. The old key left standing, and M2's own line: not caught.

## What ran

`tests/test_kept_seat.py` and `tests/test_mcp_server.py`, whole: 164 passed.

## Not checked

The save, the load, the replay, the clock and the pause (the journals' reader has them); Windows; a real client; a harbour session's launch at a kept station; the mend, which I read by its hash.

## The probes

```python
# ---- w1.py
# the kept seat and consent: what base and tip do when, while a station is kept, the same model has left for good elsewhere, opted out elsewhere, said no elsewhere, or the owner asks for the question again
import os,sys,pathlib,tempfile,json; sys.path.insert(0,os.environ["TREE"]); sys.path.insert(0,os.environ["TREE"]+"/tests")
from test_mcp_server import WEIGHTS,Game,frigate_world
from freesail.agents import consent,mcp_server as M,OPT_OUT_TOKEN
from freesail.agents.remote import GameClient
ID=WEIGHTS
def mk():
    t=pathlib.Path(tempfile.mkdtemp()); consent.Record(ID,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent"); return t,Game(t)
def prog(g,st,who=ID,**k): return M.Bridge(GameClient("http://localhost:8000",st,http=g.http),who,wait=0.0,slice_s=.05,tell_owner=lambda s:None,**k)
def whole(b,x):
    o=[x]
    while "and the result is not whole" in o[-1]: o.append(b.serve("state",{}))
    return "\n".join(o)
kind=lambda x:"ASKED FOR THE WORD" if "This station is held already" in x else "THE STATION's BRIEF" if "message from the harness of FreeSail" in x else "CONSENT QUESTION" if "message from the developer of a game" in x else x[:230]
def scene(lab,meanwhile,**k):
    t,g=mk(); a=prog(g,"officer"); br=whole(a,a.serve("state",{})); w=g.world
    import re; m=re.search(r"The word of this seating is: ([a-z]+ [a-z]+ \d{3})",br); word=m and m[1]
    meanwhile(t,g,a)
    b=prog(g,"officer",**k); r1=whole(b,b.serve("state",{})); print("==",lab,"\n   a new chat's first call ->",kind(r1))
    if "held already" in r1: r2=whole(b,b.serve("take_up",{})); print("   and without the word ->",kind(r2))
    h=w.agents["officer of the watch"]; print("   station",h.agent.state,"seatings",h.agent.seatings,flush=True)
def leave(t,g,how):
    c=prog(g,"watcher"); whole(c,c.serve("state",{})); c.serve(*how); c.close()
scene("nothing meanwhile",lambda t,g,a:a.close())
scene("left for good at the watcher's",lambda t,g,a:(a.close(),leave(t,g,("opt_out",{"final":True,"reason":"done"}))))
scene("opted out at the watcher's",lambda t,g,a:(a.close(),leave(t,g,("opt_out",{}))))
scene("a no is on record since",lambda t,g,a:(a.close(),consent.Record(ID,"t","2026-10-24",consent.NO,answer="No.").write(t/"consent")))
scene("the owner starts it with --ask-again",lambda t,g,a:a.close(),ask_again=True)
scene("the consent record taken away since",lambda t,g,a:(a.close(),[f.unlink() for f in (t/"consent").glob("*.md")]))
# ---- w2.py
# roads to a kept station without the word or the brief; races; other ships' words; the raw door; ways out; the harbour; leaks
import os,sys,pathlib,tempfile,json,re,threading,time,io; sys.path.insert(0,os.environ["TREE"]); sys.path.insert(0,os.environ["TREE"]+"/tests")
from w1b import *
from freesail.agents import kept
from test_kept_seat import _far,_far_bridge
W=re.compile(r"The word of this seating is: ([a-z]+ [a-z]+ \d{3})")
def seated(st="officer"):
    t,g=mk(); a=prog(g,st); br=whole(a,a.serve("state",{})); w=W.search(br)[1]
    if st=="officer": g.world.submit("you have the deck")
    a.serve("stand_by",{"until":"eight bells"}); return t,g,a,w
seat=lambda g,n="officer of the watch": g.driver.desk.seat_at(n)
def raw(g,p,body=None): r=g.http.post(p,json=body) if body is not None else g.http.get(p); return r.status_code,r.json()
def line(*a): print(*a,flush=True)
line("## 1 the first program lives while a second asks")
t,g,a,w=seated(); b=prog(g,"officer"); line("b first:",kind(b.serve("state",{}))); line("a, the old one, calls:",a.serve("state",{})[:160]); line("a's word on b:",kind(b.serve("take_up",{"word":w}))[:120]); a.close(); line("after a closes: kept",seat(g).kept_until is not None,"b still serves:",b.serve("state",{})[:60].replace("\n"," "))
line("## 2 races: two programs, right word and none, 40 rounds")
import collections; C=collections.Counter()
for i in range(40):
    t,g,a,w=seated() if i==0 else (t,g,a,w)
    if i: w=seat(g).brief_word
    seat(g).harness and [x.close() for x in ([a] if i==0 else cur)]
    p,q=prog(g,"officer"),prog(g,"officer"); out={}
    def go(x,k,word):
        r=whole(x,x.serve("state",{})); r2=whole(x,x.serve("take_up",{"word":word} if word else {})); out[k]=(kind(r),kind(r2)[:40])
    T=[threading.Thread(target=go,args=(p,"right",w)),threading.Thread(target=go,args=(q,"none",""))]; [x.start() for x in T]; [x.join() for x in T]
    live=[k for k,x in (("right",p),("none",q)) if x.game.key==seat(g).key]
    ok=out[live[0]][1] if live else "nobody"; C[(tuple(live),ok)]+=1; cur=[p,q]
line(dict(C))
line("## 3 the word of a station on another ship, of another station on ours")
td=pathlib.Path(tempfile.mkdtemp()); G,_b,h,fw=_far(td); o=GameClient; own=prog(G,"watcher",ID); br=whole(own,own.serve("state",{})); ow=W.search(br)[1]; own.close(); x=prog(G,"watcher"); x.serve("state",{}); line("our watcher with the far word:",kind(whole(x,x.serve("take_up",{"word":fw})))); y=_far_bridge(G); y.serve("state",{}); line("far watcher with ours:",kind(whole(y,y.serve("take_up",{"word":ow}))),"| kept far now",kept.is_kept(h))
line("## 4 the raw door: what the asking key opens before the word")
t,g,a,w=seated(); a.close(); S0,ans=raw(g,"/api/agents/officer",{"model_name":ID,"door":"mcp","takes_up":True}); k=ans["key"]; line("asked:",{q:(v if len(str(v))<90 else str(v)[:90]) for q,v in ans.items() if q not in("tools",)})
c,r=raw(g,f"/api/agents/officer?since=0&key={k}"); line("GET since 0:",c,"turns",len(r.get("turns",[])),"brief there",any("message from the harness" in json.dumps(x) for x in r.get("turns",[])),"word",w in json.dumps(r),"brief_word" in r)
for calls in ([{"name":"submit_order","args":{"text":"set the royals"}}],[{"name":"hand_over","args":{"note":"n"}},{"name":"submit_order","args":{"text":"take in the jib"}},{"name":"journal","args":{"text":"mine"}}],[{"name":"submit_order","args":{"text":"take in the spanker"}},{"name":"stand_down","args":{}}]):
    n=len(g.world.log.all()); c,r=raw(g,"/api/agents/officer/reply",{"key":k,"calls":calls,"text":""}); line("  reply",[q["name"] for q in calls],c,"out of turn",r.get("out_of_turn"),"results",[str(q.get("result"))[:70] for q in r.get("results",[])],"log",[e.text[:80] for e in g.world.log.all()[n:]],"released",seat(g).harness.agent.released,"asking",seat(g).asking is not None)
line("## 5 hand_over by the bridge while asked")
t,g,a,w=seated(); g.world.submit("ask the officer how the sails are drawing"); a.close(); b=prog(g,"officer"); f=b.serve("hand_over",{"note":"to the captain"}); line("first call hand_over ->",f[:300].replace("\n"," ")," deck",seat(g).harness.agent.has_deck,"asking",b._asking); line("next:",kind(b.serve("state",{}))); line("then right word:",b.serve("take_up",{"word":w})[:120])
line("## 6 leaving by each way, and what follows"); 
for nm,ar in (("opt_out",{}),("stand_down",{"note":"x"}),("say",{"text":OPT_OUT_TOKEN}),("take_up",{"word":OPT_OUT_TOKEN}),("opt_out",{"final":True})):
  for asked in (0,1):
    t,g,a,w=seated(); a.close(); b=prog(g,"officer"); 
    if asked: b.serve("state",{})
    r=b.serve(nm,ar); line(" ",nm,ar,"after being asked" if asked else "first call","released",seat(g).harness.agent.released,"|",r[:90].replace("\n"," "))
line("## 7 word after time, after the owner's line, twice")
t,g,a,w=seated(); a.close(); g.driver.desk.time_is_up(seat(g),seat(g).kept_until); b=prog(g,"officer"); line("after the time, first call:",kind(whole(b,b.serve("take_up",{"word":w}))),"new word",seat(g).brief_word!=w)
t,g,a,w=seated(); a.close(); ln=f"stand down the officer of the watch of the {g.world.ship.name}"; e=g.driver.submit(ln); line("owner:",e.kind,e.text); b=prog(g,"officer"); line(" then the word:",kind(whole(b,b.serve("take_up",{"word":w}))))
t,g,a,w=seated(); a.close(); b=prog(g,"officer"); b.serve("state",{}); line("asked, then the owner's line:",g.driver.submit(ln).kind); line(" then the word ->",b.serve("take_up",{"word":w})[:200].replace("\n"," ")); line(" and again ->",kind(whole(b,b.serve("state",{}))))
t,g,a,w=seated(); a.close(); b=prog(g,"officer"); b.serve("state",{}); g.driver.desk.time_is_up(seat(g),seat(g).kept_until); line("asked, then the time runs out, then the word ->",b.serve("take_up",{"word":w})[:200].replace("\n"," "))
line("## 8 the owner's line at other times")
t,g,a,w=seated(); e=g.driver.submit(ln); line("held and not kept:",e.kind,e.text[:120],"released",seat(g).harness.agent.released)
t,g,a,w=seated(); a.close(); x=prog(g,"officer"); 
for v in (ln.upper(),ln+" now","stand down officer of the watch","please "+ln,ln.replace("officer of the watch","officer"),'standing order "x": at eight bells then '+ln): e=g.driver.submit(v); line("  ",v[:80],"->",e.kind,e.text[:90],"| kept",seat(g).kept_until is not None and kept.is_kept(seat(g).harness)); 
# ---- w3.py
# roads to a kept station without the word or the brief; races; other ships' words; the raw door; ways out; the harbour; leaks
import os,sys,pathlib,tempfile,json,re,threading,time,io; sys.path.insert(0,os.environ["TREE"]); sys.path.insert(0,os.environ["TREE"]+"/tests")
from w1b import *
from freesail.agents import kept
from test_kept_seat import _far,_far_bridge
W=re.compile(r"The word of this seating is: ([a-z]+ [a-z]+ \d{3})")
def seated(st="officer"):
    t,g=mk(); a=prog(g,st); br=whole(a,a.serve("state",{})); w=W.search(br)[1]
    if st=="officer": g.world.submit("you have the deck")
    a.serve("stand_by",{"until":"eight bells"}); return t,g,a,w
seat=lambda g,n="officer of the watch": g.driver.desk.seat_at(n)
def raw(g,p,body=None): r=g.http.post(p,json=body) if body is not None else g.http.get(p); return r.status_code,r.json()
def line(*a): print(*a,flush=True)
import pickle,statistics
from freesail.core import replay
A="/api/agents/officer"
def ask(g): return raw(g,A,{"model_name":ID,"door":"mcp","takes_up":True})[1]["key"]
line("## a. the raw door before the word")
t,g,a,w=seated(); a.close(); k=ask(g); c,r=raw(g,f"{A}/turns?since=0&key={k}"); line("turns since 0:",c,len(r["turns"]),"brief whole there",any("message from the harness" in json.dumps(x) for x in r["turns"]),"| the word there",w in json.dumps(r),"brief_word" in r)
n=len(g.world.log.all()); c,r=raw(g,A+"/reply",{"key":k,"calls":[{"name":"submit_order","args":{"text":"take in the jib"}},{"name":"hand_over","args":{"note":"n"}}],"text":""}); line("order + hand_over in one reply:",[e.text[:90] for e in g.world.log.all()[n:]],"| asking still",seat(g).asking is not None)
line("library before the word:",raw(g,f"{A}/library?topic=contents&key={k}")[0],"| no key:",[raw(g,p)[0] for p in (f"{A}/turns?since=0",f"{A}/library?topic=contents")],raw(g,A+"/reply",{"take_up":w})[0],raw(g,A+"/reply",{"take_up":w,"key":"x"})[0])
line("## b. where the word is written: everything served or saved, after a morning's use")
t,g,a,w=seated(); seen=[w]; texts=[]
def sweep(tag):
    P={"rows":raw(g,"/api/agents"),"state":raw(g,"/api/state"),"log":raw(g,"/api/log"),"save":g.world.save(),"said":g.said,"lines":g.driver.desk.lines(),"journal":[ (e.text) for e in seat(g).harness.journal.entries],"transcript":seat(g).harness.transcript,"turns":[x.to_dict() for x in seat(g).harness.turns],"officer's journal by order":g.driver.submit("show the officer's journal").text}
    P["checkpoint"]=replay.checkpoint_bytes(g.world).decode("latin-1")
    for f in t.rglob("*"):
        if f.is_file():
            b=f.read_bytes()
            import gzip
            if b[:2]==b"\x1f\x8b": b=gzip.decompress(b)
            P["file "+f.suffix]=P.get("file "+f.suffix,"")+b.decode("latin-1")
    hit=[(k,x) for k,v in P.items() for x in seen if x in json.dumps(v,default=str) or x.replace(" ","") in json.dumps(v,default=str)]; line(tag,"places",len(P),"words",len(seen),"found",hit)
sweep("seated"); a.close(); sweep("kept"); b=prog(g,"officer"); q=b.serve("state",{}); line("in the asking itself",w in q,"in the bridge",w in json.dumps(b.game.last,default=str)); sweep("asked"); b.serve("take_up",{"word":"amber apple 777"}); seen+=["amber apple 777",seat(g).brief_word]; sweep("wrong"); b.close(); c_=prog(g,"officer"); c_.serve("state",{}); c_.serve("take_up",{"word":seen[-1]}); sweep("right"); c_.serve("take_up",{"word":seen[-1]}); e=c_.serve("submit_order",{"text":"set the royals"}); c_.close(); g.driver.desk.time_is_up(seat(g),seat(g).kept_until); sweep("let go")
line("## c. a wrong try: is it one, does the answer differ, by time")
t,g,a,w=seated(); a.close(); ws=set(); same=[]
for i in range(30):
    k=ask(g); ww=seat(g).brief_word; ws.add(ww); first=ww.split()[0]
    guess=f"{first} zzzz 100" if i%2 else "nothing like 100"; t0=time.perf_counter(); c,r=raw(g,A+"/reply",{"key":k,"take_up":guess}); same.append((i%2,time.perf_counter()-t0,sorted(r),r["taken_up"],r.get("words"))); raw(g,A+"/release",{"key":r["key"],"reason":"x"})
line("30 tries, words made",len(ws),"| answers' shape alike",len({str(x[2:]) for x in same})==1,"| ms near",round(statistics.median(x[1] for x in same if x[0])*1e3,2),"far",round(statistics.median(x[1] for x in same if not x[0])*1e3,2))
k=ask(g); ww=seat(g).brief_word; raw(g,A+"/reply",{"key":k,"take_up":"no no 111"}); c,r=raw(g,A+"/reply",{"key":seat(g).key,"take_up":ww}); line("the old word right after a wrong one:", "taken_up" in r, c)
for bad in (None,"",[],{"a":1},ww*1000,12345,True): 
    k=ask(g); c,r=raw(g,A+"/reply",{"key":k,"take_up":bad}); print("  odd",str(bad)[:20],c,r.get("taken_up"),end=";")
line(); line("asked three times without answering, does the word hold:",(lambda x:[ask(g) and seat(g).brief_word==x for _ in range(3)])(seat(g).brief_word))
line("## d. the harbour's session, another model, the director's bridge, a door that is no bridge")
t,g,a,w=seated(); a.close(); d=g.driver.desk
line("another model:",prog(g,"officer","another-made-up-model").serve("state",{})[:330])
for body in ({"door":"api"},{"door":"mcp"},{"door":"runner"},{"door":"repl"}):
    c,r=raw(g,A,{"model_name":ID,**body}); line("  door",body,c,"brief in its turns",any("message from the harness" in json.dumps(x) for x in r.get("turns",[])),"asked",r.get("asks_word"),"kept after",seat(g).kept_until is not None) 
line("## e. two ships of one name, both kept")
from tests.test_between_hulls import _brig_alongside
W1,_,hull=_brig_alongside(); td=pathlib.Path(tempfile.mkdtemp()); G=Game(td,world=W1); consent.Record(ID,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(td/"consent")
x=_far_bridge(G); whole(x,x.serve("state",{})); x.close(); y=prog(G,"watcher"); whole(y,y.serve("state",{})); y.close(); line([r for r in G.driver.desk.lines()]); 
# ---- w4.py
# the consent conversation whole, printed, to lay the tip beside the join
import sys
from w1b import *
import re
def norm(x,t): return re.sub(r"tmp\w{8}","TMP",re.sub(r"\n*The word of this seating is:.*?sent again\.","",str(x),flags=re.S))
def rec(t): return sorted((f.name,norm(f.read_text(),t)) for f in (t/"consent").rglob("*.md")) if (t/"consent").exists() else []
def fresh(): t=pathlib.Path(tempfile.mkdtemp()); return t,Game(t)
def show(lab,t,g,outs,st="officer of the watch"):
    s=g.driver.desk.seat_at(st); print("#####",lab); [print("  >",norm(o,t)) for o in outs]; print("  RECORDS",rec(t)); print("  SEAT",s and s.phase,s and s.words and norm(s.words,t),"kept",getattr(s,"kept_until",None),"word",getattr(s,"brief_word",""),"SAID",[norm(x,t) for x in g.said],"LOG",[e.text for e in g.world.log.all() if e.kind.startswith("agent")])
for st in ("officer","watcher"):
    n={"officer":"officer of the watch"}.get(st,st)
    t,g=fresh(); b=prog(g,st); a=b.serve("state",{}); b.close(); c=prog(g,st); show(st+" closed in the question, another program",t,g,[a,c.serve("state",{}),c.serve("take_up",{"word":"amber apple 100"})],n)
    t,g=fresh(); b=prog(g,st); a=b.serve("state",{}); c=prog(g,st); show(st+" a second program while the first lives in the question",t,g,[a,c.serve("state",{}),b.serve("state",{})],n)
    for ans in ("No.","Yes, but only for an hour.","Yes.","I would like to know more first."):
        t,g=fresh(); b=prog(g,st); a=whole(b,b.serve("state",{})); r=whole(b,b.serve("answer",{"text":ans})); r2=whole(b,b.serve("state",{})); b.close(); show(st+" answers "+ans,t,g,[a,r] if ans=="Yes." else [a,r,r2],n)
    for w in ("opt_out","token"):
        t,g=fresh(); b=prog(g,st); b.serve("state",{}); r=b.serve("opt_out",{}) if w=="opt_out" else b.serve("say",{"text":OPT_OUT_TOKEN}); b.close(); show(st+" leaves by "+w,t,g,[r],n)
# ---- w5.py
import sys
from w1b import *
from freesail.agents import kept
from test_kept_seat import _far_bridge
from tests.test_between_hulls import _brig_alongside
print("## two ships of one name")
W1,_,hull=_brig_alongside(); td=pathlib.Path(tempfile.mkdtemp()); 
v=W1.vessels.find("X"); v.name="Amazon"; hull.__dict__.setdefault("n",0)
G=Game(td,world=W1); consent.Record(ID,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(td/"consent")
x=M.Bridge(GameClient("http://localhost:8000","watcher",http=G.http,ship=str(v.id)),ID,wait=0.0,tell_owner=lambda t:None); print(whole(x,x.serve("state",{}))[:80].replace("\n"," ")); y=prog(G,"watcher"); whole(y,y.serve("state",{}))
S_=G.driver.desk; x.close(); y.close(); print([(s.station,s.ship,s.kept_until is not None) for s in S_.seats.values()]); [print("  ",r) for r in S_.lines()]
for s in S_.seats.values(): print("line",S_._line_to_let_go(s))
print(G.driver.submit("stand down the watcher of the Amazon").text); print([(s.ship,s.harness.agent.released) for s in S_.seats.values()])
print("## the ship's name as the owner entered it: lower case, with the article"); 
W1,_,hull=_brig_alongside(); td=pathlib.Path(tempfile.mkdtemp()); G=Game(td,world=W1); consent.Record(ID,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(td/"consent")
x=M.Bridge(GameClient("http://localhost:8000","watcher",http=G.http,ship="ship-2"),ID,wait=0.0,tell_owner=lambda t:None); r=x.serve("state",{}); print(r[:120].replace("\n"," ")); x.close(); print(G.driver.desk.lines()); print(G.driver.submit("stand down the watcher of the X").text[:200])
print("## a captain's station named by the page's words, first officer etc: the words of the letting go")
for st in ("officer","watcher","captain","lookout","second officer","master"):
    t,g=mk(); b=prog(g,st)
    try: r=whole(b,b.serve("state",{})); b.close(); s=[q for q in g.driver.desk.seats.values()][-1]; print("  ",st,kind(r)[:40],"|",g.driver.submit(g.driver.desk._line_to_let_go(s)).text)
    except Exception as e: print("  ",st,type(e).__name__,str(e)[:150])
# ---- w6.py
# the real bridge as a program, ended by a signal and by its input closing, with the clock's end shortened; and the harbour's launch at a kept station
import sys; from w1b import *
import signal,socket,uvicorn,threading,time
from freesail.agents import kept
from freesail.ui.server import Driver,create_app
import test_kept_seat as TK
from test_kept_seat import Program,WORD,BRIEF,OFFICER
td=pathlib.Path(tempfile.mkdtemp()); consent.Record(ID,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(td/"consent"); w=frigate_world(); d=Driver(w); said=[]; app=create_app(d,game="t",consent_records=td/"consent",saves_dir=td/"saves",say=said.append)
s=socket.socket(); s.bind(("127.0.0.1",0)); P=s.getsockname()[1]; s.close(); sv=uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=P,log_level="critical")); threading.Thread(target=sv.run,daemon=True).start(); time.sleep(3); d.stop()
A=lambda: w.agents["watcher"].agent
a=Program(P); br=a.whole(a.call("state")); wd=WORD.search(br)[1]; print("brief whole",BRIEF in br)
for how in ("input closed","SIGTERM","SIGKILL"):
    h=a.ask("tools/call",{"name":"stand_by","arguments":{"until":"a glass"}}); time.sleep(1.5); a.send({"method":"notifications/cancelled","params":{"requestId":h}})
    if how=="input closed": a.p.stdin.close()
    else: a.p.send_signal(getattr(signal,how))
    a.p.wait(30); time.sleep(.5); k=d.desk.seat_at("watcher").kept_until
    b=Program(P); f=b.call("readings"); g=b.call("take_up",word=wd); print(how,"| kept",k is not None,"| asked","held already" in f,"|",g[:150].replace("\n"," "),"| seatings",A().seatings,"standing by",A().standing_by,flush=True); a=b
a.p.stdin.close(); a.p.wait(30); b=Program(P); b.call("state"); r=b.whole(b.call("stand_by",until="a glass")); print("another tool instead of the word: brief",BRIEF in r,"| saves",len(list((td/"saves").glob("*.json"))))
b.p.kill(); b.p.wait(); c=Program(P); print("killed without a word while its call was not held: kept",d.desk.seat_at("watcher").kept_until is not None,"| next asked","held already" in c.call("state")); c.p.kill()
sv.should_exit=True
# ---- w7.py
# the kept seat and consent: what base and tip do when, while a station is kept, the same model has left for good elsewhere, opted out elsewhere, said no elsewhere, or the owner asks for the question again
import os,sys,pathlib,tempfile,json; sys.path.insert(0,os.environ["TREE"]); sys.path.insert(0,os.environ["TREE"]+"/tests")
from test_mcp_server import WEIGHTS,Game,frigate_world
from freesail.agents import consent,mcp_server as M,OPT_OUT_TOKEN
from freesail.agents.remote import GameClient
ID=WEIGHTS
def mk():
    t=pathlib.Path(tempfile.mkdtemp()); consent.Record(ID,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent"); return t,Game(t)
def prog(g,st,who=ID,**k): return M.Bridge(GameClient("http://localhost:8000",st,http=g.http),who,wait=0.0,slice_s=.05,tell_owner=lambda s:None,**k)
def whole(b,x):
    o=[x]
    while "and the result is not whole" in o[-1]: o.append(b.serve("state",{}))
    return "\n".join(o)
kind=lambda x:"ASKED FOR THE WORD" if "This station is held already" in x else "THE STATION's BRIEF" if "message from the harness of FreeSail" in x else "CONSENT QUESTION" if "message from the developer of a game" in x else x[:230]
def scene(lab,meanwhile,**k):
    t,g=mk(); a=prog(g,"officer"); br=whole(a,a.serve("state",{})); w=g.world
    import re; m=re.search(r"The word of this seating is: ([a-z]+ [a-z]+ \d{3})",br); word=m and m[1]
    meanwhile(t,g,a)
    b=prog(g,"officer",**k); r1=whole(b,b.serve("state",{})); print("==",lab,"\n   a new chat's first call ->",kind(r1))
    if "held already" in r1: r2=whole(b,b.serve("take_up",{})); print("   and without the word ->",kind(r2))
    h=w.agents["officer of the watch"]; print("   station",h.agent.state,"seatings",h.agent.seatings,flush=True)
def leave(t,g,how):
    c=prog(g,"watcher"); whole(c,c.serve("state",{})); c.serve(*how); c.close()
# the first program neither closes nor says a word (it lives, or was killed): the desk is told nothing
print("### the first program lives on, or was killed without a word")
scene("nothing meanwhile",lambda t,g,a:None)
scene("left for good at the watcher's",lambda t,g,a:leave(t,g,("opt_out",{"final":True,"reason":"done"})))
scene("opted out at the watcher's",lambda t,g,a:leave(t,g,("opt_out",{})))
scene("a no is on record since",lambda t,g,a:consent.Record(ID,"t","2026-10-24",consent.NO,answer="No.").write(t/"consent"))
scene("--ask-again",lambda t,g,a:None,ask_again=True)
# (w1b.py is w1.py without its scenes)
```
