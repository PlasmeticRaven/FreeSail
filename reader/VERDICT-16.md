# The reader's sixteenth verdict: the officer of the watch's leave, the stations' side (4ac9d4d1)

Read and run on the stage 4bbab65d (tree 32bc9c80), beside the trunk e4f77855 and the gate a945f8c2. OBSERVED unless I say READ or INFERRED. No real agent program was started.

**PASS WITH FINDINGS: one must, one should, five mays.**

The rule holds through the page, the console and the captain's tools; through a save made on this build and loaded by either road, and saved again. **But leave the captain gave one officer now passes to the next one to take the station.** On the trunk a named leave lapsed there, and the log still says it did.

## MUST

**M1. The next officer inherits the last one's leave.** The captain says "you may tack ship", the officer is stood down, and another model takes the station, without the deck:

| | trunk | here |
|---|---|---|
| the log, as the new officer sits | "What the captain's word allowed lapsed with it: tack ship" | the same |
| the reading | no leave | "by the captain's word may tack ship" |
| the new officer orders "tack ship" | refused | **the order goes to the ship** |

"Tell the officer to set the royals" passes on in the same way. That one passed on at the trunk too. The general authority does lapse, as it should.

This breaks three things the game says: the officer's brief and the primer ("until … he leaves the station"), and the log's own line. It also falls under your measure: leave is kept that the game says is ended.

Cause (READ): three places clear `grants`, `allowances` and `general` when a station is left or taken again, and none clears the new `leaves`, `ordered`, `heard_upto` and `bidden`. They are `harness.py:4359`, `harness.py:5184` and `seat.py:437`.

Least mend: clear those four in the same three places, and `told` with them. I tried that in a copy: the new officer may do nothing in all three cases (told, named, general). Two things to add with it:
- **A test.** No test catches this fault: with it in place 456 tests pass, and with my trial mend the 44 tests of leave, grants and stand-downs pass too.
- **The log's line.** "What the captain's word allowed lapsed with it" lists named leaves only (`harness.py:5181`). A thing told lapses unsaid; it should be named too.

## SHOULD

**S1. A save made before this change can load with a leave the captain had taken back, and its two roads can disagree.** Saves made on the trunk, loaded here:

| the captain's words, in order | played here from the start | by checkpoint | by replay |
|---|---|---|---|
| "you may tack ship"; "tell the officer do not tack ship" | may not | **may tack** | **may tack** |
| "tell the officer to tack ship"; "you may not tack ship" | may not | **may tack** | may not |
| "tell … set the royals"; "you may tack ship"; "tell … belay that" | royals only | **tack only** | both |

- By checkpoint, the named leaves are read as if he spoke them before everything else, so a later "belay that" ends the wrong one (`reports.py:963`).
- By replay, the old game's journaled `grants` are laid back over the new ones. In the first case the log says "taken back" while the leave stands.
- "Keeps as leave a word the captain took back" is your measure for a must. I put it as a should because the old game itself held those leaves as standing: the first two are the trunk's own fault carried over, and no save made on this build does it. The call is yours.

Least mend: when an old checkpoint is loaded, let a told "do not" or "belay" end a named leave of the same order whatever the order they were given in. That errs towards less leave. Or say it in the notes as a known limit of old saves.

## MAY

1. **The general authority without the deck.** The refusal tells the officer to get the deck or a named leave. It does not say that he already has the general authority and that it waits only for the deck. The reading does say so.
2. **A consort's officer** is told two things in one breath: "the captain gives it with 'you have the deck' …; but her captain here goes by his own orders, and answers no question". Only the second is of use to him.
3. **A player who is captain** and answers by "tell the officer Yes." is not told that a bare yes is no leave. That note comes only by the `answer` tool.
4. **The words of a leave** read "may set (the royals)" in one place and "may set the royals" in another.
5. **The fourth plant below** wants a test.

## What you asked

**a. Saves.** Nine words, with a model and with a player at the station, saved on the stage, the trunk and the gate. All loaded here to the same leave by checkpoint, by replay, and after a second save and load; the exceptions are S1's. A scripted model captain and model officer, saved at six moments with a question open or answered: played, checkpoint and replay had the same leave and the same digest, and still did 15 minutes on. The trunk loads a checkpoint of the stage, says another build wrote it, ignores the new fields and goes by its own old rule.

**b. The digest.** My game made on the trunk replays here to another digest (66e054d6 became e2d700ab). The player is told, at the load: "Its replay parted from the game as it was played between …". A load by checkpoint keeps its digest and says only that another build wrote it. The tuning notes say no pinned day moved (READ); see the tests below.

**c. None, empty, handover.** `leaves` None means "work it out from his words", and only `leaves_of` reads it. An empty list means none stand. From a person to a model and back, a new record is made and nothing passes on. From model to model, see M1. I found no road by which an officer goes to another ship by boat with the station (READ).

**d. What a model is shown.** True, but for M1 and the mays. A named leave without the deck is carried out, both log lines say so, and "you may not" ends it. No consent word is touched: the diff holds none.

**e. The doors.** The page's order route, the console's line, and the captain's `submit_order` and `answer` tools (the road of the API door, the runner and the bridge) all came to the same rule and gave the line back. `told_no` is called at `orders/stations.py:1311`, for "you may not" of a thing told and not named, on a model's seat or a player's.

**f. A consort's rules captain.** Asked, he now refuses: "Her captain here goes by his own orders, and answers no question; nobody else is at the captain's station." On the trunk the question was put and never answered, so nothing is lost. `say to the captain` still works, and says that nobody holds the station and the words are kept in its journal.

**g. The cost.** The longest kept game has 134 words to the officer. Working through them took 2.3 s, once; asked again, nothing. One more word took 0.18 s. An old save pays this at each load until it is saved again (READ).

## Planted faults, in copies

Four planted, three caught.

| planted | |
|---|---|
| a leave taken back by "do not" leaves the named grant standing | caught |
| another station's word counted as the captain's | caught |
| a consort's officer told to ask a captain who answers nobody | caught |
| an old save's named leaves dropped at loading (`reports.py:963`) | **not caught**, by the knowledge, officer and checkpoint tests |

The last one is a may: a test that loads a record with `grants` set and `leaves` None would hold it. S1's mend will want one anyway.

## Tests run on the stage

- `test_officer`, `test_checkpoint`, `test_mcp_server`, `test_agent_api`, `test_token_doors`: 297 passed.
- `test_knowledge`, `test_captain`, `test_between_hulls`, `test_consent`: 159 passed.
- `test_the_filters_cost_measured_with_three_stations_seated` failed once, in an earlier partial run while five test workers shared four cores (261 against 381 ticks a second, where 0.7 is asked). It passed in the full run above, and again by itself (384 against 462). I count it as the crowded machine.
- No other test failed. In these files, no test that holds a digest broke.

## Not checked

- The reading of sentences itself: the other reader has it. I report only what fell out of the saves.
- The real API service and the real command-line program. For them I used the captain's tools they call, with scripted replies.
- The digest for games other than mine; the full truths.
- My trial mend of M1 against the whole suite: only the 44 tests named above.
