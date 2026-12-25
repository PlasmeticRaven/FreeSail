FAIL

# The officer's own orders, last round (0d08a853): the load and the shared core

Read and run on the stage 716b33b4 (tree 47708aed), Python 3.13. The old saves are real ones, made for this on the trunk e4f77855 and on the gate a945f8c2, and opened on the stage by checkpoint and by replay. No agent program was started and no model's API was called. My scripts are in `officer-25/`.

**Three musts.** M1 is new in this round. M2 is older and has the same root; one mend of mine cures both. M3 is a line of the log that is not true.

**What holds.** The door's reader's two musts and its should are closed, each held by a test that fails when the mend is undone. Saves made on this build load the same by both roads. A load changes nothing in the world but the leave.

## MUSTS

**M1. A leave taken back by a standing order stands again after a load by checkpoint, and nothing is said.** (Sailed.)

| the player's orders, saved on the trunk or the gate | by replay | by checkpoint | by checkpoint at 7289cea8 |
|---|---|---|---|
| `standing order "a": every 5 minutes then tell the officer belay that` / "you may tack ship" / 400 s run | no leave | **may tack ship** | no leave |
| the same with "do not tack ship", and "tell the officer to set the royals" before the leave | may set the royals | **may set the royals and tack ship** | may set the royals |

Cause: `_heard_again` (`freesail/world/reports.py`) dates told words by the World's inputs alone. A standing order's word is not an input, and told words that are not found are now put before all the others (`if since < 0 and unkept < 0`).

**M2. Two more ways in which a leave taken back stands again.** (Sailed. The same at 7289cea8, so not new.)

| | by replay | by checkpoint |
|---|---|---|
| Our officer: "you may tack ship" / "tell the officer do not tack ship". Then, following another ship, "you may tack ship" to HER officer | ours may not | **ours may tack ship** |
| "tell the officer to set the royals" by the player; then a model captain's "you may not set the royals" (refused by the old build, and in its log) | may not | **may set the royals** |

The first goes the other way too: "you may tack ship" to her officer, then "you may not tack ship" to ours, ends HER officer's leave, unsaid. Cause: the inputs do not say which ship an order was given to while she was followed, and the function does not ask.

*Least mend for M1 and M2, tried in a copy (`officer-25/trial_mend.py`):* take the captain's words in their turn from the station's OWN SHIP'S LOG. It has every told word with its tick, a standing order's too (`agent.told`: `station`, `words`, `by`), every naming (`agent.deck`: `allowed`, `disallowed`), and what was refused (`order.rejected`). The inputs then serve only for the wording of a naming. The walk goes back to his `agent.stationed`. With it every case above comes right, S1's first case too, and the scenes that were right stay right. The 17 tests of `test_knowledge.py` and `test_checkpoint.py` on older saves pass with it. (My first form failed one of them, the save of 37d, whose words were logged before the first seating: only a RE-seating may end the walk back.)

**M3. The captain is told that the officer is to wait, and the officer may go at once.** (Played.) "you may tack ship", then "you may tack ship when I give the word". The log: "That is no leave yet: the officer of the watch is to wait for the captain's word." The officer's "tack ship" is then refused only for want of way on the ship, not for want of leave. Said with `tell the officer ...`, the log gives no sign that the older leave stands. At 7289cea8 the older leave ended, and the log said so. The new test does not see it, because it tries the sentence only where no leave stands.
*Least mend:* where an older leave for the order stands, either end it, or say in that line that it stands and how to end it. The ruling "with (c) it gives none and ends none" allows only the second; see the seven rows. The docstring of `allow_by_name` ("and ends what stood of it") says the opposite of what the code does.

## SHOULDS

**S1. Leave can lapse unsaid.** With the game stopped, all in one tick: the officer stood down, another seated, "tell the officer to set the royals", "you may tack ship". By replay both stand. By checkpoint both lapse, and the load names only "tack ship". The words of the tick of the leaving are taken for words before it. (The mend above cures it.) Also, where a model captain only TOLD the officer to set the royals, the load says nothing, though by replay he has that leave. The older build gave him none, so nothing he had is lost.

**S2. A fault in the new hearing would shut the save.** `heard_at_load` is called in `load_report` outside the `try` that turns a bad checkpoint into a replay. I planted an error in it, and the load ended in that error, with the replay road untried. I found no save that causes one: four odd old allowances, one of a verb that does not exist, only lapsed and were said.

## MAYS

1. After a lapse the officer's order is refused; saved again and opened by replay, that game parts from the play. The load says that it parted. I did not separate the leave from the other differences between the builds as the cause.
2. The lapse is put in the notices of a player at a station too, where I found nothing that shows them (read). He has it from the load's own words.

## WHAT WAS ASKED

**1. The door's reader's three.** All closed, seen on its own cases in real old saves from both builds.

