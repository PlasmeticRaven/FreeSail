FAIL (on the promise's words alone; the guard's working code stands)

Read: the clock guard in merge 649e1e6f and 66431fed, on the lead's stage b162932f, against a945f8c2. The one MUST is a sentence, and can be mended in words. No exception slipped the guard, and no test's catch was given up.

## MUST

**M1. With a station aboard a ship lost in the broken second, the promise is untrue, exception and all.** OBSERVED.

`fault.py` now excepts such a game: "its replay parts from the game, and the loader says so". The loader does not always say so. Probe: a brig's captain, held by a model, orders `steer south` with no prose; the brig is done with in the second that breaks, two minutes after the seating. The save loads at the right tick, but her log has 6 lines where play had 17, and nobody holds her station. The loader's only words are "Replayed from its journal: there is no checkpoint beside the save." Her block is gone from the save, so nothing checks her log (INFERRED). Three minutes later the player's own log had parted too, and the loader said it.

The player is told less still. In every such case `player_words` says "'save NAME' keeps the game as it stood before it, and the save loads as any other", with no exception. `docs/agents/Harness.md` says the same. These words are the trunk's, not new here.

Least mend: `fault.py` says that the loader says so only where a log it can check has parted; the player's sentence and `Harness.md` get the exception. `Fault.hulls` beside the hulls left tells which ships went (INFERRED).

A fuller road, for 249 (b) too: the same saves replayed by the stations' acts gave the player's log as played in every probe, and the brig's own log and captain in the one where I compared them (OBSERVED).

## SHOULD

**S1. The list and the exception miss visitors.** OBSERVED.
- The frigate's second officer, held by a model, is aboard the brig when she is lost: his record leaves the save's top `agents`. That name is not on `OF_THE_BROKEN_SECOND`, and the replay parts (said).
- The brig's captain is away from her when she is lost: his replies go with her, though he was not "held aboard her". It parts (said).
- A station stood down before the loss loses its replies too. The list's comment says "or held once"; the sentence does not.

**S2. The new test's case with a station does not hold what the sentence says.** Its order is a `say`. The loader's "differ" there is about the director's notes, and it adds that "the log is not touched by it, and is the play's" (OBSERVED). An order that moves her, with her own log compared, would have shown M1.

## MAY

`hull_logs[]...` paths now count as listed, so the first check of the three "other seconds" no longer refuses them. The list's test still does (below).

## The questions

**(i) Caught, stopped, said, kept: yes.** `World.tick` is the trunk's, with the mark `_in_a_second` set before the try and removed in a `finally` (OBSERVED, reading). Catching `Exception` only, planted, fails 8 tests.

**(ii)** With no station aboard: loads as the second before (OBSERVED). With one: no, see M1.

**(iii)** No, see M1.

**(iv)** Nothing further found that a save would lose. The new station fields (`_left_note`, `_handed_on`, `_writes_in`) are in the state the guard re-marks (reading). A ship first crewed in the broken second leaves no difference in the save (OBSERVED).

**The builder's changes.** The nobody's journal: right; it widens what is taken out. `Fault.asks`: right; judged by the loader's own rule once the fault is on the World, it changes only what is said. The two names: right, but short by `agents` (S1). The exception: M1.

## Tests

**The earlier tests:** 72 collected ids at a945f8c2, 74 now. All 72 are present and pass; the two new ones are the 249 (a) test.

**The 249 (a) test:** without the two names both cases fail (OBSERVED).

**(a) The console's:** no catch lost. Dropping the guard's sentence fails it; dropping the package's fails it.

**(b) The list's:** no catch given up. The old list did not have the two names, so the old test never had to find them. I planted the log of a ship with no station aboard left unstruck: it fails at a945f8c2 (paths off the list) and still fails now (the names found must equal the list less the exceptions, so `hull_logs` may not appear). No log struck at all fails the same three tests in both trees. An idle name added to the list fails it.

**`tests/test_stopped_saves.py`, five tests**, each failed by its planted opposite (OBSERVED), in the file's order: the reason for no checkpoint changed; `asks` always false; either sentence dropped from the page; the mark not set; the journal's strike removed.

**249 (b):** the same. `release_done` is untouched by the merge (INFERRED).

## What I ran

