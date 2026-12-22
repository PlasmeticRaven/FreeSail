PASS WITH FINDINGS: my must is mended and held by the test; every line of the book is taken or refused as printed; one refusal in chapter 6 now comes for another reason than the chapter gives.

Read: `git diff d5c95294 1e169901`, all nine files. Run: the stage wtPrimer2, and my own copy of 1e169901 for the plants. 22 December 2026.

## MUST

None.

## SHOULD

1. **The mend of chapter 6 hides the refusal its last line teaches.** `docs/primer/06-the-watch-and-the-log.md:93`, `# rejected: send the main topmen to loose the fore topsail`.
   - The chapter says why she refuses: "The schooner has no marines and no main top".
   - OBSERVED: the fore topsail is now set four lines above, so she answers "The fore topsail is already set." On a ship with it furled she answers "There are no main topmen in this ship."
   - She still refuses, so the test is green. A model would learn the wrong reason.
   - Least mend: put the two refused lines first in the block. OBSERVED: at the start she gives both refusals for the right reasons.
   - The same thing was there before, at line 79: `send the marines aloft to loose the main topsail` is answered "The main topsail is already set", not that marines do not go aloft.
2. **Work given up passes as work done.** `tests/test_primer.py`, `sail_block`.
   - OBSERVED: I put `standing order "stop": every minute then belay all work` in place of `call all hands`. The topsail was never set, and the test was green.
   - No line of the book does this today: no "Belayed" for any order, over the 885 lines I sailed outside chapter 24. So it is no must.
   - INFERRED: the game has one such end of its own, a heave-to's canvas belayed after ten minutes without hands (`runner.py`, `_canvas_waits`).
   - Least mend: fail on `evolution.belayed` where the block has not itself ordered a belay.
3. **Chapter 24 does not say that the standing orders are belayed first.** The test belays them. A player who starts `squadron.yaml` has the starter book.
   - OBSERVED at the console with the book kept: every line is still taken or refused as printed. At line 36, `keep station`, she also says "Could not trim the spanker sheet: The spanker is in the gear; there is no sail to trim."
   - It is harmless, and the builder's report tells of it. The chapter and the README do not. A clause in either would do.

## MAY

1. The signals' block names its scenario only in the fence (`convoy-six`). The words about the *Harpy* stand with the first block, two sections up, and a model served that section alone does not get them.
2. Chapter 24, lines 36 and 37: `keep station` and `keep your station` do not show what the `world:` line did, because a station has been named two lines before it. OBSERVED: with the `world:` line taken out both are still taken, and only line 38, the flagship's, is refused. The test still goes red, so the block holds.
3. The all-sail ship has her ringtail boom out as well. `rig out the studdingsails, both sides` leaves it in. No line of the book turns on it.

## 1. The must

- **Sailed as printed, at the console:** all hands called; the topmen's order done in 607 s, the topsail set; `pipe down`; the foresail set in 202 s. OBSERVED.
- **Planted:** `call all hands` taken out. Red: "06-the-watch-and-the-log.md:88 (schooner ...) 'send the fore topmen aloft to loose the fore topsail' was taken, and is still in hand after 5400 s", with her words about three hands.
- **Other blocks:** none red. The longest work in my own sailing of the book was 2,997 s, `come to an anchor in twelve fathoms and veer to fifty fathoms`; the next was 1,657 s, `fid the topmasts`. Both are well inside the 5,400.
- **Fooled by work given up:** yes, SHOULD 2.

## 2. Chapter 24

Typed at the console in the scenarios the fences name, three ways: the first orders done and the standing orders kept; at once, with the first orders still in hand; and with the standing orders belayed.

- OBSERVED: **every line is taken or refused as printed, all three ways.** The one odd line is SHOULD 3's.
- The `world:` line is answered "Amazon joins the Channel squadron", and the bare order then says "Keeping her station on Medusa in the Channel squadron".
- **Which scenario:** told plainly in the words for the readings and for keeping station; for the signals, by the fence alone (MAY 1).
- **The `world:` line:** told plainly, in the chapter ("yours as the game's owner, or the director's") and in the README.
- **`blockade <port>`:** out of "You say", and among the director's forms as `ship "X": intent blockade <port>`.

Planted, OBSERVED, all red: the `world:` line lost (line named); the line joining a ship that is not there (line named, "was refused"); the fence naming the cutter for `squadron`; the standing orders kept.

## 3. The five shoulds

1. **Chapter 18's opening:** true now.
2. **The README** names fifteen knots of steady wind, or the scenario's own, and says she may refuse some of it in a light air or a hard blow. True by what I saw at 6 and 25 knots on the last hash.
3. **The all-sail ship can exist.** OBSERVED: from a furled ship with the wind on her quarter I gave `set plain sail`, `brace the yards square`, `rig out the studdingsails, both sides`, `set all sail`. She came to the same 32 sails set and the yards square. The test's own ship ran fifteen minutes so with nothing carried away. All four blocks sail as printed, at the console and in the test. With the booms put back in, the preset's test is red.
4. **A refused line must be an order.**
   - `# rejected: frobnicate the binnacle`: red, line named. `brace the binnacle`: red as well.
   - A real order put on the taught list: red. A line on the list that no chapter prints: red.
   - The limit is as the builder states it. OBSERVED: `reef the topsails, seventeen elephants` passes.
   - I read every refusal the ship gives in the book. Some are of the kind the limit lets through, and all are meant: `veer to the moon`, `lay out a kedge to the moon`, `get under way on the moon`, `heave to on the weather tack`, `tack ship on the larboard tack`, `weigh twenty fathoms`, the bad courses of the helm (`steer west two` and its like), `umpteen fathoms`, Timbuctoo and Atlantis. I found none there by accident.
5. **The shifts' advice:** the cutter made to advise the storm jib for her trysail is now red.

## 4. The mays

All taken: the sentence under chapter 18's `# or`; the clause in chapter 13, clear and in the right place; `# Or` with a capital, with a small case of its own; and the lug's "bow or her stern".

## 5. The sizes

What the library computes, OBSERVED:

| Page | d5c95294 | 1e169901 and the stage |
|---|---|---|
| Chapter 2 | about 5,960 | about 5,970 |
| Chapter 3 | about 11,860 | about 11,860, not touched |
| Chapter 6 | about 4,420 | about 4,510 |
| Chapter 13 | about 7,680 | about 7,710 |
| Chapter 18 | about 8,260 | about 8,300 |
| Chapter 24 | about 2,090 | about 2,320 |
| README | about 3,530 | about 3,610 |

Only chapter 3 has its figure pinned in a test, and it stands. No pin needed to move.

## 6. Anything else in the nine files

Nothing that is not one of the above. No code of the game is touched. In the report, "Every order block of the primer is now sailed as printed" is true.

## Run

- Stage, `tests/test_primer.py tests/test_canvas.py --slow`, two workers: **1,196 passed in 27 minutes 31 seconds**. That is the session's 1,136 and 60.
- At the console: every block of the book, 885 lines outside chapter 24; chapter 24 three ways. The one mismatch my driver marked is 7:379, a refusal the console gives in words without logging one, as on the last hash. No finding.
- Thirteen plants in my own copy, now removed. Never more than two test processes at once; one short console probe (chapter 24) ran beside the stage tests. The stage's status and diff are as I found them.

## Not checked

- `tests/test_agents.py`, and your 888: not run by me on this hash.
- The browser's prompt and the model's door.
- The blocks in other winds on this hash; my figures are from the last.
