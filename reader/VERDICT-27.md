PASS WITH FINDINGS

# The officer's own orders at 74764ff9: the answer in a replay, and a save no fault shuts

Read and run on the stage be2adf28 (tree 935f03c9), Python 3.11. The old saves are real ones: mine, made on the trunk e4f77855, and the repository's three from the first station packages. No agent program was started and no model's API was called. My scripts are in `officer-27/`.

**No must.** My must of VERDICT-26 is closed. The new road opens the real save of 37d, and what the captain says after it is heard and kept. A game with no officer is the same to the last line. One should: a line of the load is not always so.

## SHOULD

**S1. "No leave the captain had given the officer of the watch stands" is also said where his GENERAL AUTHORITY stands.** (Run, on the save of 37d with "you may work the ship" given first.) `no_leave_at_load` ends what was told and named, and leaves the general authority, which was never in doubt. Then:
- the officer's reading says "has the captain's general authority to work the ship", and "wear ship" is judged his by it;
- his model is shown both, one after the other, in one sample: "The captain has given you his general authority to work the ship: ..." and "No leave the captain had given the officer of the watch stands: ... It is to be asked for again."

A captain who reads the load would think that nobody may wear ship, and the officer may. It needs a fault in the hearing, which nobody has yet seen, so I do not make it a must.
*Least mend, not tried:* say what ended ("Nothing the captain had told or allowed the officer by name stands: ..."), and where `a.general` is true add that the general authority still does.

## MAYS

1. Every save of the trunk in which an officer was told an order will say, when it is opened BY REPLAY after the merge, that its replay "parted" and is "another game's from the same beginning". In the save I looked at the first line to differ is only the new words: "... set the royals. *The officer of the watch may set the royals, by the captain's word.*" This is from the whole branch and not from these three commits, and by checkpoint nothing of it is said. It also answers what I left open in VERDICT-26, for that save.
2. "It was given before the station was last taken again" is said of any named leave with no line, once the station has been taken again. On a log cut by hand it can be said of one given after. I know no real save like that.
3. The player reads the fault by its name in the program: "(KeyError: 'a leave of no kind')". It is of use in a report and of none to a player; the lines after it tell him what to do.

## WHAT WAS ASKED

**(a) My must: closed.** My own scenes, opened again by both roads:

| saved on the trunk | at 535fc8af, by replay | here, by replay |
|---|---|---|
| "you may tack ship"; the model captain answers "No, do not tack ship" | may tack ship | may not |
| the same, the leave told | may tack ship | may not |
| the same, the player at the officer's station | may tack ship | may not |

Is it heard TWICE in a save of this build, which has it in the officer's own acts besides? No. In six games (the answer last of all, or followed by "belay that", "you may tack ship" or another order, at once or minutes later) the officer's words and leave are the same, entry for entry, in play, by checkpoint and by replay.
*On the test:* the builder is right. The four cases of the new test are played by scripted models, and the one line written by hand now has its words in the text.

**(b) By real saves.** I hold three that this build may not replay. A fault was forced in the hearing.

| | opened | officer | after |
|---|---|---|---|
| 37d (tick 5400), the officer seated with leave to take a fix; the fault at the door, and again part-way through | by checkpoint, both times | no leave stands; told so, and his model is shown it | "tell the officer to tack ship" and "you may wear ship" are heard. Run on, saved and opened again: both stand, the same digest, nothing said again |
| the Harpy's playtest | by checkpoint | the stations were let go; nobody is told anything | not tried |
| the cutter's playtest | by checkpoint | the same | not tried |

Two of the trunk's saves, which this build may replay, were replayed, and the load says why.
*Not held:* a real old save with an officer seated and many leaves; 37d has one. The repository's three playtest checkpoints of 1 October cannot be read by this build at all.

**(c) What is said, word for word.**
*It may not be replayed; to the player:*
> The checkpoint was written by another build (...) and is read by this one (...): the game goes on from where it was saved, under this build's rules.
> What the captain had told her officers could not be read (KeyError: 'a leave of no kind').
> No leave the captain had given the officer of the watch stands: it could not be read from this save. It is to be asked for again.

*To the officer:* the last line, the same.
*It may be replayed; to the player:*
> It was written by another build, and is replayed from its orders under this one's rules, its stations as they played, each order and word at its moment (...).
> Its checkpoint was not used: what the captain had told her officers could not be read (KeyError: 'a leave of no kind').
> Its replay parted from the game as it was played between ... and ... From there the Amazon's log is another game's from the same beginning.

*To the officer:* nothing, and rightly: his leave was heard in the replay.
Not so: S1. Hard to act on: the program's name for the fault. For the rest a player knows what to do: give the leave again.

**(d) No officer, no leave.** Games saved on the trunk of today (ab2e53e9), opened there and on the stage by both roads, and run on 300 s:

| | log and digest | the world, some 150,000 fields |
|---|---|---|
| nobody seated: words to an officer not there, two standing orders, a fix | the same, both roads | only the build's stamp and the folder's own paths differ |
| nobody seated: cleared for action, a tack tried, "you may tack ship" refused | the same, both roads | the same |
| an officer seated and no leave given | the same, both roads | only his leave's own fields are new. (By replay the stage goes by his acts, the save being another build's, where the trunk goes by his transcript; so I set the trunk by his acts beside it: 11 fields, all of the leave.) |
| an officer with leave | by checkpoint the same; by replay the words of leave are new in the log | not compared further |

What the load says differs only in naming the other build, which is so.

**(e) The shared core.** (Read.)
- `acts.give` has one caller, the replay of a save's acts (`core/replay.py`). The new step runs only for a line `agent.said`, from the captain, with a question and an asker, whose station somebody holds. It changes that station's words and leave, and writes nothing to the log.
- `load_report` is called by the console's `--load` and by `load`. The new branch runs only when the hearing has failed; a load that does not fail goes as before. The console prints the load's words as they are.
- `_officers_held` now serves both the hearing and the new road, with the same conditions as before: a ship of parts, a station that gives orders, not let go.
- A fault in the REPLAY itself, after one in the hearing, still ends the load, though the checkpoint could be opened. That is as before, and I know no such save.

**The mends undone, one at a time (`plants27.py`):**

| undone | caught by |
|---|---|
| the answer not heard in the replay | `test_an_answer_of_the_captains_is_heard_in_a_replay_...`, 3 of its 4 cases (the fourth has the leave either way) |
| the answer's words looked for in the line's data, where they are not | the same 3 |
| a refused replay shuts the save again | `test_a_fault_in_the_hearing_opens_a_save_that_may_not_be_replayed` |
| the officer not told; the player not told; the old leave left standing | the same test, each time |

**Tests run,** Python 3.11, 2 workers, fast tier: `test_knowledge.py`, `test_checkpoint.py`, `test_replay.py`, `test_captain.py`, `test_officer.py`: 275 passed. `ruff check .`: all checks passed.

## NOT CHECKED

- 915a20a7, the words: the other reader's. My own scenes and the tests pass with it.
- The slow tier, and the rest of the suite.
- The browser, and a load through a door: I called the loader itself.
- Saves outside the repository.
