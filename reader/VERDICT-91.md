# VERDICT 91: package 151's `85cfece85`, above `c3f756b24`

**NOT YET, by one must, and it is a must by the lead's own word only:** an error in standing her stations down at the load of a player's save still passes in silence. No save of mine reaches it; I planted the error. Both my musts of VERDICT-89 are closed. One thing beside it wants doing BEFORE the merge: the fixtures hold paths of the machine that made them, and the repository is public.

Read: 85cfece85 whole, and 7e5b59ae4's game code. "The trunk" is 91a074bc2, the ninth merge, whose own code made my saves. OBSERVED is what I ran; READ is what I have from the code alone.

## The must: an error that passes in silence (OBSERVED, planted)

The lead's ruling: "the third I take as a must if an error there can still pass in silence at the load of a player's save".

The giving up itself is silent no longer: the `try` that hid it is gone, and an error there stops the load. But `_stations_end_with_her`, which it calls, still has `except Exception: pass` round each `stand_down`. I planted an error in three places of that call, on the trunk's save with an officer aboard her. Each time the save opened by its checkpoint and the load said nothing of it:

| the error is in | what is left |
|---|---|
| writing that the officer stood down | released, with no line in her log; the game's next save does not replay by the transcript |
| the release itself | the officer still held in a ship that is gone, never sampled |
| the save that follows a stand-down | nothing wrong in the game |

The comment there says the `try` is for "a station already released", but the line above it has passed over those, and `stand_down` returns at once for one. So it guards nothing I can find.

**Least mend (READ, not tried):** take that `try` away, and the one below it for the player's seat if the same holds. Or keep them, and have the load say in its words which station could not be stood down.

With it, a small thing: an error that does stop the load now reaches the console as a bare traceback, since it catches only refusals, `ValueError` and `OSError` (READ).

## (a) My own saves, all seven, and one more (OBSERVED)

Each was opened, played on both ways (he stays; he leaves), saved, replayed by transcript and by acts, and opened a second time.

- **In the launch, and hoisted in and left again; with an officer and without:** all four open by the checkpoint. She is given up once, at the load. The officer is stood down for the approved reason. Every replay is the play's.
- **Hoisted in again, with an officer and without:** they open by the checkpoint, and she is kept while he is aboard. When he leaves her she goes, and her officer with her. Every replay is the play's, before he leaves and after.
- **He aboard as she sank:** the same.
- **She sank while he commanded another ship:** given up once; right by checkpoint, by journal and as another build's.
- **A second load gives up nothing more** in any of them.
- Four of the games, played on and saved, then opened as another build's by the journal alone: the play's log in every ship.

Sixteen plays by the bridge: the model is still told in the approved words, to the letter.

## (b) The fixtures

- **They are what they are said to be (OBSERVED).** On the trunk's own tree both open by their checkpoint as that build's own; and their journals, replayed there with her end at tick 200, give the checkpoints' logs line for line.
- **No person, key, address or web link in them.** I read them as data, without opening them by the game. The classes they name are the game's, and Python's `deque`, `date`, `datetime` and `Random`.
- **BUT BOTH CHECKPOINTS HOLD PATHS OF THE MACHINE THAT MADE THEM:** the builder's temporary session folder, before `data/ports/...`, `data/people/...` and, in one, `data/evolutions/...`. The two `.json` files hold none. Nothing opens those paths when the save is loaded, played on ten minutes and saved.
- **It is no new thing in that folder, and the older ones are worse.** Ten of the twelve checkpoints there hold such paths, these two among them. Two older ones (`pre-75-bilander-eight-boat-called`, `pre-75-far-seventy-four`) hold a person's Windows account folder. That is for the owner to know; I do not repeat it here.
- **What I would do:** make these two again from a tree at a plain path before the merge, since a merged file stays in the history. I hold it no must: it harms no game.
- **Who reads them:** the two new tests, by `load_report`; and two older tests that take every file in the folder, by the game's own reader. Those pass.

## (c) The test given up: YES

`test_583_an_older_save_read_by_its_checkpoint_gives_her_up_and_replays_to_its_own_log` may go for `test_583_the_trunks_save_with_him_in_her_launch_opens_by_its_checkpoint` and `test_583_the_trunks_save_with_him_hoisted_in_to_her_again_keeps_her_until_he_leaves`.

- **Kept:** she is gone at the load; one input, at the load's tick; `come alongside` refused; played on, saved and replayed by both roads.
- **Stronger:** real saves of the trunk; the game's own load, which is where the fault was; every ship's log by the acts too, where the old test held only the launch's; a second load.
- **Weaker in two places.** The old test opened a game that holds the input as another build's, through the load; the new ones replay it directly. I played that (above) and it is right. And the old test compared where the game stands (`_stands`: who has the launch, whose boat she is) in the copy. The new ones compare every log and whether she is gone. The neighbours in the same file still compare `_stands` by both roads, for games with no such input. One line in `_replays_to_its_own_log` would have it back. I do not hold the yes for it.

## (d) The list of VERDICT-89 on this hash (OBSERVED)

1. **Noon told as not come:** still so.
2. **Opened `--until` a moment between her end and the input:** still so. She is held for good, and that game's save does not replay.
3. **An error passed over in silence:** the must above.

## What ran

Python 3.11, Linux, stand-ins only; no real agent program, model or client was started. `test_first_hull_gone`, `test_checkpoint_of_a_ship`, `test_checkpoint`, `test_gained_since_october`, `test_ship_lost_in_the_replay`, and truth 7-607 (every kept save loads from its checkpoint), slow in: 141 passed. No consent file is in the last commit.

## Not checked

The long suite. Player B's commit by play. The join b94f859fa. The harbour's page on a load that raises.

## The probes

The saves: the probe of VERDICT-89. The planted error:

```python
exec(open(__file__.rsplit("/",1)[0]+"/w0.py").read())
import shutil
from freesail.agents import harness
SRC=pathlib.Path(sys.argv[2]); AT[0]=1000
def boom(*a,**k): raise OSError("planted")
for where in ("_said_as_it_left","_release","_save"):
    t=pathlib.Path(tempfile.mkdtemp())
    for e in (".json",".checkpoint"): shutil.copy(SRC/("m1-in_launch"+e),t/("a"+e))
    old=getattr(harness.Harness,where); setattr(harness.Harness,where,boom)
    try: w,r=replay.load_report(t/"a.json",ship_factory)
    except Exception as e: print(where,"THE LOAD RAISES",repr(e)); continue
    finally: setattr(harness.Harness,where,old)
    h=next(iter(w.first_hull.agents.values())); w.run(200); print(where,"|",r.how,"| officer released",h.agent.released,"| said in her log",[e.text[:60] for e in w.first_hull.log.all() if e.kind=="agent.stopped"],"| said to the player",[x for x in r.words if "planted" in x or "stood" in x],"| replays",[x[:2] for x in roads(w)],flush=True)
```
