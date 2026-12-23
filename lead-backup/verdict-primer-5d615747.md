PASS WITH FINDINGS: no must; my three shoulds are done and true in play; one new should, a tack that misses stays still passes the blocks' test, and no line of the book does it.

Read: `git diff 1e169901 5d615747`, all four files. Tried: the tree wtPrimer3, and a scratch copy of my own for the plants, now removed. 22 December 2026.

## MUST

None.

## SHOULD

1. **A tack that misses stays is green.** `tests/test_primer.py`, `sail_block`, the `failed` line, which looks for `evolution.failed` alone.
   - A missed tack is logged under other kinds: `ship.missed_stays`, then `ship.fell_off` (`data/evolutions/tack.yaml`, `on_fail`).
   - OBSERVED: a block of `tack ship` alone, on the frigate, in thirty and in thirty-four knots. She says "Missed stays: she fell off on the old tack" and stays on it. The test is green. The brig there says "Missed stays and wore round", and is green too; she did come onto the other tack.
   - It is older than this hash, and I had not seen it before. No line of the book does it: I searched the logs of my own sailing of the whole book on the last two hashes. So it is no must.
   - Least mend: count `ship.fell_off` with `evolution.failed`. INFERRED: tack is the only evolution whose `on_fail` has another kind; I read the kind of each in `data/evolutions`.

## MAY

1. The exemption is by the line's first word, `belay`. So `belay standing order "x"`, which gives up no work itself, would be let off as well. The book works each order to its end first, so nothing turns on it today.

## 1. Chapter 6

OBSERVED, both blocks typed at the console as written:

| Line | Her answer, word for word |
|---|---|
| 72, the marines aloft to the main topsail | "The marines do not go aloft; send topmen, or a watch, to work aloft." |
| 88, the mainsail with the marines | "There are no marines in this ship." |
| 89, the main topmen to the fore topsail | "There are no main topmen in this ship." |

All three are the game's own, and each is what the chapter teaches. Every other line of the two blocks does as printed: the schooner's topsail is set in 607 s, her foresail in 202 s.

## 2. The mended test

**What it held before, and holds now.** A line printed as taken was red if refused, if its work failed, or if work was in hand at the end. All three stand, in the same order and unweakened. A line printed as refused is judged as it was. New: a line is red if the log says `evolution.belayed` or `work.belayed` after it, unless it begins with `belay`. I read each place in the game that writes a "belayed" line for work, and all use one of those two kinds.

**Does anything caught before now pass? No.** OBSERVED, still red, each with its own words: a refused line printed as taken; a taken one printed as refused; a studding sail with its boom in; the topmen without all hands; a wear that ends in irons. The all-sail check changed in one point: the ringtail boom must be in, where it had to be out. That is right, since orders leave it so.

**My own plants, OBSERVED:**

| Plant, a standing order beside `set the fore topsail` | Result |
|---|---|
| belay that work by its name, each minute | red, "its work given up" |
| belay it by its sail, at two minutes | red |
| furl the same sail, at two minutes | red |
| take in the same sail, at three minutes | red |

A tack that misses is the one I found that gets by (SHOULD 1). Yours, belaying all work each minute, is the thirteenth small case, and passes as a case.

## 3. Chapter 24's standing orders

True in play. OBSERVED at the console, three ways: with `belay all standing orders` given first; with her own book kept; and typed at once. Every line of the *Amazon*'s block is taken or refused as printed, all three ways. With her book kept, it trims her sails besides, as the chapter says; it is then that she says "Could not trim the spanker sheet: The spanker is in the gear". Belayed, she does not.

## 4. The mays

- **The signals' block** has its sentence, and it is true: the *Harpy*, brig, `convoy-six.yaml`. A model served that section alone now has it.
- **The flagship's station** is refused at line 34 ("The ship is in no squadron: name the ship to keep station on.") after a station has been named, and taken at line 36, right after the `world:` line. OBSERVED. So the block now shows what that line does.
- **The ringtail boom** is in.

## 5. Run

On wtPrimer3, `tests/test_primer.py --slow`, two workers: **1,137 passed in 53 minutes 45 seconds**, on a loaded machine. It is the builder's number. My short console probe ran beside it for some minutes; the plants waited until it was done.

## Not checked

- `tests/test_canvas.py`, `test_agents.py`, and the other files the report's section 7 names.
- Lint and format: yours.
- The book whole at the console on this hash. I sailed chapter 6's two blocks and all of chapter 24; the rest is unchanged since the last, where I sailed it whole.
- The browser's prompt and the model's door.
