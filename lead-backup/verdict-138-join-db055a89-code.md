# Package 138's join with the trunk and what stands on it (tip db055a89), the code side; and f611e0a6 as a delta

**VERDICT: PASS WITH FINDINGS. No must. For db055a89: two shoulds, four mays. For f611e0a6: no must, no should, one may.**

Read at the stage b05246d8 (tree 610af186) and, for the delta, at 8f75a3c5 (tree 568cf36c), in worktrees of my own. "Observed" is a run of mine; "by reading" is not.

## MUST

None.

## SHOULD

**S1. A leaving that itself fails is lost whole, by one fault and not two (observed). Not made by this join; it is the hole left beside carried fault 302.**
`Harness.leave` (freesail/agents/harness.py) writes its note and its log line before `_release` keeps the leaving. Where either raises in the model's own turn, the second breaks because of it. `fault._own_leavings` (freesail/core/fault.py) looks only at `h.agent.leavings`, finds none, and has nothing to make again.
I made the note, and then the log line, raise at an `opt_out` with `final`. Both gave the same: the stopped game has the model unreleased with no leaving, `seating(...).ok` is True, the save loads with it held and seatable, and the fault's account does not speak of the leaving. The model did say it was going for good, and the reply that said so is struck with the second.
It takes a bug in the leaving's own road, and I know of none today. But the owner's ruling is that leaving for good holds, and the report's words "it takes two faults in one second" do not cover this. Record it at the least; a mend would read the struck reply (`leaving_in`), as `left_out._for_good_in` does already.

**S2. A leaving's save that fails inside a second is told to nobody by name (observed; the open part of carried fault 297, now also the terminal's).**
With no room on the disk, the only word is on the server's error stream: "Not done at the second's end: OSError: [Errno 28] No space left on device" (freesail/core/world.py, `tick`). It names neither a save nor a file.
- At the desk: `say` is not called, `last_save` names a file that is not there, and the ship's log says "the game is saved". By reading, `seat.saves` lists it too, since `_saver` appends the path before anything is written.
- At the terminal (`run_interactive`): "The station is released", exit 3, and no file at all. That door has no later save, so the game is gone.
The clock is rightly not stopped, and this is the trunk's behaviour, so it is no fault of the join. The builder's refusal "the older save stands" now ends in the same line. Say "the save FILE could not be written: why", through the door's own `say`, when 297 is mended.

## MAY

- **Y1.** `World.tick`'s loop over what waits catches `Exception` only. A Ctrl-C while the first is being written drops the rest, and nothing says so (observed: the mark is off, the World is whole and goes on, the second waiter is never called).
- **Y2.** `then` is called in the same step as the write (freesail/core/replay.py, `save_to_file`). If the telling raises, the line says "Not done" of a save that was written. By reading.
- **Y3.** The three changed tests of test_station_saves.py are strong only between them: with the oldest fault planted (P2 below), the cases of "leaves the game played" where the station's ship is the followed one pass. The two where it is not both fail. Keep all four in the slow tier, and do not thin them to one.
- **Y4.** Over an older save, a death between the two moves leaves a new save that a build which would not replay it unasked loads only when asked. This is known (Report-CarriedFault162, S1), and the join does not change it.

## The seven questions

**1. The joins git made. Nothing lost, doubled or left calling what is gone.**
- For each merge and each side I listed every def, class, method and module or class name removed since the merge base (97fadf8a; e1ca9978 for the stage), and every identifier of four letters or more that a side dropped altogether. None is in the joined tree's Python.
- For all 15 files both sides changed in 94dda854, and the 5 in the stage, I looked for each side's added lines missing from the join and removed lines come back. The only losses are the saver's own text, rewritten by hand, and agent.py's docstring. The stage's merge has none, and its remerge diff is empty.
- I looked at the call sites of the functions whose arguments changed (`save_to_file`, `log_checks`, `stopped`, `note_parting`, `_give`, `_missing_hulls`, `graph_of`, `snapshot`), and none is out of step.
- `STATION_ACTORS` has no use left. The wrong join in test_knowledge is the only one I know of; its mended test passes in all its cases (observed).

**2. The saver.** All of these write beside the name and move into place, with the older pair kept.

| Door | Function | Waits for the second's end |
|---|---|---|
| the page's `save` | `Driver._save` -> `save_and_say` | no; it holds the lock the ticks run under |
| the prompt's `save` | `save_and_say` | no; between ticks |
| the desk's two savers | `_save_in` -> `save_to_file` | yes |
| the prompt's watcher | `save_to_file` | yes |
| the terminal: a leaving, a call's end, a stop | `save_to_file` | yes (the last two are between ticks) |
| the harbour's end | each seat's own saver, by a stand-down | yes (between ticks) |
| the page's download | `World.save()`, no file | holds the lock |
| no saver at all | `World.save()` in memory | no; no file |

- The guard writes no save of its own at a stop. A leaving's save asked in that second is written once the second is out of the record.
- I found no door left that writes half a second, and none that can leave no save where there was one (Y4 is the nearest). With the disk full over an older pair, the pair was byte for byte the same (observed).

