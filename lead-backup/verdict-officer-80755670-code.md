# The code's reader on 3cb5e8e6, 6e134344, 80755670 and da224d45

23 December 2026. Run in worktrees of my own at the parent (964960c8) and at each commit; nothing written in wtOff1 or wtOff2.
"Observed" means I ran it. "By reading" means I did not.

| Commit | Verdict |
|---|---|
| 3cb5e8e6, one list for the player and the model | PASS WITH FINDINGS |
| 6e134344, Tripwire on the checkpoint's list | PASS WITH FINDINGS |
| 80755670, `Station.__setstate__` | PASS WITH FINDINGS |
| da224d45, the save at a leaving | FAIL as it stands: one must. Nothing in it needs taking out |

## da224d45: FAIL

**D1. MUST (observed). A consort's model that leaves by its own reply still writes a checkpoint nothing reads.**
The new test stands the model down between seconds. A model that calls `opt_out` leaves inside the second, with the consort as the World's current hull, and then `World.seed` and `World.log` are hers. `world_of` does not change that.
A fake at the promoted brig gave `freesail-seed1981645795-tick120.json` (the World's seed is 7). The load said "the log it holds has not the digest it was written with".
The save itself loads by its journal, and matched the game in every field I compared for 3,000 s.

**The cure I proposed is wrong; I withdraw it.** I wrote the save with the followed hull current. The checkpoint then opened. The logs matched for 3,000 s, and my first, coarse comparison called the two games alike. A finer one did not: the followed ship's navigation was a second short from the start (119 against 120) and her reckoned position differed by 600 s. This agrees with the other reader. The lead's ruling, to save when the second is finished and test by sailing on, is the right one. The test should compare more than the log's digest.

**D2. SHOULD, cured by the same ruling (observed). A mid-second checkpoint of the player's own ship now opens, and can lose a station's turn.**
Officer and master of one ship were sampled at tick 600, and the officer opted out in that reply. The checkpoint opened. The master's reply of tick 600 was in the game's record and never in the loaded game's. Before this commit such a checkpoint was refused and the save replayed. The log's digest stayed equal for 1,361 s, so a digest test would not see it.
With the officer alone aboard, and the brig in company, the loaded game matched for 3,000 s.

**D3. SHOULD (observed). The fault was wider than the commit says.**
On 80755670 the player's own ship's officer leaving also wrote an unreadable checkpoint ("AttributeError: world"), with no consort in the game: every harness holds a Hull. da224d45 mends that case. The message, the docstring and the record of fault 294 should say so.

**D4. MAY (observed). `_saver` is not tested.** What the new test catches:

| Taken out | Test |
|---|---|
| `save_to_file` alone | fails: the handed hull's save loads by replay |
| `_default_save` alone | fails at the name |
| both callers | fails at the name |
| `_saver` alone | passes |

**(a) Roads.** By reading: only `save_to_file` calls `write_checkpoint`. `checkpoint_bytes` is otherwise called by `trial_copy` and the census. The callers of `save_to_file` are the two in `remote.py`, `ui/console.py` (207, 888), `ui/server.py` (880), `agents/repl.py` (433, 578, 867) and `tools/regatta.py`. The harbour, the guard and the clock's fault write no save of their own, and I found no autosave. The console's watcher (207) still names its file from the hull it is handed; the content is now the World's.
The download (`server.py` 910) and the harness's in-memory save call `World.save()`, which writes the first hull's view whichever is current.

**What else can save inside a second** (by reading; all reach `Harness._save`):
- `opt_out`, the leaving token and `stand_down(note)` in a model's reply.
- A stand-down ordered by a standing order.
- `stations.unbind`, from `movement.py` 1095, `orders.py` 2747 (gone ashore), `prizes.py` 470 (taken in the prize) and `seats.py` 638.
- The director's seats when their budget is spent (`crews.enforce_budgets`, from `world.py` 2883 and `ships.py` 2190), and a seat given up by a world order that falls due in the second.

**(c) The one file.** Observed, two leavings one after the other in one second: one name, the second file larger (44,254 bytes against 41,668) and holding both releases. By reading: the server's clock and the desk's routes share one lock, so the writes follow one another and the last is the fullest; I did not try threads. `seat.saves` then holds the same path for each seat, and I found nothing that reads it. The half file is fault 162 and is not held against this commit.

**(d) Layering.** By reading: no cycle. `world/hulls.py` imports only `units` at its head, and `replay.py` already imports the harness at its own.

**(e) A plain game's save.** Observed: the JSON differs from the parent's only in the salt, the build stamps and my worktree's path. The checkpoint body has the same length. It differs in 173 bytes; those I looked at were the path.

## 3cb5e8e6: PASS WITH FINDINGS

**A1. SHOULD (observed, new with this commit). Another station's word now counts as the captain's for a player.**
The master may not set the royals. He told the player officer "set the royals"; the officer, without the deck, then set them. On the parent he was refused. A model officer is still refused, because `Harness.put_word` keeps only the captain's words in `told`, while `PlayerSeat.put_word` (seat.py 323) keeps every speaker's. So the player's list is not exactly the model's. `told` is also what the reading shows, so the captain's words need keeping apart.

**A2. Known, fault 296 (observed).** "do not tack ship" passes "tack ship" at the deck's door, for the model and now for the player. "never set the royals without my word" let both set them.

**A3. MAY (observed). `reading_order`, asked apart, is a real difference.** A player off watch may type "the wind"; a model's `submit_order("the wind")` is refused for want of the deck. The model has reading tools, so it loses little.

**A4. MAY (observed). The test does not hold two of the five parts.** With `told_order` or `own_reckoning_order` taken out it still passes; with any of the other three it fails.

**No other way to the deck found (observed).** I swept every phrase of the vocabulary, bare and with "the royals", "the anchor" and "the helm", and about 95 likely orders. Apart from `told`, all that is newly allowed is a person's own needs, going about, his things and the books. Ambiguous ones ("throw the guns overboard", "take the deck", "put her before the wind", "go to quarters") reach the free verbs and are refused in words. The master and the lookout answered 19 orders exactly as on the parent. By reading, a station with no deck to hold never reaches the changed line; I did not try a passenger.

## 6e134344: PASS WITH FINDINGS

**The census agrees (observed).** The tool, run whole at 80755670: 338 names in the census, 338 in the list, exit 0. I did not run `--write`.

**`Tripwire` is only data (by reading).** A frozen dataclass of two strings and a number, with nothing run on being made.

**B1. MUST, older, already with the builder (observed).** `books.Book` and `books.Books` turned up in checkpoints of two existing tests and are not on the list. I did not meet `scripts._Rig`; by reading it is not on the list either.

**Other names: none found (observed).** I took the names from every World left at the end of each test in 22 files, about 600 checkpoints, and from a stand-by of each tripwire kind, readings' conditions, events and intervals. Only the books were missing. Three other names came up and are no fault: a test's own fake magazine; `PosixPath`, which a court test puts on the World itself where the game puts a string; and `getattr`, for the admitted coast hooks. This is what those tests reach, not a proof.

**B2. Worth recording (observed). The commit also mends world orders.** On its parent a waiting tripwire made `trial_copy` fail, so a dry run could not be made and, by reading, world orders ran without their trial.

**B3. SHOULD (observed). The tests read `report.why`, which does not exist.** On its parent the new test fails with that AttributeError and not with the loader's words. The field is `report.checkpoint`.

**Across builds (observed).** This build's checkpoint with a tripwire, on the parent: refused by name, then replayed, and the report says so. The parent's checkpoint, on this build: opens, and says another build wrote it. Without a tripwire both ways open.

**B4. MAY (by reading).** `replay.py` cites `tests/test_checkpoint_names.py`, which does not exist.

## 80755670: PASS WITH FINDINGS

**A second `__post_init__` resets nothing.** By reading, it only adds names to two process-wide sets. Observed: `copy`, `deepcopy` and pickle each give an equal Station. By reading, `dataclasses.replace` goes through `__init__` and not `__setstate__`, and the clock's fault does not copy stations back.

**C1. Worth recording (observed). It mends more than it says.** In a fresh process on its parent, a model officer's orders after a take-up were journaled as the captain's inputs as well as the station's own acts, and that game's replay parted at the officer's first order. On this commit they are not journaled so, and the replay came to the same digest.

**C2. SHOULD (observed). One claim in the docstring is wrong.** The director's lines were already for the record only on the parent: `RECORD_ONLY_ACTORS` starts with "the director" in it. The officer's routine lines did roll up on the parent and are kept now, as claimed (asked of `events.kept` in a fresh process, not watched on the page).

**C3. MAY (by reading).** The test clears the set to stand for a new process, which is fair, but it does not try the journaling in C1. That deserves a test.

## Each new test on its parent (observed)

Each of the first three commits' tests fails on its parent and passes on its commit; with `__post_init__` not called, the third's fails. The fourth's passes on its commit and fails with its mend taken out as in D4.

## Run, and not checked

- Fast tier at da224d45: test_officer, test_captain, test_knowledge and test_between_hulls, 133 passed; 19 slow tests left out.
- The 18 further files of the name sweep, also at da224d45: 628 passed, 1 xfailed; 62 slow tests left out.
- The checkpoint truths in test_known_truths did not finish in seven minutes: no result from me.
- Not run: the whole suite, Windows, a browser, a real model or a command-line agent. No saved game of the owner's was opened.
- Not tried: two consorts at once, a player followed aboard another ship, a stopped clock with a leaving in it.
