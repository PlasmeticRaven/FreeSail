# VERDICT 89: package 151's `c3f756b24`, the delta from `abb550de2`

**NOT YET, by two musts.** Both are on the trunk's saves with the first ship already gone down. My must of VERDICT-81 is closed.

Read: 2d394e6bb, 4ed4f1bd4, 18defbe10, 2aa56e710 and c3f756b24. "The trunk" below is 91a074bc2, the ninth merge, which lies under this hash; its own code made every older save here. OBSERVED is what I played, by stand-in models; READ is what I have from the code alone.

## Must 1: with him in her launch, the older save no longer opens by its checkpoint

OBSERVED. She founders at tick 1000 with him in the launch. Saved by the trunk in the launch, and again after he was hoisted in and had left once more; each with and without a model as her officer of the watch: four saves.

| | the trunk | here |
|---|---|---|
| how it opens | by its checkpoint | the checkpoint is refused: "the log it holds has not the digest it was written with" |
| what he gets | the game as he left it | a replay under this build's rules, which "parted from the game as it was played" from about her end |
| her officer of the watch | held | still held, and silent, though she is gone |
| played on and saved, with that officer | replays by both roads | by the transcript it does not |

WHY. The giving up at the load writes the launch's own line, "The Amazon has gone down ...", and the launch is the ship followed. `read_checkpoint` does that before `load_report` holds the log to the checkpoint's digest. The package's test calls `read_checkpoint`, so it does not see the refusal.

LEAST MEND, tried in a scratch copy: call `_first_hull_given_up` in `load_report` once the digest has been checked, and take it out of `give_what_is_missing`. Three of the four saves opened there, all by checkpoint. She is given up once, her officer is stood down with the approved reason, and the game played on and saved replays by both roads. A second load gives up nothing more. I ran no tests on it. A test should go through `load_report`.

## Must 2: saved after he was hoisted in again to the sunk ship

OBSERVED. The trunk let him pull back and be hoisted in to a ship gone down. Such a save, with a model aboard and without, opens by its checkpoint. But she is then the hull followed, so nothing is given up and no input is written.
- **Played on and saved, it replays by neither road.** The replay gives her up at his first leaving, where the play had him aboard again. On the trunk the same save, played on, replays by both.
- **When he leaves her again she is still not given up** (fifteen minutes played). READ: her vessel is off the sea's list by then, and `release_done` looks only there. That is as the trunk leaves it.

I have tried no mend. It wants an input at the load for this case too, until which a replay holds her, and her giving up when he leaves her.

## What is right

- **My must of VERDICT-81 (OBSERVED).** A director who stands by until eight bells has a turn at each eight bells after her end, and one until six bells at each six bells. Both roads replay to the play's log.
- **"Until noon", which the package did not try (OBSERVED).** The director is woken at the next eight bells, as a wait for any event is. One wrong word: first in the list.
- **The model is told in the owner's words, to the letter (OBSERVED).** "The station is released: stood down by the world: the Amazon has gone down. The game is saved; nothing more is asked of you here." Sixteen plays by the bridge with its call waiting: it is the first thing read, and each later call gives the same answer. By the runner's loop it is the door's last line, and the model is not asked again, as with every stand-down there. The sentence that was taken out was read nowhere.
- **Gone and not foundered (READ):** no station is stood down and nothing is told.
- **The new input, where it is reached (OBSERVED).** A trunk save in which she sank while he commanded another ship opens by its checkpoint, gives her up once, and replays by both roads. This build's save of that game opens by checkpoint, by journal, and as another build's, with the play's log each time. No second giving up.
- **He aboard her as she sank, a trunk save (OBSERVED).** Nothing changes while he stays. She goes when he has left her, and both roads replay.

## The rest: a list, holding nothing

- At noon the director waiting for it is told "eight bells, and noon has not come". Her noon is a line of her navigator's, who is gone with her. With the ship afloat the same wait ends with "noon".
- A game that holds the new input, opened `--until` a moment between her end and that input, stays "held" for good: she is not given up as it is played on, and its own save does not replay. Opened at the input or after, it is right.
- `_first_hull_given_up` passes over any error in silence, so a save it fails on would open unmended with no word.

## What ran

Python 3.11, Linux, stand-ins only; no real agent program, model or client was started. `test_first_hull_gone`, `test_ship_lost_in_the_replay`, `test_gained_since_october`, `test_ship_changed`, `test_director`, slow in: 180 passed.

## Not checked

The long suite. Player B's must and the boats, the quays and the coxswain in play, which are player B's. The boat cast adrift alongside (read only). A model in a boat (carried fault 657). The harbour's own process.

## The probe of both musts

The set-up is the first block of VERDICT-81's probes, kept as `w0.py`. `make` on the trunk, `open` on each.

```python
exec(open(__file__.rsplit("/",1)[0]+"/w0.py").read())
import shutil
from freesail.world.knowledge import players_person
MODE,OUT=sys.argv[2],pathlib.Path(sys.argv[3]); OUT.mkdir(parents=True,exist_ok=True)
ONLY=sys.argv[4:] 
LEAVE=("go to the boat","out oars","give way","steer north")
def where(w):
    p=players_person(w); fh=w.first_hull
    return dict(tick=w.clock.tick,he=str(getattr(p,"hull",None)),followed=str(w.followed),gone=bool(fh.__dict__.get("gone_from_the_sea")),inputs=[(e["tick"]) for e in w.inputs if "first_hull_given_up" in e],held=[(i,k) for i,h in w.hulls.items() for k,x in (h.__dict__.get("agents") or {}).items() if not x.agent.released])
def put(w,n): replay.save_to_file(w,OUT/f"{n}.json"); print(n,where(w),flush=True)
if MODE=="make":
    for model in (0,1):
        g,w,bs=new(("officer",) if model else (),sink=1000,leave=False)
        for o in LEAVE: w.submit(o)
        g.driver.tick(1400-w.clock.tick); put(w,f"m{model}-in_launch")
        e=w.submit("come alongside"); g.driver.tick(1200); put(w,f"m{model}-hoisted")
        for o in LEAVE: e=w.submit(o)
        print("   leaves again:",e.text[:90]); g.driver.tick(400); put(w,f"m{model}-left_again")
    g,w,bs=new(("officer",),sink=1000,leave=False); g.driver.tick(1300-w.clock.tick); put(w,"aboard_as_she_sank")
else:
    AT[0]=1000
    for f in sorted(OUT.glob("*.json")):
        if ONLY and f.stem not in ONLY: continue
        for then in ("stays","leaves"):
            t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(f,t/f.name); shutil.copy(f.with_suffix(".checkpoint"),t/(f.stem+".checkpoint"))
            try:
                w,rep=replay.load_report(t/f.name,ship_factory); a=where(w); w.run(200)
                said=[]
                for o in (LEAVE if then=="leaves" else ("come alongside",)): said.append(w.submit(o).text[:60])
                w.run(900); print("==",f.stem,then,rep.how,a,"\n   on:",where(w),said[-1],[(x.tick,x.text[:130]) for h in w.hulls.values() for x in h.log.all() if x.kind in("agent.stopped","boat.ship_gone") and x.tick>=1000][:4])
                print("   its save replays:",roads(w))
                # again through a checkpoint: given up twice?
                replay.save_to_file(w,t/"again.json"); w2,_=replay.load_report(t/"again.json",ship_factory); w2.run(300); print("   a second load:",where(w2),[x[0] if isinstance(x,tuple) else x for x in roads(w2)],flush=True)
            except Exception as e: print(f.stem,then,"RAISED",type(e).__name__,str(e)[:300],flush=True)
```
