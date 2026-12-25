FAIL

# The officer's own orders, named again at 535fc8af: the load

Read and run on the stage 6f8fb896 (tree d1804cb4), Python 3.13; two test files again on 3.11. The old saves are real ones, made on the trunk e4f77855 and the gate a945f8c2. No agent program was started and no model's API was called. My scripts are in `officer-26/`.

**One must.** It is older than the round, and it is on the replay road. My three musts of VERDICT-25 are closed, and so is its first should; the second is closed for a save that may be replayed, and not for one that may not. The new rule, "back to where the station was last taken again", is true to play.

## MUST

**M1. By replay, a leave that a model captain took back in his ANSWER still stands, and nothing is said.** (Sailed.)

| saved on the trunk | by checkpoint | by replay |
|---|---|---|
| "you may tack ship"; the officer asks "whether I may tack ship"; a scripted model captain answers "No, do not tack ship" | may not; the load says that it has lapsed | **may tack ship, nothing said** |
| the same, the leave told and not named | the same | **may tack ship, nothing said** |
| the first, the player at the officer's station | the same | **may tack ship, nothing said** |

The first two saved on this stage are right by both roads. At 7289cea8 and at 0d08a853 the leave stands by both roads. So the round mended this for the checkpoint, and the replay was left.
Cause: the answer is journaled as a line, and `give` in `freesail/core/acts.py` only writes the line in the log again. Nothing hears it.
*Least mend, tried in a copy (`trial_mend26.py`):* where `give` writes an `agent.said` line of the captain's, with a question and a `to`, his words go to `keep_captains_word` for that station, unless the station's own acts already hold `agent.leaves`. All three cases then come right, and this stage's own saves stay right. `test_checkpoint.py`, `test_replay.py` and `test_captain.py`, fast tier, pass with it: 52. The rest of the suite was not run on it.

## SHOULDS

**S1. A fault in the hearing still shuts a save that may not be replayed.** (Run.) With the fault planted, the save of 37d and both playtest saves are refused. Their checkpoint is not used, and this build may not replay them without the flag. The words are clear, but the save is shut. *Least mend:* where the replay is refused, open the checkpoint with no leave standing, and say so. `test_a_fault_in_the_hearing_shuts_no_save` tries only a save of this build.

**S2. A told word that the log does not show is passed over, even where it takes leave back.** (Run on logs cut by hand.)

| what the save has | the log cut | stands after | said |
|---|---|---|---|
| told "set the royals", "do not tack ship"; allowed "tack ship" | the told lines gone | **tack ship** | only "set the royals" |
| station taken again; told "belay that"; allowed "tack ship" | the told lines gone | **tack ship** | nothing |
| station taken again; told "heave to"; allowed "wear ship" | the told lines gone | wear ship; "heave to" is lost | nothing |

I found no real save like this. Nothing in the code trims a log, and the two playtest logs have the words in every told line. *Least mend:* where a told word is not found, let the named leave lapse too, and say it.

## MAYS

1. `agent.answered` from the captain cannot happen: the player is refused the captain's seat ("a seat is a station with a domain below the captain's"). That branch, and that half of its test, hold nothing real.
2. The other half of that test puts the words in the line's `data["text"]`. A real `agent.said` line has no such field; the words are in its text. The code does not read it for a model's answer, so nothing is wrong today. A mend of M1 that trusted the test would miss, as my first did.
3. Where a model captain only told the officer to do a thing, the load still says nothing of it, though by replay he has that leave. The older build gave him none.
4. Found in passing, the same on the trunk: where a model officer was stood down and the player then takes the station, "tell the officer to heave to" is answered "nobody holds the station; the words are kept in its journal", and he gets no leave by it. I did this with `seat_player` and not through a door.

## WHAT WAS ASKED

**1. My musts and shoulds of VERDICT-25, by my own scenes run again as they were.**

| | now |
|---|---|
| M1, a standing order's taking back (`so1`, `so2`) | closed, both roads alike |
| M2, another ship's officer (`both`, `hers_kept`); a model captain's "you may not" (`mix2`) | closed, both roads alike |
| M3, the officer "is to wait" and may go | closed: he is refused for want of leave; told and not named, the log says the leave is taken back |
| S1, the words of one tick (`tick1`) | closed, both stand by both roads |
| S2, a fault in the hearing | closed where the save may be replayed; see S1 above |
| the seven rows | as before the round: ended |