| | the test that holds it | planted | |
|---|---|---|---|
| its M1, a word said to somebody else | `test_a_checkpoint_of_before_hears_the_captain_again_in_his_order` | the whole old `_heard_again` of 7289cea8 | caught, 11 tests |
| the same, only "to whom" not asked | the same, its last row ("master, you may not") | that condition alone | caught, by that one row |
| its M2, a model captain's taking back | `test_an_older_save_with_a_model_captain_keeps_no_leave_it_cannot_show` | the model captain's words not looked for in the log | caught |
| the same, an undated grant given again | both of the above | that alone | caught, 11 tests |
| its S1, the bare "Yes" | `test_a_bare_yes_is_said_to_be_no_leave_however_the_officer_asked` | the order read as before | caught, 3 tests |
| the load hears and says | `test_an_older_save_with_a_model_captain_...` and `test_an_older_save_with_a_station_held_plays_on_...` | the call in `replay.py` taken out | caught, 2 tests |
| a station nobody holds is told nothing | `test_a_station_left_in_a_playtest_save_is_taken_again_by_the_one_rule` | that condition taken out | caught, 2 tests |

The first plant put the old function's own text into a copy by hand; the others are in `officer-25/plants.py`.

**2. The two roads.** Of 20 scenes from the trunk, 13 leave the same leave by both roads and 7 differ. Three of the 7 are M1 and M2 (`so1`, `so2`, `mix2`) and one is S1 (`tick1`). The other three are a model captain's words, where the checkpoint gives the less, as ruled. The gate's 20 saves answer alike. Of four scenes with two ships, three differ: two are M2, one a model captain's word.
*What else a load changes:* I set the checkpoint read alone beside the same one opened by the door, some 153,000 fields. Of four saves of this build, none differs. Of two older saves, only the officers' and captain's leave fields and the one notice differ. The log's digest is the same.
*Saves of this build:* 20 scenes, the same leave by both roads, nothing said. An older save opened, run on, saved here and opened again: said once, one notice, the same digest.

**3. The shared core.** `replay.py`: the three lines run only on the checkpoint road, after the digest is checked; they touch the leave and the load's words, and nothing of the save's form (S2 is my one point). `stations.py`: `said_to` takes the place of `allowed_words`; "you may never", "no longer" and "no more" are now read as "you may not"; "you may not set" also ends what he was told. `harness.py`: the waiting line (M3) and the bare yes. No field is added to a save. The merge (71d985e5) also brought `tools.py` the library's helpers for the outside door, which are not this round's; I did not try them.

**4. `tests/test_checkpoint.py`.** One test was changed, `test_an_older_save_with_a_station_held_plays_on_under_this_builds_rules`. *Before:* the load left the older build's "take a fix" in its old form, and it became a named grant when first read. *Now:* it is that grant as soon as the save is opened, with the old form emptied. The leave itself, the station's line, the deck's going to and fro, and the second save and load are asserted as before. No catch is given up.

**5. The seven rows: not passed, any of them, by what a captain means.** In the file the change is from `false` to `true`, and that column is "may he still". So after "tack ship" the older leave was ENDED by these sentences, and now it STANDS. That is not "leave ended or held", as the brief to me has it.

| after "tack ship" | old | new | |
|---|---|---|---|
| tack ship when I give the word | ended | stands | not passed |
| tack ship, but not till I come up | ended | stands | not passed |
| tack ship, but not till I say | ended | stands | not passed |
| wait till I come up, then tack ship | ended | stands | not passed |
| wait to tack ship till I come up | ended | stands | not passed |
| when I give the word, tack ship | ended | stands | not passed |
| when I say, tack ship | ended | stands | not passed |

A captain who says any of these after "tack ship" means "not yet". The builder did as ruled in carried fault 296: "with (c) it gives none and ends none". So the rows are true to the ruling, and it is the ruling I would ask the lead to look at again: that a holding back also ends the leave for the order it holds. If the ruling stands, the rows stand with it, and M3 is then the line alone. The rows of `HELD` in `test_knowledge.py` pin the same. The local reader's played record of 7289cea8 also has "wait for my word to tack ship", over a leave that stood, among what should be refused.

**6. Tests run.**

- `test_knowledge.py`, fast tier: 126 passed.
- `test_checkpoint.py`, fast tier: 14 passed; slow tier: 9 passed.
- `test_replay.py`, `test_officer.py`, `test_captain.py`, fast tier: 116 passed (2 slow ones left out, not run).
- `test_knowledge.py`, slow tier (27 tests): still running as this is pushed; the count follows in a second commit.
- `ruff check .`: all checks passed.

## NOT CHECKED

- Python 3.11: the stage was run on 3.13.
- My trial mend against more than the tests named above.
- An old save of the owner's own games with a model captain; mine were scripted.
- The other changed rows of `captains_words.json`, and the words in play: the other reader's.
- `freesail/world/leave.py` beyond what the load and M3 touch.
- `verdict-officer-7289cea8-played.md` is not on `claude/trial-6` under that name; I read `verdict-officer-7289cea8-code-played.md` for it. I did not play N1 to N3 again; their tests passed in the runs above.
- The rest of the suite, the browser, and a game loaded through the page.
