FAIL

# Package 138's tip, 7538b19e: the checkpoint's reader, third verdict

Read on the stage 693285f8, 22 December 2026. Python 3.11.18, Linux, four processors. OBSERVED: I ran it and saw it. INFERRED: read from the code. Plants and trial mends were in throwaway copies. The crafted checkpoints were made here, written by the game's own writer and read by its own loader, with harmless marks.

**Three musts, each with a small mend that I tried.** M1 and M2 are about the save a station leaves when it stands down: it loads now, and what loads is not right. M3 is a hole left in the fifth road's check. What the package set out to do is otherwise done: no true evolution is refused anything, and older saves with a ramp in flight play on the same.

## MUSTS

**M1. A station stood down and saved cannot be taken again after a load from the checkpoint.** OBSERVED. `freesail/core/replay.py`, `_Pickler`, its `Harness` branch; `freesail/agents/harness.py:2619`.
- The save is made while the harness is taking the reply that stands it down, so its mark `_sampling` ("a reply is being taken") is True. The checkpoint keeps it. Nothing clears it at the load, and `_poll` returns at once while it is set.
- *What I did:* a captain's station stood down by its own word, saved by the desk's saver, loaded, and taken again by another model through `reseat`. In 1,300 seconds the new model was asked:

| | The game never saved | Loaded from the checkpoint | Loaded by replay |
|---|---|---|---|
| stood down in its own turn, in a tick | 12 times | **never** | 10 times |
| its reply delivered by a door, between ticks | 10 times | **never** | 10 times |

- With a desk's door in the seat (`RemoteModel`) the sample is opened, but the door is not signalled: no signal before its first reply, where the game never saved gave 101 and the replay 201. A reply delivered all the same clears the mark, and it goes on. I did this with the model's class and not over a live socket.
- It is by itself on the first ship: no second ship is needed. Until fault 223 was mended these checkpoints were refused and the game was replayed, which hid it.
- *Least mend, tried:* in the `Harness` branch, `state["_sampling"] = state["_delivering"] = False`. With it the loaded game asks 10 times on both roads.

**M2. A save made inside a tick loads as another game, where the station's ship and the followed ship are not the same.** OBSERVED. `freesail/world/hulls.py:211` (`at_rest`), `freesail/agents/harness.py:5194` (`_save`).
- `at_rest` puts the right ship's names in place. It does not finish the second. A second ship's tick runs in the middle of the followed ship's, so what the followed ship had still to do in that second is not in the checkpoint, and the loaded game begins at the next second without it. On the hour that is a good deal.
- *What I did:* a captain on the second ship, the first followed, stood down at 11:00:00. The same game never saved, loaded from the checkpoint, and replayed from the save:

| | From the checkpoint | By replay |
|---|---|---|
| at once | "6 bells." is not in the first ship's log | the same as played |
| in the first hour | the heave of the log at 11:00:39 is never made | the same |
| at noon | the account is **eight cables** out by the observation, where it was one cable | the same |
| the second ship | her place in the hull's own field is 169 m behind, and her landmarks are raised a minute late | the same |

- The other way about, a station on the first ship with the second followed, the second ship's six bells are lost.
- With the station on the followed ship I saw no log part, over an hour (the first ship) and half an hour (the second). A graph taken at once had 13 differences against 6 by replay, and I did not trace each.
- Off the hour it is one second of the other ship's: no log parted in the four minutes I sailed, but her account and her hands' fatigue differ.
- *Is this worse than before?* For the second ship, yes: her checkpoint was refused, and the replay was exact.
- *Least mend, tried:* put the save off to the end of the tick. The World marks itself as ticking; `Harness._save` within a tick leaves its reason in a list, and the followed ship's tick makes those saves when it is done. In the same case the loaded game then has every line the played one has, an hour on. The one difference in the whole graph is bookkeeping of the act.
- The smaller way, if you want no list: inside a tick write the save and no checkpoint. The replay is right; I did not try this one.

**M3. The check lets a class through, and by it a saved expression changes the whole program.** OBSERVED. `freesail/evolutions/expr.py:314` (`of_a_ship`).
- It asks for the module of the thing's type. A class's type is `type`, of no module of the game, so a class of the game passes. A checkpoint may hold a class that is on the list, by its name.
- *What I did:* the class `World` put in the params of a jib being set, and a step whose `sets` names one of its figures. Loaded from the checkpoint, and sailed. The figure was changed on the class. A **new game** begun afterwards in the same program had it too, though nothing of the save was in it.
- *Least mend, tried:* refuse where `isinstance(obj, type)`. The set and the read are then refused, "World is no part of a ship".
- A surer form, not tried: say what is allowed and not what is refused: nothing, a mapping, a plain value, or an instance of a class of `freesail.ship`. That is all that any true evolution touches (below).

## SHOULDS

