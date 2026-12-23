# The code's reader on d866d3ab, 8ae65fbc and 91668d57

23 December 2026. Run in worktrees of my own at the stage's head (670677b4), at 91668d57, d866d3ab and da224d45. Nothing written in wtOff3.
"Observed" means I ran it. "By reading" means I did not.

| Commit | Verdict |
|---|---|
| d866d3ab, the books and the yards on the list | PASS |
| 8ae65fbc, a save asked within a second | PASS WITH FINDINGS |
| 91668d57, each save named once | PASS WITH FINDINGS |

No must. My D1 and D2 on da224d45 are cured.

## 8ae65fbc: PASS WITH FINDINGS

**D1 and D2 are cured (observed).** In each case a model left by its own reply, inside the second. I then compared the whole game with the one loaded from the checkpoint: every value reachable from the World (140,000 to 246,000 of them), the navigation, the ground tracks and the stations' own records included. Left out were the chart, the models, the ship's hooks and the save callbacks, the log's listeners, the build stamps and cached views.

| Who left | Compared at +0, 1, 60, 900 and 2,400 s |
|---|---|
| a consort's captain, the master of the first ship seated | no difference |
| the first of two consorts, the second's second still to come | no difference |
| the player's officer, the master sampled in the same second | no difference; the master's reply of that second is in both |

With the drivers following the consort, her own model's leaving and then the first ship's also gave checkpoints that opened, under the game's seed. The consort's had no difference at 0 and 600 s. The first ship's differed at 0 s in one derived word, a vessel's `sail_state`, and in nothing at 600 s. I got the same difference on d866d3ab from a save made between seconds, so it is older than this.

**F1. SHOULD (observed). A saves folder that cannot be made still stops the clock for good.**
`Desk._save_the_game` calls `mkdir` before `when_whole`, so inside the second. With a file standing where the folder's parent should be, a model's leaving raised NotADirectoryError out of the tick, and `World.fault` was set. The commit says a disk that will not take the save stops no clock. That is true of the write, and not of the folder. It does the same on d866d3ab, so it is older; the cure is to make the folder inside the write.

**F2. SHOULD (observed; your ruling of today is on this ground).** When the write fails at the second's end, only the error stream says so ("Not done at the second's end: ..."). It does not pass through the desk's `say`. The log and the model have already been told that the game is saved, and `last_save` and the seat's list hold a path nothing wrote.
On d866d3ab the same failure rose out of the tick and stopped the clock (observed), so this is better than it was.

**F3. Where a failure BETWEEN seconds lands (observed), for fault 297.** `stand down the officer` typed at the server's driver raised the OSError out of `Driver.submit`. The station was already released, its line already said "The game is saved", nothing was written and the clock was not stopped. The desk catches it only for a station left in a stopped game (by reading).

**F4. MAY (observed; reported mended on the builder's branch). A tick of the same World inside its own second.** Planted: what was asked before the inner tick is kept and done at the outer's end, so the outer list is not lost. What is asked after it is done at once, in the middle of the outer second. By reading I found no caller that does this: another hull's tick returns before the list is made, and world orders are tried on a copy.

**F5. MAY (observed). An interrupt inside a `do`.** The rest of the list is dropped. In a second that also faults, the KeyboardInterrupt goes up in place of the fault's error, which stays as its context. `World.fault` still names the first error. In a whole second no fault is recorded and the clock runs on. A half-written file is then possible (fault 162's ground).

**F6. MAY (observed). The 900-second comparison would not see a mid-second write.** With the save written at once, the name and the followed hull being right, the "a consort, 900" and "the first ship, 900" cases pass: they compare place, heading and log. The case with the first ship's captain speaking fails, and so does 91668d57's, so the tests as a whole do catch it. Adding each ship's reckoning would make the long cases do their work. No case holds D2's second station's reply.

**F7. MAY (observed). Three of the new tests fail on d866d3ab for the missing `save_name`**, an AttributeError, before anything they are about. I did not run them on da224d45. The plant above is the better evidence.

**`when_whole`, the rest (observed unless marked):**
- The World hashes and compares by identity and takes a weak reference. The list was empty after every trial.
- A trial copy taken within the second has no list of its own, does its own things at once, and runs on without touching the World's.
- Another World ticked within the second kept its own time.
- A `do` that asks again is done at once. One that raises does not stop the next.
- 142 askings from a second thread, with no lock, over 400 seconds were all done. By reading there is still a gap: asked after the list is run and before the caller holds it, a thing would be lost. The server, the desk and the console all hold the driver's lock, so I found no road to it.

**The second that faults (observed).** The list runs after the record has been put back. The save written is of the last whole second, has no checkpoint, loads by its journal, and has the World's log digest. A `do` that fails does not change the fault raised. As `core/fault.py` already says of such saves, the model that left in that second is at its station again in the load.

**What reads the path early (by reading).** Agreed with the builder: `seat.saves` is read at a game's end alone, and `last_save` by nothing. The model is told in its reply, before the write; the window is told after it, with the right digest.

**A plain game (observed).** Saves by `save_to_file` and by the server's driver, on d866d3ab and on 91668d57, differ in the salt, the build stamps and my path, and in nothing else in the JSON. The checkpoint bodies are of one length, and after the path is made the same 44 bytes differ, the first of them in the build stamp. I did not run the console's own save command; by reading it takes the same road.

**Determinism (observed).** Two games with a leaving in them reached the same digests on d866d3ab and on 91668d57, at 3,481 s (both ships) and at 3,961 s.

## 91668d57: PASS WITH FINDINGS

The names once: its test fails with the mend taken out and passes with it (observed). The unfinished second's test fails with the save written at once (observed).

**G1. MAY (observed). That save's name is a second ahead of the game in it**: `tick600.json` holds a game that ends at 599. It loads, and the window's line gives the right digest.

**G2. SHOULD (by reading). `core/fault.py`'s head is out of date.** It still says a save asked inside the broken second "ends at the broken second" and "Nothing is promised here of how it loads" (fault 236). It now ends at the last whole one, and a test promises that it loads. Fault 236 should be looked at again.

## d866d3ab: PASS

- The census, run whole at the stage's head: 341 names in the census, 341 in the list, exit 0 (observed). I did not run `--write`.
- By reading, `Book`, `Books` and `_Rig` are only data: strings, numbers, lists, and the ship's own spars and sails. None has a hook that runs on being read; `_Rig`'s work is in `__init__`, which reading does not call.
- Truth 7-606's two new cases fail on da224d45, each naming exactly the missing names, and pass on the commit. The two new tests of taking up and going on also fail there, with the loader's own refusal (all observed).
- `report.checkpoint` is now what the two older tests say (by reading).

## What the messages do not say

- 8ae65fbc: a write that failed within a second used to stop the clock and now does not (observed on both).
- 8ae65fbc: the console's watcher names its file by the game's seed even when another ship is followed (by reading).

## Run, and not checked

At the stage's head, fast tier, all passed, exit 0: test_between_hulls, test_clock_fault and test_console (89); test_checkpoint, test_agent_api, test_replay and test_world (91); test_harbour (68); truth 7-606's book, yards, kin and wardroom cases (4). Slow tests were left out.

Not run: the whole suite, Windows, a browser, a real model or an agent program. No saved game of the owner's was opened and nothing was pushed.
Not tried: a really full disk, a holder killed or taken in a prize within the second, a leaving through the HTTP desk while the clock runs in its own thread.
