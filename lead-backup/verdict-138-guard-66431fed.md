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
