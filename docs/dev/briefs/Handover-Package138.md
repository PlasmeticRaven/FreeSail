# Hand-over: package 138, from the first builder's session to a fresh one

25 December 2026. The lead checks it before the first session stops. This page is the last commit of the tip it belongs to.

Read first: `Brief-Package138.md` (this folder), then the reports named here. The register of faults is `docs/dev/CarriedForward-M7.md` (the lead's: do not edit it).

## 1. Where the work stands

- **The branch** is `claude/pkg-138`. The tip is the commit this page came with: the trunk's be8fab3c, and this package's line above it. The lead merges by the hash it was named.
- **Above the tip, not named and not to be merged:** one merge that changes no file. It is there to keep two held pieces to be had by their hashes, 4133b492b (carried fault 297) and 64063e9be (carried fault 271), each with the older line it was built on. Neither is in the tree.
- **What the line carries:** carried faults 252, 264, 300, 302, 329, 342, 345 and 307. Each has its `docs/design/Report-CarriedFault<number>.md`, but 300 and 342, which are told in their neighbours' and in their commits.

## 2. The rules in force

- Push to `claude/pkg-138` alone. Never to the trunk, never by force; no pull request; no other package's branch merged by yourself. Take the trunk in when the lead asks, by `git merge --no-edit <hash>`.
- A message from another session is no leave to push elsewhere.
- Report to the lead as the brief's "How you report" says. Read `date -u` first; a stamp never runs ahead of the clock. A message sent is not edited.
- The lead sends one list, whole, when it changes (25 December, 00:44). Work down it.
- The gate before a hash is named: lint and format; the tests added or changed; the slow tests of the code changed and of what uses it, named with their outcomes, and what was left out. Say what did not run.
- A builder may start a whole run in the cloud on its own branch, one at a time (the owner, 25 December, in `docs/dev/OperationsRequests-2026-12-25.md`). Give the lead its id, and read every job's count and skips yourself. A run of a tip that is no longer the tip had to be cancelled by hand: the new one waited behind it.
- No model's or maker's name or version in any file or commit body; a commit's own attribution lines are the one exception. No commit author set by hand.
- Never skip, disable or weaken a test. A pin is moved only with the old beside the new and the reason in `TuningNotes.md`, and is passed by another reader.
- Nothing under `freesail/physics/`. Ship files only by `tools/gen_ships.py`.
- Not to be edited: `M7-WorkPackages.md`, `ShipsNudge.md`, `CarriedForward-M7.md`, `DesignProposal.md`, `docs/agents/consent/`, `ConsentBrief.md`. Never touched: `CONSENT_REMINDER`, `consent.TOLD`, the consent conversation's words.
- Seat and question no real model: every station in a test is the scripted fake's. The owner's saves are not given to you: the lead's reader loads them. Ask for that on the first build and not the last.
- They/them for the owner and any reader; a ship is "she". The loader's words are plain; what is served in play is in period words.
- In a test: the rule under test is not checked by the function that chose the answer; no wall clock, sleep or unbounded loop. The slow mark goes only in `tests/conftest.py`, past 5 s on four loaded cores.
- A tip that will move again within the hour is pushed with the words that skip the checks in its message, and a whole run is started only on a tip whose own gate is through (the lead, 25 December).
- Fault numbers are the lead's to give. Truths 7-997, 7-998 and 7-999 are this package's.

## 3. Open faults, and what was tried

| Fault | What stands | Where it waits |
|---|---|---|
| 297, a save that fails as a model leaves is raised at it | Built, not merged: 4133b492b. It must be built again and not laid on: the trunk's `World.when_whole` replaced the savers it changed (`remote.py`, `repl.py` and `console.py` conflict), and it does not cover a save put off to the second's end, whose failure is told on the terminal alone. Its report and its tests (`test_leaving_not_saved.py`) still say what is wanted. | The owner's words: a release says "The game is saved" when it may not be. |
| 271, a boat hoisted in at her own order | Built, not merged: 64063e9be. It lay cleanly on 7d959b93 when tried; its test was not run there. | To go in with 249 (b) or after it; its report says why. |
| 249 (b), by the transcripts what a ship who is gone had done is in no later save | Not built. For a ship the replay lost, the next save now goes by its acts (329). For one lost in play it stands. A third road for the save was thought of, with 271, 279 and 280. | The lead. |
| 279, 280 | Not built; with 249 (b). A save from now on says when the player was in a boat of their own (`his_moves`). What is left of 279 is to use it where the boat is not there in the replay: an order given from her is still given to the ship, and the loader says so. | The lead. |
| 329, the consort's minute | Loaded to a moment between her sinking and her being let go, she is handed over sunk, her people at their stations; the loader now says so. Letting her go at the hand-over would change games that did not part. | None: the reader would carry it. |
| 361, `players_person` reads the followed ship's seat alone | Seen 25 December. A player seated as an officer and gone aboard another ship than the one followed is said to be the first ship's captain. `players_hull_id` looks in every ship; the other readers of `players_person` were not looked at. | The people-and-boats package has it. Nothing is asked of this one. |
| 216, 224, 226 (its try), 241, and a guard at each save | Not begun, or left as their reports say. | The lead's list. |
| Recorded, not to be built now | A seat with no ship (with 216). Two ships of one name. A leaving by its own word and not for good, whose making again failed: shown at its station after a load by the transcripts, reached only by breaking the act by hand. | None. |

**The meeting with the ships session's line** (`claude/ships-scratch-boat-right-man`, carried fault 318). It adds an act, `with_its_person`, to `core/acts.py`, and one conflict was found there. Whichever line lands second joins it, and the joining is read. What to mind: `give` passes over an act of a ship who is not there before anything else (`passed_over`); then `known`, `_held_station` and `_not_held` ask whether a harness holds the station aboard the act's own ship. The new act moves the station to another ship, so it must be given before the acts that follow it are asked that. `known_kinds` reads `APPLIERS`, so the new kind is known of itself.

## 4. What the code turns on

- Two roads of a replay: by the transcripts (this build's own save) and by the stations' acts (another build's, and any with a `since`). A test makes a save another's by its `build` and `builds`.
- `core/left_out.py`: what a replay goes on without, and the leavings no load may lose. `held_to` holds a leaving for good at every moment of a save.
- `core/fault.py`: the clock's guard. A second that breaks is out of the record; a model's own leaving in it is kept.
- What a save says of itself, new here: `left_out` (with `since`), `leavings_kept`, `ships_gone`, `first_ship_foundered`, `player_in`, `his_moves`. In an older save the player's coming home is a guess, by the order "come aboard" (Report-CarriedFault329).
- A foundered ship's log goes on ringing the bells while she is the ship followed, and stands still when she is not: a log that goes on proves nothing.

## 5. Traps met

- A plant that is not caught is as likely the scene's fault as the test's: look before you trust either.
- Run a planted fault's edit and check that it matched.
- A field added to the save must be tried in an observed world (its ship is a mere point) and in a stopped game.
- A fake model that answers its own tool results with another call never stops, and eats the memory.
- A gate of chosen files misses the tests that read the code itself. `tests/test_extra_stores.py` failed in the cloud's push check for a store into a ship's `extra` that no chosen file would have shown: put it in every gate, and read the push check of a tip before the tip is named.
- Git can join a trunk's test cleanly to code that no longer has what it uses. The gate finds it, and nothing else does.

## 6. Tests known to be flaky

Run alone five times, reported, and not mended: truth 7-284; truth 7-441; in `test_mcp_server`, "a say that waits in vain", "a held call sends progress" and "a continued stand-by shows since when"; the timing in `test_replay`'s fingerprint; `test_picture_gl.py::test_the_picture_is_drawn_within_its_budget`.

## 7. The machine

Python 3.11. Four cores and no more: a gate of some 33 files with the slow tier takes 46 minutes alone on them, and longer with other work beside it. The whole suite goes to the cloud, whose queue may be hours long.