The scenes that still differ (`m2b`, `m2c`, `m2d`, and the other ship's in `ours_kept`) are a model captain's words, where the checkpoint gives the less, as ruled. Named leave that lapses so is said.

*The mends undone, one at a time (`plants26.py`), against the tests on older saves (the names begin `test_an_older_save...` where cut):*

| undone | caught by |
|---|---|
| a standing order's words passed over | `..._what_a_standing_order_said_for_the_captain`, 3 of its 4 cases |
| another ship's log read | `..._what_he_said_to_this_ships_officer_and_no_others` |
| what was refused not heard | `..._a_model_captains_refusal_of_a_thing_told` |
| the walk not stopped where the station was taken again | `..._words_from_before_the_station_was_last_taken_are_not_his` |
| ...or stopped by the tick of the leaving | `..._the_words_of_the_second_the_station_was_taken_again_in` |
| a fault in the hearing let through | `test_a_fault_in_the_hearing_shuts_no_save` |
| the player's answer; a model captain's answer | `..._the_captains_answer_to_his_officer`, one half each |
| an undated told word lapses unsaid | `..._word_the_log_does_not_show_is_no_leave` |
| a station nobody holds is told | `test_a_station_left_in_a_playtest_save_...`, 2 |
| a model captain's `tell` not looked for | `..._with_a_model_captain_keeps_no_leave_it_cannot_show` |
| an undated named leave given again | 12 tests |
| "master, you may not ..." taken for the officer's | `test_a_checkpoint_of_before_...`, its last row |
| a holding back ends nothing again (`leave.py`, second place) | the later-word pairs, 5 parts of 6, and the closed set |
| the same, first place | **not caught** by the three tests I chose for it; the words are the other reader's |
| "you may" by a standing order or the book not the captain's | **not caught**, and harmless for a standing order: the game refuses one that says "you may ..." or "you may not ...". I did not try his book |

**2. "Back to where the station was last taken again."** TRUE TO PLAY. With no load at all, the leave lapses when the station is taken again, and the log says so there: "What the captain's word allowed lapsed with it: tack ship; set the royals." I tried 13 ways of letting go and taking up (`reseated.py`), each played on this stage with no load, saved here, and saved on the trunk, and opened by both roads: stood down by the captain, by himself, left the game; taken by another, by the same model, by the player; three times over; a word said while nobody held it; paused and resumed; the deck given and taken. In 12 of the 13 all five answers agree. A pause and the deck's going end nothing, in play or by a load. The thirteenth is a station left empty in an old save: my script read the list kept of its last holder. The next holder has none of it.
*The builder's caution* that a kept save would differ: I opened all 12 checkpoints in the repository on 0d08a853 and on this stage. Three cannot be read, by either. The other nine give the same leave and the same words by both. The one whose station was taken three times is a station nobody holds, and is told nothing.
What was TOLD to an earlier holder lapses unsaid at the load, though the older build went on listing it for the next one. Play had not said it there either.

**3. By the log.** Whole, it loses nothing in my scenes. With lines gone (`trimmed.py`: told lines, accepted orders, seatings, the first half, all of it), a named leave that has no line lapses and is said. Where all is gone, everything lapses and is said. The gap is S2 above.

**4. The fall-back.** With a fault planted after the hearing has already changed the leave, three old saves were opened by replay. The load says why: "Its checkpoint was not used: what the captain had told her officers could not be read". The world is the same as a plain replay's: the same digest, and none of some 152,000 fields differs.

**5. What was closed before.** Still so.
- The door's reader's cases (`m1a` to `m1f`, `m2a` to `m2d`) are as they were. Its bare "Yes" is held by its tests, which passed.
- A load changes nothing but the leave: of three saves of this stage no field differs; of an older one, only the leave's own fields.
- The 20 scenes saved on this stage load alike by both roads, with nothing said. An older save opened, run on, saved and opened again is said once.
- `tests/test_checkpoint.py` is not changed in this round. In `test_knowledge.py` the pins on a holding back are turned as the lead ruled.

**Tests run.** At most 2 workers, but for some two minutes when a stopped queue of mine ran on and there were four; the runs of that time were made again.

- `test_knowledge.py`, fast tier: 141 passed.
- `test_checkpoint.py`, fast tier: 14 passed.
- `test_replay.py`, `test_officer.py`, `test_captain.py`, fast tier: 116 passed (2 slow ones left out, not run).
- `test_knowledge.py` and `test_checkpoint.py`, slow tier: 36 passed.
- On Python 3.11, with the project's pinned test tools: `test_knowledge.py` and `test_checkpoint.py`, fast tier, 155 passed.
- `ruff check .`: all checks passed.

## NOT CHECKED

- The words in `leave.py`, but for M3 and the seven rows: the other reader's.
- My scenes and plants on Python 3.11, the browser, a game loaded through the page, the rest of the suite.
- A save old enough to be replayed by its transcript and not by its acts, for M1.
- The kept saves outside the repository, which the builder counts 41 of.