**S1. A false pair is still taken where the followed ship's log is the same in both games.** OBSERVED. `freesail/core/replay.py:1295`. Two games from one beginning, the first ship steered 100 in one and 200 in the other, the second ship followed. Her log is the same in both. With no digest in the headers, the second game's checkpoint loaded beside the first's save, and the order in it was "steer 200". The header's digest is looked for among all the ships' logs, and it is there. It wants a checkpoint of before the digest and files moved by hand, so it is small. *Least mend, not tried:* once the checkpoint is read, compare every ship's log in it with that ship's `log_end` in the save.

**S2. A crafted step can still stop the game with an error of the program.** OBSERVED. A `sets` on a mapping's own name raises AttributeError out of the tick, and a ramp begun with no start kept raises KeyError. `freesail/evolutions/runner.py:1762`, `:1777`, `:1817` catch neither. A crafted save spoils only itself by it. *Least mend:* catch both beside the others.

**S3. The file's name has the followed ship's seed, not the game's.** OBSERVED. `freesail/agents/remote.py`, `_saved_in`. With the second ship followed the file is "freesail-seed1981645795-tick361.json" for a game of seed 7. The name is all that is wrong. *Least mend:* name it by the save's own seed, the first ship's.

## 1. The fifth road

**Is every road through the one check?** INFERRED from every use of `expr` in the game, all in `runner.py`; the plants OBSERVED.
- A condition, a `via`, a value: read by `evaluate`, which checks at each dot. A `sets`: by `_assign`. A `ramp`: as it begins and at each second. All call the one function.
- Beside it the runner reads a few names fixed in the code (`id`, `state`, `is_set` and their like) and a mapping's keys. A sail's sheet angle is set through the trim. A saved name cannot choose any of them.
- So yes, but the check itself has the hole of M3.

**What would a true evolution be refused? Nothing.** OBSERVED. All 46 evolutions that are step lists, on 27 ships (every file in `data/ships`, and the tests' settee brig and lateen probes), on every sail, spar and line each applies to, both sides: 5,878 pieces of work, 50,692 expressions, and every name set or ramped. The check refused none. All they touch are spars, sails, lines, the ship's `dyn`, mappings and words. The scripted evolutions use no expression.

**A save from before with a ramp in flight.** OBSERVED. Made on the stage of the last reading and loaded on this one: yards bracing on the frigate, the three-decker and the polacre-of-war; a bowsprit being rigged in or reefed on the lugger, the cutter (twice) and the smack. All seven loaded from the checkpoint. After 600 seconds each log and every spar was as on the build before.

## 2. The pairs with no digest

OBSERVED:

| Followed | True pairs | False pair |
|---|---|---|
| the first ship | both taken | refused |
| the second ship | both taken | **taken**, where her log is the same in both (S1) |

The builder is right about my mend: it would have refused the true pair of the second row.

The doors' digest (my old S4) is mended: in all eight cases what the desk says is what the load prints. The file's name is mended where the first ship is followed (S3).

## 3. A save inside a tick

- **What it holds:** the World as far as that second has gone (M2), and the harness in the middle of its reply (M1).
- **Does it load from its checkpoint?** OBSERVED: yes, for a station on the followed ship and on another, whichever is followed, by the hull or by the World handed over, for a captain and for an officer.
- **"AttributeError: world" inside a tick.** OBSERVED: not so for a save on this stage, nor for a trial copy. It is still so for `checkpoint_bytes` handed a hull, inside a tick or out of one. That is the cause I gave in the first verdict, and the tick has no part in it. Nothing in the game calls it so now.

## 4. The seven errors

Each of the seven keeps fields of its own, and each is raised and caught. None is kept by a world: I searched for an error stored on a thing, and for a field hung on one from outside, and found only the harbour's own box. INFERRED.
- *Too narrow?* I found no way through. A field declared, a slot, a method, or kin of one that carries more: each is asked for. OBSERVED for the first two; the builder's tests have the others.
- *Too wide?* No. 28 errors are left off by kind, and each has nothing but its words.
- What no reading of a class can see: a plain error with a field hung on it where it is raised. I found none in the game.

## 5. Mine from before

| | |
|---|---|
| The fifth road | mended but for M3 |
| An error that carries more | **cured** |
| The pair with no digest | partly (S1) |
| The doors' digest and the file's name | the digest **cured**; the name partly (S3) |
| OldNotes' reason | **cured** |
| The machine's paths | fault 224, not looked at |

## What ran

`-p no:cacheprovider --slow`, on the stage:

| | |
|---|---|
| tests/test_slots.py | 13 passed |
| tests/test_station_saves.py | 10 passed |
| tests/test_checkpoint_rulings.py | 23 passed |
| tests/test_save_in_place.py | 38 passed |
| tests/test_evolutions.py | 97 passed |
| tests/test_checkpoint.py | 21 passed |

With my trial mends of all three musts in a copy: `test_station_saves`, `test_slots` and `test_evolutions` with their slow tests, 120 passed. No other suite was run on them.

Not run: either tier whole; `test_replies_placed`; faults 148 and 231, which are in the tip and were not given me. No command-line agent program was started, and none was on the path of any run.