Python 3.11.18, Linux, slow tests in.
- Both files on b162932f: 79 passed.
- 16 plants, 14 on the merged tree and 2 on a945f8c2, on chosen tests; each failed at least one.
- 12 probes. In two the officer never left his ship, so they show nothing of visitors; a third did it properly.

Ships were lost by the game's own `release_done`, called at the second's end, not by a true foundering.

## Not checked

Journals, `replay.py` and `remote.py` beyond what the guard uses; other test files; Windows; a browser; a true sinking; a fault in a long game.

# The commit on top, c7318ac8

PASS

Read on the lead's stage 5b5f19e8. M1, S1 and S2 above are answered. No MUST and no SHOULD.

## 1. Is the promise true now? Yes, in every case tried (OBSERVED)

| Ship lost in the broken second | Cases |
|---|---|
| the brig, marked done (the builder's test) | nobody held aboard; her captain, silent orders; the same stood down before; our officer aboard her; her people aboard us |
| the brig, truly foundering by her own water's rule | the first four of those, and once let go by the game's own release on the minute |
| our own manned launch | swamped; hoisted in |

In each, the stopped game's save differs from the save of the second before in nothing off the guard's list (in my seven, in nothing at all). It loads to the same lines, digest and heading for every ship, the same stations, and no word of a parting. In my seven the replay by the stations' acts agrees too.

The player's sentence, `Harness.md` and `fault.py` are true as they stand. The old exception and the two names are gone.

## 2. The hull put back

- **Ticked:** no. Two more ticks raised `ClockStopped`; the fault and the tick stayed the same (OBSERVED). A second fault cannot reach `_put_back`, for the clock refuses first (reading).
- **Released twice:** no. Letting go has already parted her from her vessel, so a second call to the release passed her by and she stayed (OBSERVED).
- **Drawn:** the page's snapshot with the mend and without it is the same but for the sails' random keys. The driver's snapshot and drawing raise nothing (OBSERVED).
- **A station leaving after the stop:** her captain, and our officer aboard her, stood down by the door. The next save loads with each released, the note in the journal and the line in her log, and nothing parted (OBSERVED). Being among the hulls again, they are also reached by the word that the clock is stopped (INFERRED from the list it is sent by).
- **The checkpoint:** none was written (OBSERVED).
- **The followed ship:** one that founders is not marked done, so she is not let go of and the mend is not needed (OBSERVED once).

## 3. The line in `World.tick`

Nothing changes while no second breaks: the copy is only read, and only on a fault. The game's own dict, its order and its hulls are untouched (reading). Cost with two hulls: about 110 billionths of a second a tick, against about 100 before (OBSERVED).

On a fault, the same dict is emptied and refilled, not replaced, so every holder of it sees her. The order is as before the second, with any ship made in it last (OBSERVED for the order).

## 4. The five-case test

Each case does what it says. The captain's two orders are asserted given, and they move her with no prose; the officer is asserted to be in her and not in ours; the visitors are asserted aboard us.

- `_put_back` removed: all five fail. The officer's case names both `agents` and `hulls`.
- She is put back only after the logs are struck: her captain's case fails.
- She is put back out of her place: all five fail.

The list's test is the trunk's again but for a word of its description, so its catch is the trunk's.

## 5. `tests/conftest.py`

Whole. All five new entries name real cases. The lists' own test passes, but checks only a test's name and not its case. The check at collection does read the case: I planted a wrong one and it was refused when the file was collected.

All 72 of the guard's earlier test ids are still there; 77 now.

## MAY

- The first paragraph of `fault.py` has one short line left from the rewording.
- No test holds a station's leaving from a ship put back, nor a boat lost in the broken second. Both work by my probes.

## What I ran

Python 3.11.18, Linux, slow tests in, at most two workers.
- `test_clock_fault`, `test_stopped_saves`, `test_conftest_lists`: 85 passed.
- Nine probes that count: seven losses, the page with and without the mend, the cost. My first run of the losses was wrongly built (the foundering came before the second had begun, and the leaving by a road no door takes); I mended the probes and ran them again. A tenth, of the followed ship, stopped at its own check, which is how I know she is not let go.
- Three plants in the mend and one in the slow list, as above.

## Not checked

Your six files' run and the cloud's; Windows; a real browser; two ships lost in one second; a reader on another thread at the moment the dict is refilled; 249 (b), which is not in this commit. No command-line agent program was started.

# The second commit on top, 470deecb

PASS WITH FINDINGS (no MUST; one SHOULD)

Read and run on the lead's stage a70d487e, which holds 1aac5c5b above it. A station moved in the second that breaks is back where it was, and its leaving is kept by a load of either road.

## 1. Is the promise true where the second moved a station? Yes, for what a save loads as (OBSERVED)

| Moved in the broken second | Loads as the second before, both roads | Leaving for good kept, both roads |
|---|---|---|
| our officer, by boat across; with a note in his journal too | yes | yes |
| our officer, by boat home | yes | yes |
| the launch hoisted in, a station in her | yes | yes |
| our officer made master of a prize | yes | yes |
| two visitors put home, and their ship then lost | yes | his leaving loads; the bar not asked |
| a station handed to another man | yes | yes |
| an officer stood down as a captive; a ship striking | the station is held again, as the guard's list says | yes |
| the player's own seat, by boat across | yes, seat and all | it has none |

"Loads as" means: every ship's lines and digest, every station's place, no word of a parting. The striking ship was tried for the leaving alone. An officer of ours in the launch as she is hoisted in was tried without a load: he is back in her and nothing is off the list.

**The player's seat** is not put back in the stopped game. The save is right all the same: it loads him at his own station. Until then the stopped game has his seat aboard the other ship.

## SHOULD

**S3. A trace of the second stays in the save, off the guard's list.** OBSERVED, for the officer across, the prize's master and the player's seat. Moving a station enters its journal under a new name aboard the ship it goes to (`journal_of`, called by `move_to`), and that entry is not taken out. So the brig goes from `hull_logs` to `hulls` in the save, with our officer's journal under her as well as under ours. `OF_THE_BROKEN_SECOND` does not name it. No load was harmed and the loader said nothing. It is older than this commit (INFERRED: the move is untouched). Least mend: hold each ship's `agent_journals` with her stations and put it back; or name it on the list.

## 2. What the World holds each second

- **Stale or shared:** no. New lists are made at the start of each second and dropped at its end; they hold references, and only a fault reads them (reading). A station released in the second is put back as it now is, released. One seated in it stays, and is in no save. A ship made in it keeps her place at the end.
- **While no second breaks:** nothing is changed (reading).
- **Cost, two ships and two visitors:** 1.3 millionths of a second, against 0.24 for the hulls alone. That game's second took some 8,900 on this busy machine. The builder's figure is higher than mine; both are nothing beside the second.

## 3. Roads by which it could go wrong

- **Put back to a ship gone for good:** only ships that were there the second before are put back, so none.
- **Bound twice:** no. In every probe each station was in one place only, under its own name, with its world and its agent agreeing (OBSERVED).
- **Another's journal:** no. The journals each ship lists were as before in every probe, but for S3's second entry, which is the same man's.
- **A station seated in the broken second under a name that one put back needs** is dropped from the ship. I know of no road in a tick that does it (INFERRED).

## 4. The tests

| Taken out | Across | Home | Launch | Captain's ship lost |
|---|---|---|---|---|
| the stations' part alone | fails | fails | passes | passes |
| the whole of `_put_back` | fails | fails | fails | fails |
| the journal's line alone | passes | passes | passes | passes |

This is as the builder says. Each boat case is run to the very second the boat moves him, and asserts it. In the launch case the station is the launch's own and does not move: it is the ship that is put back.

## 5. `tests/conftest.py`

Whole: the four new entries name real cases, by the check at collection and the lists' own test.

## 1aac5c5b and the guard

Read only where it touches. It adds two fields to a save (`left_out`, `leavings_kept`), written by a load and never by a tick, so the guard has nothing of theirs to strike. I found no clash.

## MAY

- The save's `station_acts` lacks the player's seat's last state when the seat was moved. The load did not need it.
- The line that puts back the journal is held by no test.
- A test of our own officer in the launch as she is hoisted in would show a station moved there; it works by my probe.

## What I ran

Python 3.11.18, Linux, slow tests in.
- `test_clock_fault`, `test_stopped_saves`, `test_conftest_lists`: 89 passed.
- 13 probes that count, one of them the cost. One other was wrongly asked (a kind of station that does not exist) and was done again rightly.
- Three plants, each on the four new cases.

## Not checked

Your eight files and the cloud's run; Windows; a real browser; the player's seat coming home; a prize truly taken (I called the game's own function for the station's move); a leaving in a game whose ship the replay has not (1aac5c5b's own ground). No command-line agent program was started.

# The third commit on top, ccf102e9: the guard's part

FAIL (one MUST, in play and older than this commit; the guard's own part is sound)

Read and run on the lead's stage 2ac7a325.

## MUST

**M2. A model still aboard when its ship goes can leave for good and be seated again.** OBSERVED, through the browser game's own door, for a brig that foundered and for the launch hoisted in on the clock, each let go in a whole second.

The model held the watch aboard her. When she was let go the game did not release it, so the door still held its station. It then sent `opt_out` with `final`. The game answered "left the game: Enough, for good". Asked for our own ship's watch next, the game seated the same model at once, without a question.

`keep_leavings` copies the leavings there are at the moment she goes. One made after that is written on a station no ship of the game has, and nothing keeps it. The same holds for a model stood down aboard her that withdraws for good after she is gone: it is told "you are not seated again in this game", and only its stand-down is kept.

| | in play | by the checkpoint | by both replays |
|---|---|---|---|
| left before she went | barred | barred | barred |
| left after she went | **seated** | **seated** | barred |

Older than this commit (INFERRED), but it is the fault the commit says it mends. Least mend: where a leaving is written (`_release`, `_left_after_release`) and the station's ship is no longer among the game's, keep it on the game there too, by the same list.

## 1. The leavings kept, and "once" (OBSERVED)

- **Done with in a whole second** (a brig foundering, the launch hoisted in), the model gone before: kept in play, by the checkpoint and by both replays. One who left by its own word is asked again; a stranger is not touched.
- **Lost in the second that breaks and put back:** her leavings are on her stations again and off the game's list. A leaving kept there from before stays. Nothing of the save is off the guard's list, and the save loads the same by both roads.
- **A launch manned again:** she has the same id and name, and begins with no leavings. Hoisted in a second time, after a third model left her, the list holds three, each once.
- A leaving is told apart by who left, when and how, never by a ship's name, so it cannot land on another ship of the same name (reading).

## 2. The guard while no second breaks, and what `_put_back` restores

Unchanged (reading). `given_back` runs only when a second has broken, after the ships are back, and touches the kept list alone. S3 and the player's seat stand as they were.

## 3. The record-only line

- **When its second breaks:** struck from the log and the inputs with the rest, the digest as before (OBSERVED, with such a line written in the broken second).
- **Who sees it:** no station's sample or `read_log` (OBSERVED by the builder's test, which I ran). The browser's and the console's play logs leave out every line of such a kind, by the same rule (reading, not run in a browser).

## 4. The mends taken out, each against the whole of `tests/test_ship_not_there.py`

| Taken out | Fails |
|---|---|
| leavings kept as a ship goes | the leaving in play; the ship put back |
| given back by the guard | the ship put back |
| the kind record-only | the question put again, both forms |
| "taken up aboard" for the first ship's boat only | that test, both forms |

## MAY

The key has no `final` in it. If one model left two stations in the same second, both by its own word and only one for good, giving back could drop the final one: shown on a made case, and I know of no road to it in play.

## What I ran

Python 3.11.18, Linux, slow tests in, two workers, none of my own runs overlapping.
- `test_clock_fault`, `test_stopped_saves`, `test_ship_not_there`, `test_conftest_lists`: 111 passed.
- Nine probes, two of them through the door. The door's needed several tries to get its consent record right, and one other was set up wrongly; only the mended runs count.
- Four plants.

## Not checked

Your eight files and the cloud's run; Windows; a real browser; a model visiting aboard a lost ship that leaves afterwards (the same road by reading); the loader's words and the rest of `left_out.py`, which are the other reader's. No command-line agent program was started.

# The fourth commit on top, d24a1b6f

FAIL (M2 is met; one new MUST comes of telling ships by name; one older MUST found beside it)

Read and run on the lead's stage 459af941.

## M2: met (OBSERVED)

My own case, through the game's door: a model at the watch aboard a brig that founders, let go in a whole second.

| Model when she went | Then | Asked for our watch |
|---|---|---|
| aboard still | leaves for good | refused, and told why |
| stood down aboard her | leaves for good | refused, and told why |
| aboard still | leaves by its own word | the question first |
| stood down aboard her | leaves by its own word | the question first |

The two for good hold also by the checkpoint and by both replays, in this build's form and another's. Our officer visiting aboard the lost brig, who then leaves for good, is barred by the checkpoint and by both roads.

**My may (the key): met.** The case I made before now stays barred. **The builder's gap, `final` tested on the key alone, does not matter:** giving back was the place it could bite, and my probe runs it.

## MUST

**M3. A game played on after such a load loses a ship at the next replay.** OBSERVED, new with this commit.

Two brigs were made, X and Y; the replay had only Y, under X's number. That first load is right: Y is given nothing of X's. The game was played on. One model left Y's watch for good and a second was seated there. Saved, and loaded again by replay, in this build's own form:

- Y's station is empty. The model holding it is gone from the game, and what was done aboard Y is left out.
- The player is told "the X was not there in the replay", of a game that never had her.
- The model that left Y is still barred, but its leaving is said to be at "the officer of the watch of the X's station". So a leaving is tied to the wrong ship.

Both roads do it. The number is still X's in the save (`left_out` is read before the ships there are), so `_is_her` refuses Y. With names not asked in the later load, the same save loaded with Y's station held, her leaving under her own name, and nothing said. Before this commit that later load was right by the count of the record (INFERRED). A checkpoint beside the save hides it (INFERRED).

Least mend: past the place in the record up to which a ship was left out, a ship of that number is this game's own, and her name is not asked. A test should play on aboard Y, save and load.

**M4. A model that left for good at the consent question is asked again, once another ship is followed.** OBSERVED; the trunk's code, not this commit's.

The leaving is a line in the log of the ship followed then, and `_final_at_consent` reads only the log of the ship followed now. The player is in the launch, or follows the X, and the model answers with a final `opt_out`. It is told that it is not asked again in this game. When the launch is hoisted in, or our own ship is followed again, the bar is gone: in play, by the checkpoint and by both replays.

By the door: refused (409) while the launch is followed. After she is hoisted in, the plain request is stopped only by the consent record (403), and the owner's ask-again opens the question (200). The project's own test wants 409 there. No model was seated unasked. Least mend: keep such a leaving on the game, by the list this package has now. Whether it belongs in this package is the lead's to say.

## SHOULD

**S4. A "no" can be lost by the acts' road.** OBSERVED on a made case. A model that left by its own word is asked again after its ship is gone, and says no. The answer is kept on the game. Where the replay still has the ship, her station has the leaving without the answer; the kept one is dropped as already there, and the question is due once more. This needs a replay that parted from the play. It bars nobody wrongly and seats nobody unasked. Least mend: as the kept one is dropped, carry its answer to the station's. With the launch hoisted in as played, the "no" holds by every road.

## Your other questions

- **Can a load let a model that left for good be seated?** Not by this commit's changes, in any road I tried: the bar goes by the model's name, whichever ship it is said of. A ship refused for her name leaves her leavings on the game all the same.
- **Attached to the wrong model?** No: nothing here changes whose a leaving is (reading). **To the wrong ship?** Yes, M3, in what is said. Two ships of one name cannot be told apart, and one could have the other's station; the bar holds all the same (reading).
- **The guard:** unchanged. Nothing here touches the tick or `_put_back` but the key, which makes giving back safer (reading).

## What I ran

Python 3.11.18, Linux, slow tests in, at most two workers.
- `tests/test_ship_not_there.py`: 36 passed.
- 11 probes, then three more to pin M3 and M4, one of them run again with the owner's ask-again added.

The brig was sunk by her own water's rule from my hand, which no save records; so by the acts' road she was still afloat in the replay, and the leavings were read from her station there.

## Not checked

The followed ship's orders, bindings and seat, which are the other reader's; Windows; a real browser; your local run and the cloud's. The owner's saves were not opened, and no agent program was started.

# The fifth commit on top, 7535afa2 (and the slow marks, fe45c604)

PASS WITH FINDINGS (no MUST; two SHOULDs)

Read and run on the lead's stage 73387255. M3 and M4 are met. S4 is met for the load it was found in, and not for the one after.

## M3: met (OBSERVED, both roads, this build's save and another's)

- **My scene, X and Y:** played on aboard Y, saved and loaded. Y's station is held by the model that sat there, with its journal; the model that left her watch for good is barred, and its leaving is said to be the Y's; nothing is said of the X.
- **X, Y, Z:** nothing of Y's is aboard the Z. The player is told that the Y was not there, and X's and Y's parts are both kept.

## M4, carried fault 281: met (OBSERVED)

I left for good at the question by the game's door, with the launch followed and then hoisted in, and with the X followed and then our own ship.

- **Every station:** refused (409) at the watch, the watcher's and the captain's, on the plain request and at the owner's ask-again. Another model is asked as ever (200). So "not asked again in this game" is held for every station.
- **Roads:** barred in play, by the checkpoint and by both replays, in this build's form and another's.
- **Can the line be lost?** Not by any way I tried:
  - A load to the tick of the "no", or later, has it. A load to the tick before has not, for it had not been said.
  - Where the ship followed is not there in the replay, it is kept, and through two saves more.
  - A second that breaks after it leaves it in place. One said after the clock is stopped is kept too.
- **The list of inputs** is cut in one place only: the guard, for what is later than the last whole second (reading). The line names the model by its own name, so it cannot count for another (reading).
- **The consent conversation** and `docs/agents/consent/` are not in the commit's diff.

An older save has the same line in its inputs, by the way it was always written (INFERRED; none was tried).

## SHOULD

**S5. The admitted hole is real, and wider than admitted.** OBSERVED. Where a ship was done with before the save and is not in the replay, the next ship has her number, and by the acts' road she is given all that was the other's.

- **What is put where:** Y's model is held at the Z's watch, with the journal it wrote aboard Y, and the leaving made aboard Y is said to be the Z's. The Z's own model is left out. The loader takes this road of itself for another build's save with a station held.
- **What the player is told:** that the game parted, and that the Z "was not known for herself" and her station "is left empty". Nothing is said of the Y.
- **It needs no earlier load:** with X and Y alone, X done with and then not there, X's model and journal went aboard Y by the acts' road. The loader took the transcripts' road for that save, and there nothing was misplaced.
- **No leaving, consent or refusal goes to the wrong MODEL.** Whoever left for good is barred still, under its own name; only the ship is said wrong.

Not a must by the lead's measure, since no model answers for another's word. But a model sits at the watch of a ship it never took. Least mend: keep a ship's number and name in the save as she is let go.

**S6. The "no" of S4 is lost at the second load.** OBSERVED. By the acts' road the answer is now on her station, and by a checkpoint it stays. Saved again and replayed, by either road, the question is due once more. The answer was put on the station after the record was made, and is in no act. I forced the first load to the acts' road; by the road the loader chose, three loads in a row kept the "no". Least mend: keep the answered leaving on the game as well, or put the answer in the record.

## The other reader's parts, where they touch a leaving

`_less_those_there` drops a kept leaving only where a station has the same one, `final` and all, and the bar held in every probe. `names_of` takes the save's own ships first, which M3 rests on. `manned_anew` touches only what the replay notes of ships let go. I found nothing against them for the guard.

## The slow marks, fe45c604

- The ten exist by those names: `-m slow` collects exactly ten in the file, and they are the ten listed.
- Without `--slow`: 48 pass and 10 are left out. With it, all 58 run.
- Nothing else changes: 19 lines are added to the one list, none taken away. `tests/test_conftest_lists.py` passes.

## What I ran

Python 3.11.18, Linux.
- `test_ship_not_there`, `test_conftest_lists`, `test_clock_fault`, slow ones in: 142 passed. The first without its slow ones: 48 passed.
- 15 probes. Three of them failed at first by an import of mine and were run again.
- Four plants, each failing the test that should hold it: the bar read from the followed ship's log; the old names kept; no name asked past the place; the answer not given.

## Not checked

The followed ship's words and counts, the launch's second trip and the first ship's name, which are the other reader's; an old save; Windows; a real browser; your twelve files. The owner's saves were not opened, and no agent program was started.
