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
