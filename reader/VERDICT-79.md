# Verdict 79: the ships' guns, piece A, `e345b199c`: the saves' road alone

**PASS on the saves' road.** No must. No save is damaged and no replay parts because of this commit.

Read on Python 3.11. No model and no command-line agent program was started. OBSERVED is what I ran; READ is what I only read. I looked at nothing of the drawing.

## The builds and the saves

- **T**: the trunk beneath it (`93a9cc9c5`). **G**: `e345b199c`.
- **P**: the play copy (`66f163d51`). It is ahead of T by stage 17. **J**: today's trunk (`4b8f6e9bc`) joined with G; clean.
- On each build three games were played and saved with a checkpoint and a journal: a fight (the cutter against the Renard, guns firing), a frigate at quarters with her guns cast loose, and a quiet ten minutes with a tender.
- Each save was then opened by its checkpoint and by its journal alone, and replayed by the transcript and by the acts, and played on ten minutes. The log's digest was compared with the saving build's own, at the save and ten minutes on. No station was held by a model in any of them.

## Answers (all OBSERVED)

1. **Saves of the trunk and of the play copy open on it and play on to the same log.** T on G, 12 rows of 12. P on J, 12 of 12. The set's word is given from the ship's file and nothing is said of it.
2. **A save made on it opens on it again.** G on G and J on J, 12 of 12 each. So does an older save opened on it, saved again and opened once more: 12 of 12 each.
3. **No digest moves.** The three games played on T and on G give the same log line for line, and so do P and J. What does change: the build's rules stamp, as with any change of the rules' files, and a red set's pickle, which holds one more key. A set with plain carriages pickles as before (READ, with its test).
4. **A copy from before it opens a save made on it.** It does not refuse. T opened G's saves and P opened J's, 12 of 12 each, and played on to the same log. By the checkpoint it says in words that another build wrote it and that the game goes on under its own rules; by the journal, that it is replayed from its orders under them.

## One thing seen that is not this commit's

Across stage 17 itself the fight's journal does not replay to the same words: "She is engaging a cutter to starboard already" became "She is engaging a cutter (abeam to starboard, bearing SE by E, ...) to starboard already". The checkpoint opens and plays on as it was. The rows are the same with and without the guns (P's save on T as on G; T's save on P as on J). So an owner's fight saved before stage 17 and opened by its journal alone shows the new sentence. That is the trunk's own changed sentence, and nothing is asked of this hash.

## What ran

`test_carriages`, `test_bill_marines_and_flag`, `test_hull_brig`, `test_hull_cutter`, `test_hull_frigate`, `test_weigh_signals_checkpoint`, slow in, on G: **185 passed, 1 skipped**.

## Not checked

The drawing, the view and the page; `tools/gen_ships.py`; the other nine ships' files by a save of each; a save with a model's station; Windows; the whole suite.

## The probe

First argument the tree, then `make` or `open`, the folder of saves, and with `open` a folder for the saves made again.

```python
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
PLAYS={"fight":("first-action",[("beat to quarters",600),("chase the strange sail",900),("engage her to starboard",1500),("fire as they bear",900)]),
 "frigate at quarters":("encounter",[("beat to quarters",900),("fire the starboard main deck",120),("make sail",600)]),
 "peace":("tender",[("tack ship",600),("heave the log",900)])}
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
                replay.save_to_file(w,OUT/f"{n}.json"); d0=w.log.digest(); rows=ROWS(w); w.run(600); json.dump([d0,rows,w.log.digest(),ROWS(w)],open(OUT/f"{n}.log","w"))
            g=[x for x in rows if x[1].startswith(("gun","combat","fire","hull.","battle"))]; print(n,"tick",rows[-1][0],"rows",len(rows),"of guns",len(g),"finish",finishes(w),flush=True)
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
                dg=w.log.digest(); rw=ROWS(w); w.run(600); b=w.log.digest()==d1; R=ROWS(w); dif=next(((x,y) for x,y in zip(rows1,R) if x!=y),None)
                if OUT2 is not None and road=="checkpoint": json.dump([dg,rw,w.log.digest(),R],open(OUT2/(f.stem+".log"),"w"))
                print(f.stem,"|",road,"->",how,"| at the save",a,"| ten minutes on",b,dif and [str(z)[:160] for z in dif] or "","|",fin,words,flush=True)
            except Exception as e: print(f.stem,"|",road,"RAISED",type(e).__name__,str(e)[:300],flush=True)
```
