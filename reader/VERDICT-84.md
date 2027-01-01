# Verdict 84: package 149 brought to the trunk, `924d97a50`: truth 7-901, the saves, and 449

**PASS.** No must in what was mine. **Truth 7-901 passes, by name.**

Read on Python 3.11 against the trunk's eighth merge beneath it (`1aeac071f`, "the trunk" below). No model and no command-line agent program was started; the stations of truth 7-901 are the test's own stand-ins. OBSERVED is what I ran; READ is what I only read. The play reader takes the fight and the pins.

## Truth 7-901, by name

`test_truth_7_901_a_strike_between_two_ticks_comes_after_the_broadside_of_its_tick`: **PASS.**

- **What it protects:** a station strikes her colours between two ticks, in the tick of the enemy's broadside. The replay must give that strike after the broadside of its tick, so that the one broadside more that was fired in play is fired in the replay too, and both logs and the whole state come out as played.
- **No assertion is changed (READ, in the diff).** The scene's end is now 1800 where it was 1860; a switch for double shot is added for another test and is off here.
- **It still holds all of that (OBSERVED).** The strike is at 1620 (the trunk: 1680), in the tick of a broadside; the broadside more, and our sight of her colours down, at 1680 (1740); then two minutes more to the end, as before.
- **Ending it there hides nothing new (OBSERVED).** I ran the scene on past possession on both trees. The replay parts there on the trunk (ended at 1920 and at 1980) as it does here (at 1860 and at 1920). That is carried fault 504, which is not this package's, and the old end stood before it for the same reason.

## The saves (OBSERVED)

1. **A fight saved in the middle, double shot loaded: right by all roads.** The first action, her captain fighting her and "double shot the guns" ordered. Saved at five moments: just ordered; after one double-shotted broadside; after three, six and twelve. Two more with round shot. Each opened by its checkpoint and by its journal, and replayed by the transcript and by the acts, then played on 15 minutes: 28 of 28 as played. In the saves the guns stand loaded with double shot.
2. **Older saves with a fight in them: they open.** Six of the trunk's, by the same roads. By the checkpoint the game is as it was saved, and goes on under the new rule of who is hurt. By the journal the fight is another from the first hurt that differs, and the load says so in words: written by another build, and between which ticks it parted. That is the change intended. The missing key `double` troubles nothing.
3. **An older copy opening a save made here:** it opens, by the checkpoint and by the journal. It loads round shot from there on, as it always read that order.

## 449, through the settings file (OBSERVED)

- A wait of `abc`, `50 seconds`, `-5`, `true`, not-a-number or a number beyond all numbers: refused in words that name the setting and the game's own 50. The harbour's page opens, its settings answer carries the same words, and the file is not touched. On the trunk the entries failed with "could not convert string to float", or `-5` and `true` went into the client's command.
- Empty, `0`, `"150"`, `90.5`: taken as the report says.

## What ran

- `test_settings`: 95 passed.
- `test_replies_placed` and `test_casualties_149`, slow in, three workers: **136 passed**.

## Shoulds and edges

- Where the wait in the file is bad, the whole file is now refused at the start, so the game begins with its own settings for everything (the places of saves and of consent records, the port), with the words said (READ, `freesail/__main__.py`). It is how any other bad field is treated; before, a bad wait spoilt the desktop's entries alone.

## Not checked

The rule of who is hurt, the pins and seed 1, double shot's worth, the primer's words: the play reader's. Windows; the whole suite.

## The probes

Run from the tree read, each under a time limit; the first argument is the tree.