**3. The mark.** So. In a waiter the mark is off, the tick is the whole one, and a waiter that asks again is done at once and in its place. One that raises is said on the error stream and the next is still done; the clock goes on (all observed). A Ctrl-C is Y1. With the mark taken off after instead, all four cases of "leaves the game played" fail, and both "by a door" cases.

**4. The three changed tests. What each protected is still caught, and the new claim holds.** Eleven cases pass unplanted, and the four of "leaves the game played" pass together.

| Planted in the game | What fails |
|---|---|
| P1: a door's save written at once | "by a door", both; "leaves the game played" (the one case run) |
| P2: that, and a checkpoint of half a second with nothing said (the oldest fault) | "leaves the game played" where another ship is followed, both; all four of "no other road"; "a second short"; the breaking second's in test_stopped_saves |
| P3: "a second short" not said | "at once", both; "a second short" |
| P4: a checkpoint taken in the second although the game replays | only `test_a_save_inside_the_second_that_breaks_has_no_checkpoint` (test_stopped_saves) |

The first test did hold P4's words ("made in the middle of a second and has no checkpoint") and no longer does; test_stopped_saves holds them. So nothing protected is given up. "Whole, with its checkpoint, the same game by both roads" is compared log line by log line for each ship for half an hour after, and it is true.

**5. (a).** Without it the "older game" case fails for its reason: the release reads tick 25 and "left the game, for good", where it was tick 20 and "stood down by the door". The case with its acts in the record passes either way, as it should. "Else it changes nothing": so, by reading. The branch is reached only with no acts in the record, and STATIONED is still set wherever the release is absent or later than the last whole second; a reseat clears `released_tick`.

**6. db055a89.** Each of the three things is still caught (observed, one plant each): never said; said where it did not part; said where the save names no system. I searched the tests for real system and Python names and found no other used as "another"; those in test_settings, test_downloads and test_known_truths are arguments or notes.

**7. What the join changes that was not said.** Only that the terminal's failure inside a second is now a line on the error stream, as on the trunk, where on the builder's own branch it broke the second (S2). The words, the names and the save's form are as told.

## f611e0a6, READ AS A DELTA over db055a89

**Sound and small. No must, no should.**

- **What it writes, and who reads it.** `World.leavings_kept`, an existing key of the save, by the existing `keep_on_the_game`. Its readers are `barred`/`seating`, the answer to the question put again, `given_back`, and the load's `_leavings_not_there` and `held_to`. While the stopped game stands, the leaving is there twice, on the station and on the game. A load drops the second by its key wherever the station has it (the test's "one leaving, once"), and an answer given on the station is not asked for again (by reading).
- **Does a replay make the same world?** The kept leaving is not made by the replay but read from the save, so by either road the rule of seating answers alike (observed in the test). The log and the station's showing may differ, which are the two things left, below.
- **The tests.** Without the keeping, two cases fail, both "before anything" in an older game, at "the rule has a leaving". Without the dating, all sixteen fail (30 for 29), and so they do with the dating taken from the station alone or from the release's tick alone.
- **MAY, Z1.** The stamp is held by nothing: with `stamp=clock.stamp()` taken out, all eighteen pass. The refusal would then name a moment that never came in this game. One assert on `rule.left.stamp` would hold it.
- **The two things left.** Neither would be met without breaking the act by hand, by reading.
  - *Held at its station, though barred:* this needs `door_act` to fail before it writes its entry, which it does before anything else.
  - *Lines the stopped game's log had not:* this needs the note or the log line to fail the second time and not the first, for if it fails the first time there is no leaving to make again. That first case is S1, and it is the one that matters: the leaving is then not barred at all.
- Run at the delta's stage, slow tests too: test_leaving_in_a_broken_second and test_clock_fault, 118 passed, 1 skipped.

## What I ran

- **At b05246d8, fast tier, two workers:** test_station_saves, test_leaving_in_a_broken_second, test_leaving_for_good_holds, test_consort_leaving_saved, test_checkpoint, test_replies_placed, test_clock_fault, test_ship_not_there, test_conftest_lists, test_between_hulls: 220 passed, 1 skipped, 164 slow left out. Also test_save_in_place, 34 passed; the seated officer's of test_knowledge, 6 passed; and the slow cases named above.
- **THE MEMORY AT 22:23: IT WAS MINE.** The process the kernel killed (pid 32593, 11.8 GB) was a probe of mine whose scripted model answered without end. I count nothing from it. Its mended form was run again under a memory limit, and that is S2's desk result. My test run of that time kept both its workers and finished. One plant run going beside it was stopped by me and run again from its start. Another reader's run may have suffered by it.

## What I did not check

- The slow tier as a whole, any whole tier, and the 164 slow tests above but for those named.
- The ruling's commit bf972314 by play: I read it, and its fast tests pass. (b) and (c) I read; I planted nothing in them.
- The tests of the files the stage alone brings (the outside agent's door, the charts), the page in a browser, and any system but this one.
- A real full disk, or a real death in the middle of a save: mine were forced at `replay._written`.
