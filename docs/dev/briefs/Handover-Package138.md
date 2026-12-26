# Hand-over: package 138, from the first builder's session to a fresh one

26 December 2026. The lead checks it before the first session stops. It is true of the commit 90a3c8543.

Read first: `Brief-Package138.md` (this folder), then the reports named here. The register of faults is `docs/dev/CarriedForward-M7.md` (the lead's: do not edit it), and the trunk's copy is newer than this branch's. Read on the trunk too `docs/dev/MilestonePlan.md`, which says what is built now and what waits for a later gate.

## 1. Where the work stands

- **The branch** is `claude/pkg-138`. **Its line's tip is 90a3c8543,** above the ships session's named f495685f9 (carried faults 439, 442 and 444, and the strike's scene). It carries, over that hash: 433 with its must and one sentence more, of a prize's old captain who is our prisoner (e67448853); 434, a checkpoint written of a ship is read, with its should; 437, a signal made to a ship asleep; 438, two things gained since October. Twelve files. 90a3c8543 was named for stage 6 and the owner's play copy at 12:56 UTC, 26 December, and is taken; its push check ended green (51937226650, 13,624). Above it stands a8cd8e72f, for the same copy: the trunk 6caa97d2c merged under it, and two tests put right to package 152's seating (a captain seated again has the ship from his seating). **Two commits above it on another road are withdrawn and not to be merged,** 7424365bc and 94a21b1d3: a prize's old captain, a model's and our prisoner, marks her as his. They mend the opening and play, and are worse where she is retaken. The fault is 498. Its cases go to the one record of who has the ship (the ships session's hash), as its tests, which this package writes out from its reader's scripts: they are kept at 922018491, beneath this head, in `docs/dev/briefs/Prisoners-scripts/`.
- **Merged on the trunk already** (0335b5bf, 26 December): f7c1300f, 7deb8803 (425, a ship with nobody to command her in an older checkpoint) and 059b89f2b (truth 7-999's test on Windows).
- **The branch's head is not the tip.** The head is a merge that takes the branch on to the tip, and its message says which hash is named. Its files are the tip's to the byte, but for this page. The lead merges the named hash and never the head.
- **How a new tip goes up:** build it on a local branch from the last tip. When its gate is through, in the main checkout: `git merge --no-ff <tip>`, with the hash in the message; `git diff --stat <tip> HEAD` shows this page and nothing else; push. Look at it before the push and not after: where something was kept by a merge that changes no file (`-s ours`), git takes its files as dealt with, and a tip built above it merges without them. The head is then set to the tip's files by hand: `git read-tree -u --reset <tip>`, this page put back, and a commit that says so.
- **Why the merges are there:** beneath the head they keep two held pieces to be had by their hashes, 4133b492b (carried fault 297) and 64063e9be (carried fault 271), each with the older line it was built on. Neither is in the tree, and neither is to be merged: they are to be built again or picked.
- **Apart from the line:** a26241ad1 (carried fault 21, a game's own save is never written over another game's; truth 7-1140), on the trunk's code 0335b5bf, is in the lead's stage 5; its push check ended green on Linux and Windows.
- **Next:** carried fault 297 is built again in the owner's words as 56c1ad5bf, beneath this head, above the line's tip with a26241ad1 merged in; its gate passed (1,085, on the line's tree before the last join, which changed two tests' files alone), a reader of this package went over it three times, and the lead's reader has it next week. Fault 471 after it. Package 151's rule is that a person is in one place, written on the person; "who has the ship" is made one record by the ships session, and this package is its second reader, the replays first. No play copy is laid for the owner before 433, 434, 437 and 438 are merged. Fifteen older checkpoints of the owner's are read by no build: twelve name `CrewView`, which the loader's list has not, and three want `_own`; nobody has looked into one.
- **What the line carries:** carried faults 252, 264, 300, 302, 329, 342, 345 and 307. Each has its `docs/design/Report-CarriedFault<number>.md`, but 300 and 342, which are told in their neighbours' and in their commits.

## 2. The rules in force

- **The standard cases come first** (the owner, 26 December): `docs/dev/StandardCases.md` and rule 10 of `docs/gates/README.md`, on the trunk. Three bins for anything found; an edge is one line and holds nothing. No large refactor: what is held twice is condensed, a piece at a time.
- Push to `claude/pkg-138` alone. Never to the trunk, never by force; no pull request; no other package's branch merged by yourself. Take the trunk in when the lead asks, by `git merge --no-edit <hash>`.
- A message from another session is no leave to push elsewhere.
- Report to the lead as the brief's "How you report" says. Read `date -u` first; a stamp never runs ahead of the clock. A message sent is not edited.
- The lead sends one list, whole, when it changes (25 December, 00:44). Work down it.
- The gate before a hash is named: lint and format; the tests added or changed; the slow tests of the code changed and of what uses it, on the tip itself and not on the commit under it; the guards that read the whole tree, by name (section 5). A tip is named only when its gate is through, with the files it touches, the tests that are its own, the counts, and what did not run.
- One commit a piece where it can be. A reader's must on a named tip is one commit above it, and the gate is run again there.
- A fault that is the same on the trunk is told in one line, given a number and a gate by the lead, and not built now (`MilestonePlan.md`).
- No whole run of your own: the combined stage's whole run is the gate (the lead, 25 December). The owner's leave for builders to start one stands in `docs/dev/OperationsRequests-2026-12-25.md`, on the trunk; ask the lead before using it.
- A push to the branch starts the push check, and stops the one before it if that has not ended; one whose head commit has `[skip ci]` in its message does neither, so commits can be sent up beside a running check and have their own after it. Read every job's count and skips yourself, and send the lead its end. Where one was stopped or never began, the whole run stands in for it; a red one is never stood in for.
- No model's or maker's name or version in any file or commit body; a commit's own attribution lines are the one exception. No commit author set by hand.
- Never skip, disable or weaken a test. A pin is moved only with the old beside the new and the reason in `TuningNotes.md`, and is passed by another reader.
- Nothing under `freesail/physics/`. Ship files only by `tools/gen_ships.py`.
- Not to be edited: `M7-WorkPackages.md`, `ShipsNudge.md`, `CarriedForward-M7.md`, `DesignProposal.md`, `docs/agents/consent/`, `ConsentBrief.md`. Never touched: `CONSENT_REMINDER`, `consent.TOLD`, the consent conversation's words.
- Seat and question no real model: every station in a test is the scripted fake's. The owner's saves are not given to you: the lead's reader loads them. Ask for that on the first build and not the last.
- They/them for the owner and any reader; a ship is "she". The loader's words are plain; what is served in play is in period words.
- In a test: the rule under test is not checked by the function that chose the answer; no wall clock, sleep or unbounded loop. The slow mark goes only in `tests/conftest.py`, past 5 s on four loaded cores.
- The commit that is named carries no `[skip ci]` in its message; every other push has it, in the message of its last commit (the lead, 25 December, 13:19).
- Fault numbers are the lead's to give. Truths 7-997, 7-998 and 7-999 are this package's, 7-1127 to 7-1132, and 7-1140. A new truth is given a new number by the lead.

## 3. Open faults, and what was tried

| Fault | What stands | Where it waits |
|---|---|---|
| 297, a save that fails as a model leaves is raised at it | Built again on the merged saver (`freesail/core/owed.py`), on a local branch, in the owner's words. The old piece, 4133b492b, is not to be merged. | To be named after the line. |
| 271, a boat hoisted in at her own order | Built, not merged: 64063e9be. It lay cleanly on 7d959b93 when tried; its test was not run there. | To go in with 249 (b) or after it; its report says why. |
| 249 (b), by the transcripts what a ship who is gone had done is in no later save | Not built. For a ship the replay lost, the next save now goes by its acts (329). For one lost in play it stands. A third road for the save was thought of, with 271, 279 and 280. | The lead. |
| 279, 280 | Not built; with 249 (b). A save from now on says when the player was in a boat of their own (`his_moves`). What is left of 279 is to use it where the boat is not there in the replay: an order given from her is still given to the ship, and the loader says so. | The lead. |
| 329, the consort's minute | Loaded to a moment between her sinking and her being let go, she is handed over sunk, her people at their stations; the loader now says so. Letting her go at the hand-over would change games that did not part. | None: the reader would carry it. |
| 393, a model aboard the player's own ship falls silent, and its notes are lost, when another ship is lost under the player | Not built. Found by a reader of 017aca30; the same on the trunk; on the road by the transcripts alone, for by the acts nothing is lost. `Playback._due` (`agents/harness.py`) has a reply wait for as many orders carried out as in play (`after_orders`). An order left out goes among the inputs and not into the journal, so the count is never reached. The reader's least mend, tried in a copy: where the entry has `after_inputs`, wait for that many inputs, and use `after_orders` only for an older entry that has none. Beside it a should: a word said to the launch's officer is written in the Amazon's officer's book where the launch is not in the replay. | Its gate: the lead says when. |
| 361, `players_person` reads the followed ship's seat alone | Seen 25 December. A player seated as an officer and gone aboard another ship than the one followed is said to be the first ship's captain. `players_hull_id` looks in every ship; the other readers of `players_person` were not looked at. | The people-and-boats package has it. Nothing is asked of this one. |
| 216, 224, 226 (its try), 241, and a guard at each save | Not begun, or left as their reports say. | The lead's list. |
| Recorded, not to be built now | A seat with no ship (with 216). Two ships of one name. A leaving by its own word and not for good, whose making again failed: shown at its station after a load by the transcripts, reached only by breaking the act by hand. | None. |

**The meeting with the ships session's line** (carried fault 318 and what followed). Their session makes the join and names the merged tip; this package reads it. What was looked for, and is to be again if it is joined anew:

- *The act `with_its_person`, in `core/acts.py`.* `give` passes over an act of a ship who is not there before anything else (`passed_over`); then `known`, `_held_station` and `_not_held` ask whether a harness holds the station aboard the act's own ship. The new act moves the station to another ship, so it must be given before the acts that follow it are asked that. `_held_station` asks their `seat_at` too.
- *Who gives a station's line.* This line's rule holds, with their mend that the player's own lines at a station are not rolled up with a model's.
- *The saver.* Theirs, but that the second argument to `then` stays (carried fault 310).
- *The journals.* This line's key is asked first, and their `seat_at` for older saves. Two models must not share one book: where a prize master is away and nobody is bound, `journal_of` opens a new book if the one there is among `person_journals`. That fault is on this tip too, and its mend is theirs to bring.
- *A station made at a replay's beginning.* This line's first, then theirs, at `start`.
- *`core/fault.py`.* Only its docstring differs.
- *Whatever puts the player aboard a ship* must come to `_drivers_follow` (`world/movement.py`) or to `World.went_into`, or the save's record of where the player is goes wrong. Look in `movement.py`, `knowledge.py`, `boats.py`, `core/world.py`, `core/replay.py`.
- *`tests/conftest.py`.* This line's names on the slow list, the last of them `an_observer_who_followed_a_ship_was_never_aboard_her`.
- *`tools/checkpoint_names.py`.* Say whether `freesail.world.orders.HerCaptain` is rightly ruled there as "made, asked and let go inside one call".

## 4. What the code turns on

- Two roads of a replay: by the transcripts (this build's own save) and by the stations' acts (another build's, and any with a `since`). A test makes a save another's by its `build` and `builds`.
- `core/left_out.py`: what a replay goes on without, and the leavings no load may lose. `held_to` holds a leaving for good at every moment of a save.
- Where the player is, the save governs. `his_moves` has an entry for each time the player's body goes into another ship: `tick`, `after_inputs`, `ship`; `view`, the ship followed, where that is another; `put`, where a load made the move, so that the next load makes it again and calls it no parting. `_as_recorded` in `left_out.py` holds the replay to it, at the next second, at an order, and at the end. The record begins with the ship followed and with `World.his_body`, which are two things: in an observed world nobody is followed at first, and the player is aboard no ship at all.
- A driver's `follow` is an input and moves the view alone; `follow_him` and `went_into` write where the body is.
- `core/fault.py`: the clock's guard. A second that breaks is out of the record; a model's own leaving in it is kept.
- What a save says of itself, new here: `left_out` (with `since`), `leavings_kept`, `ships_gone`, `first_ship_foundered`, `player_in`, `his_moves`. In an older save the player's coming home is a guess, by the order "come aboard" (Report-CarriedFault329).
- A foundered ship's log goes on ringing the bells while she is the ship followed, and stands still when she is not: a log that goes on proves nothing.

- Going back to an earlier build, tried on 25 December with saves made on 312261d2:
  - *What was tried:* seven kinds of game (a plain one, one with stations, a visit, a station let go and taken home, a leaving for good, a hail, a ship lost in the replay), given to the trunk at f35ec208 and to `gate-m8a`. Both opened every one, with its checkpoint and without.
  - *What the older build says:* that the checkpoint was written by another build and the game goes on under this one's rules; or, with no checkpoint, that it is replayed from its orders under this one's rules, and where the log parts, if it does.
  - *The two limits:* a save the older build writes afterwards has nothing of what it does not know; and from this package on, a build refuses a save with a kind of order or act it does not know (`refuse_unknown`, carried fault 307).

## 5. Traps met

- A plant that is not caught is as likely the scene's fault as the test's: look before you trust either.
- Run a planted fault's edit and check that it matched.
- A field added to the save must be tried in an observed world (its ship is a mere point) and in a stopped game.
- A fake model that answers its own tool results with another call never stops, and eats the memory.
- A gate of chosen files misses the tests that read the code itself: a store into a ship's `extra` failed in the cloud's push check that no chosen file would have shown. Run these by name, and never by `-k`, before any tip is named:
  - `test_extra_stores.py::test_every_store_into_an_extra_is_in_the_register`
  - `test_conftest_lists.py`, whole
  - `test_lateen_whole.py::test_every_test_gives_a_wind_its_speed_through_the_units_function`
  - `test_knowledge.py::test_every_kind_the_code_writes_is_placed_or_falls_to_the_deck_by_design`
  - `test_token_doors.py::test_every_door_that_builds_a_reply_is_on_the_list_this_file_goes_in_through`
  - `test_one_arithmetic.py`, its `test_truth_7_840` tests
  - `test_driver.py::test_nothing_in_the_physics_or_the_gunnery_reads_the_boom_rigged_in`
  - `test_hull_form.py::test_nothing_but_the_schema_the_form_and_the_server_reads_the_shape_keys`
  - `test_profile.py::test_the_lee_ports_events_are_registered_and_said_by_the_rule`
  - `test_range_audit.py::test_the_reference_is_marked_small_and_read_by_nothing_in_the_game`
  - `test_replay.py::test_the_fingerprint_is_of_the_code_and_the_data_and_not_of_the_line_endings`
  - `test_checkpoint_rulings.py`, its `test_truth_7_999` tests
- A piece that adds a class meets the guard of truth 7-999 only when it is joined with this package: its own branch is green, and the joined tree fails. So the `test_truth_7_999` tests are in every builder's list before a naming, now that this package is in (the lead, 25 December). The failure names the class and the line to write. Read where the class is made and who can keep it before it is ruled: `LEFT_OFF` with the reason why no world holds one, or `HELD`, in `tools/checkpoint_names.py`.
- A mend tried in the game as it is always begun misses the other beginnings. Of the 49 scenario files one begins with nobody aboard a ship, `the-channel-observed.yaml`: try it, with a ship followed and with the view given back.
- Git can join a trunk's test cleanly to code that no longer has what it uses. The gate finds it, and nothing else does.
- Before a workflow is changed, even on a head that is never merged, search the tests for one that reads it: `tests/test_workflows.py` holds the jobs `ci.yml` has, and a probe with a job more made its own check red.
- A test that something mends a state must be run without the mend, and fail by what the mend is for. The day under sail of truth 7-1129 passed without it twice over: by the marks it was given, and by a silent model whose patience ended in play.
- A builder's push is checked on Linux alone. A test that starts a program with an environment of its own gives it `SYSTEMROOT` where the system has it: without it Windows has no sockets, and `asyncio` cannot be imported. And a program that falls over ends with 1, as one that refuses does: ask that it ran before asking what it answered.

## 6. Tests known to be flaky

Run alone five times, reported, and not mended: truth 7-284; truth 7-441; in `test_mcp_server`, "a say that waits in vain", "a held call sends progress" and "a continued stand-by shows since when"; the timing in `test_replay`'s fingerprint; `test_picture_gl.py::test_the_picture_is_drawn_within_its_budget`.

## 7. The machine

Python 3.11. Four cores and no more: the gate of 40 files with the slow tier takes 51 minutes on them, and the guards by name seven minutes beside it. The cloud's push check takes about an hour once it begins, and may wait for hours. It runs the fast tier on Linux, and not Windows.
