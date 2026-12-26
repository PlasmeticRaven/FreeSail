# A game's own save and the name that is said (carried fault 21), read at 31e59458

The doors' side, against 0335b5bfd, every probe on both. Python 3.11, Linux, games of my own, stand-ins only.

**PASS by 31e59458 for the doors and what is said. No must, no should. One thing for the lead to weigh, first.**

## For the lead to weigh

**A file of the name that is JSON and oddly wrong can still stop a leaving model's save.** OBSERVED, with files I made by hand. `own_save_path` lets a spoilt file be on six kinds of error; three others pass through it: `log_marks` of `[[]]` with no `log_end` (IndexError), `lines` of `Infinity` (OverflowError), and a file nested 200,000 deep (RecursionError). With either of the first two there, a model's `opt_out` for good raises to its door, the station is released, and no save of it is written; on 0335b5bfd it is told as ever and the save is written over the odd file.
I do not hold the hash for it, since I found no road by which a game or a disk makes such a file: a file cut short is no JSON; 3,000 real saves with one letter put wrong raised nothing; of 4,160 with one value put wrong, one did (the `Infinity`). If you hold that the letter of the bins makes it a must, the least mend is one line: `except Exception` in `own_save_path`, with the two files added to the test's four.

## (a) It does what it says (tried)