```python
# the saves (make or open, and the folder)
# make: saves of plays; open: each save by its checkpoint, its journal, and both replays, played on
import sys,json,shutil,pathlib,tempfile,time
TREE,MODE,OUT=sys.argv[1],sys.argv[2],pathlib.Path(sys.argv[3]); sys.path.insert(0,TREE); sys.path.insert(0,TREE+"/tests")
from test_harbour import Port,PageClient
from freesail.core import replay
from freesail.api.session import ship_factory
ROWS=lambda w:[(e.tick,e.kind,e.text) for e in w.log.all()]
def finishes(w):
    o={}
    for v in [w,*[h for k,h in w.hulls.items() if h is not w]]:
        sh=getattr(v,"ship",None); sp=getattr(sh,"spec",None); a=getattr(sp,"armament",None)
        if a: f=getattr(sh,"fit_spec",None); o[str(len(o))+" "+sp.source.split("/")[-1]]=(getattr(f,"name",None),getattr(f,"carriages","no such word") )
    return o
PLAYS={f"double-{k}":("first-action",[("the signals",1000),("double shot the guns",k-1000)]) for k in (1060,1210,1330,1530,2010)}|{f"round-{k}":("first-action",[("load with round shot",k)]) for k in (1530,2010)}
if MODE=="make":
    OUT.mkdir(parents=True,exist_ok=True)
    for n,(sc,orders) in PLAYS.items():
        p=Port(pathlib.Path(tempfile.mkdtemp()))
        with PageClient(p.app) as c:
            r=c.post("/api/harbour/start",json={"scenario":f"data/scenarios/{sc}.yaml"}); assert r.status_code==200,r.text; w=p.driver.world
            for o,t in orders:
                with p.driver.lock: e=w.submit(o); w.run(t)
                print("  ",n,"|",o,"|",str(getattr(e,"text",e))[:90])
            with p.driver.lock:
                replay.save_to_file(w,OUT/f"{n}.json"); d0=w.log.digest(); rows=ROWS(w); w.run(900); json.dump([d0,rows,w.log.digest(),ROWS(w)],open(OUT/f"{n}.log","w"))
            dbl=[x for x in rows if "double" in x[2]]; print("   double lines",len(dbl),dbl[-1:],"| loaded now",[str(getattr(q.loaded,"value",q.loaded)) for q in w.ship.guns.values()][:6]); g=[x for x in rows if x[1].startswith(("gun","combat","fire","hull.","battle"))]; print(n,"tick",rows[-1][0],"rows",len(rows),"of guns",len(g),"finish",finishes(w),flush=True)
else:
    OUT2=pathlib.Path(sys.argv[4]) if len(sys.argv)>4 else None
    for f in sorted(OUT.glob("*.json")):
        d0,rows,d1,rows1=json.load(open(OUT/(f.stem+".log"))); rows1=[tuple(x) for x in rows1]; res={}
        for road in ("checkpoint","journal",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(f,t/f.name)
            if road=="checkpoint": shutil.copy(f.with_suffix(".checkpoint"),t/(f.stem+".checkpoint"))
            try:
                if road in("checkpoint","journal"): w,rep=replay.load_report(t/f.name,ship_factory); how,words=rep.how,[x[:200] for x in rep.words]+([rep.checkpoint[:200]] if road=="checkpoint" and rep.checkpoint else [])
                else: w=replay.replay(replay.load_file(t/f.name),ship_factory,road=road); how,words="replay",[]
                a=w.log.digest()==d0; fin=finishes(w)
                if OUT2 is not None and road=="checkpoint": OUT2.mkdir(exist_ok=True,parents=True); replay.save_to_file(w,OUT2/f.name)
                dg=w.log.digest(); rw=ROWS(w); w.run(900); b=w.log.digest()==d1; R=ROWS(w); dif=next(((x,y) for x,y in zip(rows1,R) if x!=y),None)
                if OUT2 is not None and road=="checkpoint": json.dump([dg,rw,w.log.digest(),R],open(OUT2/(f.stem+".log"),"w"))
                print(f.stem,"|",road,"->",how,"| at the save",a,"| ten minutes on",b,dif and [str(z)[:160] for z in dif] or "","|",fin,words,flush=True)
            except Exception as e: print(f.stem,"|",road,"RAISED",type(e).__name__,str(e)[:300],flush=True)

# truth 7-901's scene, and past possession (the ticks it ends at)
import sys; sys.path[:0]=[sys.argv[1],sys.argv[1]+"/tests"]
from test_replies_placed import strike_scene,save_and_load,lines
import pathlib,tempfile,inspect
for ticks in (int(x) for x in sys.argv[2:]):
    w,r,s=strike_scene(ticks); fired=[e.tick for e in w.log if e.kind=="action.fired"]; seen=[e.tick for e in w.log if e.kind=="action.enemy_struck"]; poss=[(e.tick,e.kind) for e in (*w.log,*r.log) if "possess" in e.kind or "possession" in e.text.lower() or "prize" in e.kind]
    l,rep,_=save_and_load(w,pathlib.Path(tempfile.mkdtemp()),"s.json"); print("end",ticks,"| struck",s,"in fired",s in fired,"| after",[t for t in fired if t>s],"| seen struck",seen,"| possession",poss[:2],"| replay same",lines(l)==lines(w),lines(l.hulls[r.id])==lines(r),l.state()==w.state(),flush=True)

# 449
import sys,json,pathlib,tempfile,yaml
sys.path.insert(0,sys.argv[1]); sys.path.insert(0,sys.argv[1]+"/tests")
from test_harbour import Port,PageClient
from freesail import settings as S
for said in ("abc","50 seconds",-5,True,float("nan"),0,"","150",90.5,None,10**400):
    p=Port(pathlib.Path(tempfile.mkdtemp())); raw=p.settings_path.read_text(); d=json.loads(raw) if raw.lstrip().startswith("{") else yaml.safe_load(raw); d["doors"]["desktop"]["wait"]=said
    p.settings_path.write_text(json.dumps(d) if raw.lstrip().startswith("{") else yaml.safe_dump(d)); before=p.settings_path.read_bytes()
    with PageClient(p.app) as c:
        out=[]
        for m,u in (("get","/harbour"),("get","/api/harbour/state"),("get","/api/harbour/settings"),("get","/api/harbour/desktop")):
            r=getattr(c,m)(u); out.append((u.split("/")[-1],r.status_code,(r.json().get("detail") or r.json().get("error") or r.json().get("settings_error") or "")[:150] if "json" in r.headers.get("content-type","") and isinstance(r.json(),dict) else ""))
    try: w=S.load_settings(p.settings_path); e=S.desktop_entry("captain",w,"http://localhost:8001")["args"][-2:]
    except Exception as x: e=type(x).__name__+": "+str(x)[:200]
    print(str(said)[:12],"|",e,"|",out,"| file untouched",p.settings_path.read_bytes()==before,flush=True)
```
