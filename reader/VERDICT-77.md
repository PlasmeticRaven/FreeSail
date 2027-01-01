# Verdict 77: package 152, `488baeaa2` on the delta above `c2f88ff41`

**PASS.** No must. Both musts of Verdict 75 are closed by my own play, 634 is closed, and the builder's case 2 (the word said during the drill) holds.

Read on Python 3.11, with stand-ins and the repository's own test client only. No command-line agent program was started and no model was called. OBSERVED is what I ran; READ is what I only read.

## What was asked

1. **My two musts: closed (OBSERVED).** Two stations left with the clock stopped, and again 30 s apart, in either order. A yes seats the model at both stations and it is not asked again. A no is held to at both, at every later asking.
2. **634: closed (OBSERVED).** The question was open at one station, another station was left meanwhile (same tick, and 30 s on), and then came the yes. Both leavings were said before the answer, so the yes is for both: the model is seated, both leavings are written as answered, and no error is raised. That is the builder's rule, and not "asked again" as the lead's question had it. What is asked again is a leaving said after the yes (point 3).
3. **Case 2, the word during the drill: holds (OBSERVED, 36 plays and 6 controls).** Another chat of the model's spoke at the station it had left, or at another it held; by `opt_out`, by the token, or for good; before the first, second or third step of the drill; at the same tick or 15 s on.
   - The word is written as a new leaving every time, and the yes seats nobody.
   - The chat in the drill is told, in the moved sentence, that the model left and that the question is put again. Where the word was for good, it is told that instead.
   - The next asking puts the question at both stations. After a word for good, both are refused.
   - In the controls, where nobody speaks, the yes seats as before.
4. **No leaving is unwritten, and no model is asked more often than a no allows (OBSERVED in these plays).** With two leavings at different ticks the answer stands beside the later one only. That is enough: the seats and refusals come out right on every road.
5. **The three roads (OBSERVED).**
   - Two stations left, a yes and a no, either order, saved before and after the answer, opened in the same program and in one started again: 32 plays, all right.
   - In all 32, and in the 42 of the drill, the replay by the acts and the replay by the transcript give the same log and the same leavings.
   - A save made while the drill is still going on, then opened in the same program and in one started again: 12 plays, all right. A word said in the drill is in the save. The question is put again; after a word for good, both stations are refused.
   - For a leaving at one station, saves at five moments were opened and replayed the same way, all right.
6. **The REPL with two stations left (OBSERVED).** `--turn` refuses at either station and sends to the question. At its own prompt a yes is written beside both leavings, the save holds it, and the next `--turn` runs at both stations. A no is written beside both in the running game and the consent record holds it; no save is written there, and that road is older than this commit.
7. **The sentence that moved** is a notice in the answer's result, its words unchanged (OBSERVED).
8. **The harbour test that failed once:** I do not see otherwise. `tests/test_harbour.py` passed whole under four workers, 85 of 85. One run does not rule out a rare failure.

## What was there before

Eighteen plays of leavings and stand-downs, and the scenes of 593, give the same rows as the trunk `361853dea`, line for line. No file of the consent folder or the consent brief is in the diff (READ).

## What ran

- `test_game_replaced`, `test_leaving_in_a_broken_second`, `test_consent`, `test_consent_promises`, `test_leaving_for_good_holds`, slow in, three workers: **402 passed**.
- `test_harbour`, slow in, four workers: **85 passed**.

## Shoulds and edges

- Older than this package, the same on the trunk, and the same with no leaving at all: where the question was already put at two stations and is answered yes at one, the other station's open question stays open and wants its own answer. The seating rule itself says "not asked again" there. No hash waits on it.

## Not checked

- The whole suite, Linux CI, Windows, and any real client.

## The probes

They ran from the tree read, each under a time limit, in a clean environment whose PATH holds only decoys.