- **Six ways of leaving, by the real bridge and desk:** `stand_down`, `opt_out`, for good, the token, the door closed, the owner's order. Two games of one seed, one folder, one tick, in each: the first keeps its file, the second has "-2" with its own checkpoint. The window's line has the name truly written, the seat's list has the same, and the file named holds the game of the digest said. On 0335b5bfd the first game's file held the second in all six.
- **Also:** another ship's watcher; a loaded game's own station that no door has taken up (the desk's default saver); a model that leaves by its own reply in the middle of a second, one or two at once; the same in a second that breaks. "-2" is said and written in each where another's file was there, and the other's is byte for byte untouched. Each save written in the middle of a second is the same game by its acts and by its transcript.
- **The console's own watcher:** by the builder's test, run, and a plant in its line is caught.
- **The harbour's sessions and the desktop door** save by the same `Desk._saver` (read).
- **`Harness.md`'s line is true.** The list "for the game's end" has the right names; but nothing in the game reads it (`Seat.saves`), here or on 0335b5bfd.

## (b) It makes nothing worse that works (tried on both)

- With no other file there: the same names, the same line, the same words to the model, all six ways.
- One game, one tick, asked again: after a second station, the same station taken again, a relief by another model, orders between, a new station, a ship put on the sea. One file, written over, as on 0335b5bfd.
- What a leaving model is told does not change by a word, "-2" or none; it is told no name on either.
- A disk that refuses (no folder can be made; no space), another's file there or not: the same error to the same caller, the station released, nothing listed.
- A clock stopped by a fault, then two leave: the same.
- **Nobody else builds the name for itself:** `save_name` is called in `own_save_path` alone. The page's download makes a like name for the browser (`ui/server.py`), which is not this save (read).

## Plants, five, all caught

The first name said; the first name listed; the console's line; the journals not asked; every file taken for another's.

## For later, one line

- `Seat.saves` is kept and read by nothing, though two docstrings give it the words at the game's end; the same on 0335b5bfd.

## What ran

`test_own_save_names`, `test_leaving_in_a_broken_second`, `test_save_in_place`, `test_agent_api`, `test_station_saves`: 175 passed.

## Not checked

Whether "the same game" is told rightly in every case, and the opening of the saves (the other reader's); two servers in one folder; Windows; how long the asking takes on a long game (it reads the other file, saves this game in memory and digests its log, only where a file of the name is there); a harbour's session played.

## The probes

```python
# two games of one seed, one saves folder, left at one tick, through every door I can reach with a stand-in: what is said, what is listed, what is there, what the model is told
import sys,re,json,pathlib,tempfile,io,contextlib,traceback; from w1b import *
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.agents import tools as T, remote
line=lambda *a: print(*a,flush=True); OF="officer of the watch"
ORD=("set the royals","beat to quarters")
def folder(): t=pathlib.Path(tempfile.mkdtemp()); consent.Record(ID,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent"); return t
def game(t,o=None,run=60,stations=("officer","watcher"),before=None):
    g=Game(t); bs={}
    for s in stations: b=prog(g,s); whole(b,b.serve("state",{})); b.serve("stand_by",{"until":"eight bells"}); bs[s]=b
    if before: before(g)
    if o: e=g.world.submit(o); assert e.kind!="order.rejected",e.text
    g.driver.tick(run) if run else None; return g,bs
files=lambda t: sorted(p.name for p in (t/"saves").iterdir()) if (t/"saves").is_dir() else []
clean=lambda s,t: re.sub(r"digest is \w{16}","digest is D",str(s).replace(str(t),"T"))
def told(g,t): return [clean(s,t) for s in g.said if "saved" in s]
def listed(g): return [[pathlib.Path(p).name for p in s.saves] for s in g.driver.desk.seats.values() if s.harness]
def true(g,t):  # does each line's file hold the game of its digest
    r=[]
    for s in g.said:
        m=re.search(r"saved to (\S+) \(.*digest is (\w{16})",s)
        if m:
            w=replay.load_report(pathlib.Path(m[1]),ship_factory)[0]; r.append((pathlib.Path(m[1]).name,w.log.digest()[:16]==m[2]))
    return r
WAYS={"stand_down":lambda g,b:b["officer"].serve("stand_down",{"note":"Off."}),"opt_out":lambda g,b:b["officer"].serve("opt_out",{}),"for good":lambda g,b:b["officer"].serve("opt_out",{"final":True,"reason":"done"}),"token":lambda g,b:b["officer"].serve("say",{"text":OPT_OUT_TOKEN}),"door closed":lambda g,b:b["officer"].close(),"owner's order":lambda g,b:g.world.submit("stand down the officer").text}
if __name__=="__main__":
    for k,f in WAYS.items():
        t=folder(); A,a=game(t,ORD[0]); ra=clean(f(A,a),t); B,b=game(t,ORD[1]); rb=clean(f(B,b),t)
        line("##",k,"| the model told alike by both",ra==rb,"|",files(t)); line("   A",told(A,t),listed(A)); line("   B",told(B,t),listed(B)); line("   held: A",true(A,t),"B",true(B,t)); line("   told the model:",(rb or "")[:230].replace("\n"," "))
    t=folder(); A,a=game(t,ORD[0]); 
    for s in a.values(): s.serve("stand_down",{"note":"Off."})
    line("## one game, two leave at one tick",files(t),listed(A),true(A,t),told(A,t))
    line("## alone, every way, what is said"); 
    for k,f in WAYS.items(): t=folder(); A,a=game(t,ORD[0]); r=clean(f(A,a),t); line("  ",k,files(t),listed(A),told(A,t),repr((r or "")[:120]))
    # the disk refuses
    import freesail.core.replay as R
    for lab in ("no folder can be made","the write fails"):
        for other in (False,True):
            t=folder()
            if other: O,o=game(t,ORD[1]); o["officer"].serve("stand_down",{"note":"x"})
            A,a=game(t,ORD[0]); real=R.save_and_say
            if lab=="no folder can be made":
                import shutil; shutil.rmtree(t/"saves",ignore_errors=True); (t/"saves").write_text("a file")
            else: R.save_and_say=lambda *x,**y:(_ for _ in ()).throw(OSError(28,"No space left on device"))
            try: r=clean(a["officer"].serve("stand_down",{"note":"Off."}),t)
            except BaseException as x: r="RAISED "+type(x).__name__+clean(x,t)[:150]
            R.save_and_say=real; line("##",lab,"| another's there",other,"|",A.world.agents[OF].agent.state,listed(A),told(A,t),repr(r[:260]))
```

```python
# the harder roads: the same game asked again at one tick after more was done; a station on another ship; a seat driven from a loaded game; mid-second; a broken second; a save that cannot be made
from f1 import *
from tests.test_leaving_in_a_broken_second import Broken
from freesail.core.world import World
from freesail.agents.model import Reply
from freesail.agents import Fake,Harness,SamplingPolicy
import freesail.agents.agent as AG
from test_visitor_ashore import call
import hashlib
sh=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:8]
def go(lab,f):
    try: f()
    except BaseException as x: line("##",lab,"RAISED",type(x).__name__,str(x)[:300]); traceback.print_exc(limit=-3)
def reseat(what):
    t=folder(); A,a=game(t,ORD[0]); a["officer"].serve("stand_down",{"note":"Off."})
    if what=="taken again": b=prog(A,"officer"); whole(b,b.serve("state",{})); b.serve("stand_down",{"note":"again"})
    if what=="a relief": consent.Record("another-model","t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent"); b=prog(A,"officer","another-model"); whole(b,b.serve("state",{})); b.serve("journal",{"note":"I have it."}); b.serve("stand_down",{"note":"mine"})
    if what=="orders between": A.world.submit("take in the royals"); a["watcher"].serve("journal",{"note":"x"}); a["watcher"].serve("stand_down",{"note":"w"})
    if what=="a new station": b=prog(A,"lookout"); whole(b,b.serve("state",{})); b.serve("stand_down",{"note":"l"}); a["watcher"].serve("stand_down",{"note":"w"})
    if what=="a ship put on the sea": A.world.world_order('ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth'); a["watcher"].serve("stand_down",{"note":"w"})
    line("## one game, one tick,",what,"|",files(t),"| held",true(A,t)[-1:],[len(x) for x in [told(A,t)]])
for w_ in ("taken again","a relief","orders between","a new station","a ship put on the sea"): go(w_,lambda: reseat(w_))
def far():
    from tests.test_between_hulls import _brig_alongside
    t=folder()
    for o in ("set the royals","beat to quarters"):
        w,b,hull=_brig_alongside(); g=Game(t,world=w); c=M.Bridge(GameClient("http://localhost:8000","watcher",http=g.http,ship="X"),ID,wait=0.0,tell_owner=lambda s:None); whole(c,c.serve("state",{})); w.submit(o); g.driver.tick(60); c.serve("stand_down",{"note":"far"}); line("## another ship's watcher",files(t),told(g,t),listed(g),true(g,t))
go("far",far)
def loaded():
    t=folder(); A,a=game(t,ORD[0]); a["officer"].serve("stand_down",{"note":"x"}); p=t/"saves"/files(t)[-1]
    for o in ("take in the royals","beat to quarters"):
        w,_=replay.load_report(p,ship_factory); g=Game(t,world=w); w.submit(o); g.driver.tick(60); e=w.submit("stand down the watcher"); line("## a loaded game's own station, no door taken up",files(t),told(g,t),true(g,t))
go("loaded",loaded)
def fake(w,folder_,said,name,station="officer",goes=None,hull=None):
    def act(last,turns):
        if "tool_results" in last: return Reply()
        return Reply(calls=(call("stand_down",note="Off."),)) if goes["now"] else Reply(calls=(call("journal",note="Here."),))
    h=Harness(hull or w,getattr(AG,station)(SamplingPolicy.in_lockstep(60,"urgent"),world=hull or w),Fake([act],loop=True)); h.model_name,h.door=name,"mcp"; h.save_fn=lambda wd,why: remote._save_in(folder_,said.append,wd,why); h.start(); return h
def mid(breaks,two,other):
    # a model leaves by its own reply, in the middle of a second, another game's file there or none
    t=pathlib.Path(tempfile.mkdtemp()); out=[]
    def one(o,brk,both):
        w=frigate_world(); said=[]; goes={"now":False}; h=fake(w,t,said,"m1",goes=goes); k=fake(w,t,said,"m2","watcher",goes=goes) if both else None; w.submit(o); w.run(70); goes["now"]=True; whole=World._second
        def b(self):
            whole(self)
            if self.is_followed and h.agent.released: raise Broken("broken")
        if brk: World._second=b
        try: w.run(61)
        except Broken: pass
        finally: World._second=whole
        return w,said,h
    if other: one("beat to quarters",False,False)
    was={p.name:sh(p) for p in t.iterdir()}
    w,said,h=one("set the royals",breaks,two); now={p.name:sh(p) for p in t.iterdir()}
    line("## mid-second","broken" if breaks else "whole","two leave" if two else "one","| another's there",other,"| the other's untouched",all(now.get(n)==x for n,x in was.items()),"| files",sorted(now),"| said",[clean(s,t)[:150] for s in said]); 
    for s in said:
        m=re.search(r"saved to (\S+) \(.*digest is (\w{16})",s); g=replay.load_report(pathlib.Path(m[1]),ship_factory)[0]; d=json.loads(pathlib.Path(m[1]).read_text()); print("     holds its game:",g.log.digest()[:16]==m[2],"| by its roads",[replay.replay(json.loads(json.dumps(d)),ship_factory,road=r).log.digest()[:16]==m[2] for r in (replay.BY_ACTS,replay.BY_TRANSCRIPT)])
    d={k:v for k,v in json.loads((t/re.search(r"saves?/?(\S*)|(\S+json)",said[0]).group(0)).read_text()).items()} if False else None
    return w
for br in (False,True):
    for two in (False,True):
        for ot in (False,True): go(f"mid {br} {two} {ot}",lambda: mid(br,two,ot))
def after_fault(other):
    t=folder(); 
    if other: O,o=game(t,ORD[1]); O.driver.tick(5); o["officer"].serve("stand_down",{"note":"o"})
    A,a=game(t,ORD[0]); whole_=World._second
    def b(self): whole_(self); raise Broken("broken") if self.is_followed and self.clock.tick>=63 else None
    def bb(self):
        whole_(self)
        if self.is_followed and self.clock.tick>=63: raise Broken("broken")
    World._second=bb
    try: A.driver.tick(5)
    except Broken: pass
    finally: World._second=whole_
    r=[]
    for s in ("officer","watcher"):
        try: r.append(clean(a[s].serve("stand_down",{"note":s}),t)[:140])
        except BaseException as x: r.append("RAISED "+type(x).__name__+" "+str(x)[:120])
    line("## the clock stopped by a fault, then two leave | another's there",other,"fault",A.world.fault is not None,"tick",A.world.clock.tick,files(t),told(A,t),r,true(A,t))
for ot in (False,True): go("fault",lambda: after_fault(ot))
```

```python
# a file of the name that is spoilt but reads as JSON: does the leaving still go through
from f1 import *
import random,copy,collections
R=random.Random(4)
if not hasattr(replay,"own_save_path"): replay.own_save_path=lambda w,f: f/"freesail-seed7-tick60.json"
t=folder(); A,a=game(t,ORD[0]); a["officer"].serve("stand_down",{"note":"x"}); p=t/"saves/freesail-seed7-tick60.json"; good=p.read_text(); w=A.world
def nodes(d,path=()):
    out=[path]
    if isinstance(d,dict): out+=[x for k,v in d.items() for x in nodes(v,path+(k,))]
    elif isinstance(d,list): out+=[x for i,v in enumerate(d[:4]) for x in nodes(v,path+(i,))]
    return out
D=json.loads(good); N=[n for n in nodes(D) if n]; line("nodes",len(N))
BAD=[None,[],{},"",0,-1,"x",[[]],[None],{"a":1},1e400,3.5,True]
c=collections.Counter(); ex={}
def one(text,what):
    p.write_text(text); 
    try: q=replay.own_save_path(w,t/"saves"); r="over it" if q==p else "next name"
    except BaseException as e: r="RAISED "+type(e).__name__; ex.setdefault(r,[]).append(what)
    c[r]+=1; return r
for n in N:
    if n[0] in ("scenario","world_orders") and R.random()>.05: continue
    for b in BAD:
        d=copy.deepcopy(D); q=d
        for k in n[:-1]: q=q[k]
        q[n[-1]]=b; one(json.dumps(d),(n,b))
line("one node put wrong:",dict(c)); [line("  ",k,len(v),v[:6]) for k,v in ex.items()]
c.clear(); ex.clear()
for i in range(3000):
    b=bytearray(good.encode()); j=R.randrange(len(b)); b[j]=R.choice(b"0123456789[]{},\":eE-. x"); 
    p.write_bytes(bytes(b)); 
    try: q=replay.own_save_path(w,t/"saves"); r="over it" if q==p else "next name"
    except BaseException as e: r="RAISED "+type(e).__name__; ex.setdefault(r,[]).append(bytes(b[max(0,j-30):j+20]))
    c[r]+=1
line("one letter put wrong:",dict(c)); [line("  ",k,len(v),v[:3]) for k,v in ex.items()]
one("["*200000,"deep"); line("deep nest",dict(c))
# the leaving model itself, at a file whose log marks are empty
for lab,f in (("marks empty",lambda d:(d.pop("log_end",None),d.__setitem__("log_marks",[[]]))),("lines without end",lambda d:d.__setitem__("log_end",{"lines":float("inf"),"digest":"x"}))):
    d=copy.deepcopy(D); f(d); t2=folder(); B,b=game(t2,ORD[0]); (t2/"saves").mkdir(); (t2/"saves/freesail-seed7-tick60.json").write_text(json.dumps(d))
    try: r=clean(b["officer"].serve("opt_out",{"final":True}),t2)[:160]
    except BaseException as e: r="RAISED "+type(e).__name__+str(e)[:80]
    line("## the model leaves for good,",lab,"|",r,"|",B.world.agents[OF].agent.state,files(t2),told(B,t2))
```