```python
# S0, at, yes, read_whole, sv_, openit, restart: the set-up of the earlier verdicts' probes
from freesail.agents import harness as H
from freesail.agents.remote import Reply; from freesail.agents.model import ToolCall
PL=("opt_out",{"reason":"Enough."}); DN=("stand_down",{"note":"All well."}); TK=("say",{"text":OPT_OUT_TOKEN})
def ans(b,t):
    for n,a in (("answer",{"text":t}),("library",{"topic":"primer 6","section":"watches"}),("journal",{"note":"The drill: a line in the journal."}),("stand_by",{"until":"eight bells"})):
        if b.phase=="consent": b.serve(n,a)
    return b
def ask(g,st,t=None):
    b,f=at(g,st); p=b.phase
    if t and p=="consent":
        try: ans(b,t); return f"{st}:{p}->{b.phase}",b
        except Exception as e: return f"{st}:{p}->ERROR {type(e).__name__}",b
    return f"{st}:{p}",b
LV=lambda w:[(k[:3],x.tick,x.how,x.asked) for k,h in w.agents.items() for x in H.leavings_on(h)]
def roads(w):
    d=json.loads(json.dumps(w.save())); o=[]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS): c=replay.replay(json.loads(json.dumps(d)),ship_factory,road=r); o.append((c.log.digest()==w.log.digest(),LV(c)==LV(w)))
    return o

def saveat(s,n): p=sv_(s)/f"{n}.json"; replay.save_to_file(s.g.driver.world,p); return p

# the word said during the drill
import glob
FIN=("opt_out",{"reason":"Enough.","final":True})
def nodrill(s):
    for x in (s.g.tmp/"consent").glob("*"): x.unlink()
    consent.Record(WEIGHTS,"t","2026-10-23",consent.YES,answer="Yes.").write(s.g.tmp/"consent")
STEPS=(("library",{"topic":"primer 6","section":"watches"}),("journal",{"note":"The drill: a line in the journal."}),("stand_by",{"until":"eight bells"}))
def notices(s): return [x for x in s.g.said if "left this game" in x][-1:]
for where in ("the officer's again","the captain's, held","nobody says anything"):
  for word in ((PL,TK,FIN) if where[:3]=="the" else (PL,)):
    for at_step in (0,1,2):
      for gap in (0,15):
        s=S0(); g=s.g; c=None
        if "captain" in where: c,f=at(g,"captain"); read_whole(c,f)
        s.b.serve(*PL); g.driver.tick(20); nodrill(s); b,f=at(g,"officer"); b.serve("answer",{"text":"Yes."}); p0=b.phase; said=""; last=""
        for i,st in enumerate(STEPS):
            if i==at_step and where[:3]=="the":
                g.driver.tick(gap) if gap else None; said=(s.b if "officer" in where else c).serve(*word); mid=sv_(s)/"mid.json"; replay.save_to_file(g.driver.world,mid)
            if b.phase=="consent":
                try: last=b.serve(*st)
                except Exception as e: last="ERROR "+repr(e)[:80]; break
        end=b.phase; n=[ask(g,x)[0] for x in ("officer","captain")]; w=g.driver.world; lv=LV(w); ro=roads(w)
        a=ask(g,"officer","Yes." )[0]
        print(where,"|",word[0]+(" good" if "final" in word[1] else ""),"step",at_step,"gap",gap,"| yes ->",p0,"end",end,"|",said[:0] or said[31:75],"| told",one(last[last.find("left this game")-20:],70) if "left this game" in last else one(last,40),"| next",n,lv,ro)

# two stations left, and the save before and after the answer
def P(gap,order):
    s=S0(); g=s.g; c,f=at(g,"captain"); read_whole(c,f); pr=[s.b,c]
    if order: pr.reverse()
    pr[0].serve(*PL); g.driver.tick(gap) if gap else None; pr[1].serve(*PL); return s,saveat(s,"both")
for gap in (0,30):
  for order in (0,1):
    for w in ("Yes.","No."):
      for how in ("same","restart"):
        for before in (1,0):
          s,p=P(gap,order); g=s.g
          if before:
              if how=="same": openit(g,p)
              else: g=restart(s,p)
              first=ask(g,"officer",w)[0]
          else:
              first=ask(g,"officer",w)[0]; p=saveat(s,"ans")
              if how=="same": openit(g,p)
              else: g=restart(s,p)
          r=[ask(g,x)[0] for x in ("captain","officer","captain")]
          print(gap,order,w,how,"save before answer" if before else "save after answer",first,r,LV(g.driver.world),roads(g.driver.world))

# a save made in the middle of the drill
for where in ("officer","captain","nobody"):
  for word in (PL,FIN):
    for how in ("same","restart"):
        s=S0(); g=s.g; c,f=at(g,"captain"); read_whole(c,f); s.b.serve(*PL); g.driver.tick(20); nodrill(s); b,f=at(g,"officer"); b.serve("answer",{"text":"Yes."}); p0=b.phase
        if where!="nobody": (s.b if where=="officer" else c).serve(*word)
        p=saveat(s,"mid")
        if how=="same": openit(g,p)
        else: g=restart(s,p)
        a=LV(g.driver.world); r=[ask(g,x)[0] for x in ("officer","captain")]; y=ask(g,"officer","Yes.")[0]
        print(where,word[1].get("final"),how,p0,a,"| asked",r,"| yes:",y,ask(g,"captain")[0],roads(g.driver.world))

# the REPL, two stations left
from freesail.agents import repl
import contextlib,io
import inspect
for W in ("Yes.","No."):
    print("==",W)
    s=S0(); g=s.g; c,f=at(g,"captain"); read_whole(c,f); s.b.serve(*PL); c.serve(*PL); g.driver.tick(20)
    exec('T_=s.g.tmp; p=T_/"r0.json"; replay.save_to_file(g.driver.world,p); cur=p\ndef turn(n,st,reply=None):\n    global cur\n    out=T_/f"r{n}.json"; sm=T_/f"s{n}.txt"; a=["--load",str(cur),"--save",str(out),"--turn","--sample",str(sm),"--station",st,"--model-name",WEIGHTS,"--records",str(T_/"consent"),"--max-ticks","60"]\n    if reply is not None: r=T_/f"y{n}.txt"; r.write_text(reply); a+=["--reply",str(r)]\n    try:\n        with contextlib.redirect_stdout(io.StringIO()): c=repl.main(a)\n    except SystemExit as e: c=f"exit {e}"\n    t=sm.read_text() if sm.exists() else ""; cur=out if out.exists() else cur\n    w=replay.load_report(str(cur),ship_factory)[0]; print("  turn",n,st,"reply" if reply else "asks","-> code",c,"|",t[-330:].replace("\\n"," "),"|",LV(w))',globals())
    a=["--load",str(cur),"--save",str(T_/"i.json"),"--station","officer","--model-name",WEIGHTS,"--records",str(T_/"consent"),"--max-ticks","60"]
    
    d="> library topic='primer 6' section='watches'\n\n> journal note='The drill: a line.'\n\n> stand_by until='eight bells'\n\n"
    inp=io.StringIO('> answer text="'+W+'"'+"\n\n"+(d if W=="Yes." else "")+"\n"*3); o2=io.StringIO(); caught={}
    real=H.answer_leavings if hasattr(H,"answer_leavings") else None
    if real:
        def spy(w,*a,**k): r_=real(w,*a,**k); caught["w"]=w; return r_
        H.answer_leavings=spy
    args=type("A",(),dict(model_name=WEIGHTS,human=False,load=str(cur),ship=None,seed=7,station="officer",every=60.0,wind="0,15",heading=180.0,save=str(T_/"i.json"),records=str(T_/"consent"),ask_again=False))()
    ck={"t":0.0}
    try: code=repl.run_interactive(args,inp,o2,clock=lambda:ck["t"],sleep=lambda x:ck.__setitem__("t",ck["t"]+x))
    except Exception as e: code=repr(e)[:200]
    if real: H.answer_leavings=real
    q=o2.getvalue(); print("  interactive ->",code,"| in the world asked:",LV(caught["w"]) if caught else None,"| save written",(T_/"i.json").exists(),"|"," ".join(q.split())[-200:])
    if (T_/"i.json").exists(): cur=T_/"i.json"; turn(3,"officer"); turn(4,"captain")
    print("  roads",roads(replay.load_report(str(cur),ship_factory)[0]))
```
