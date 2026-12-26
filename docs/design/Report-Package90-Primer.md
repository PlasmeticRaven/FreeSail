# Package 90, carried fault 227: the primer's orders are orders the ship carries out (report)

The ships session, 22 December 2026, for the lead. Placed by nudge 355: the words mended, and the
test made to sail the blocks on a crewed ship, before the cut if it is small. It is small: words in
nine files, two tests, and one pinned size. Nothing of the game itself is changed.

**The reader of `d5c95294` passed it with one must and five shoulds (nudge 371): section 6 has what was
done for each, and where it differs from the sections above it, it is what stands.**

## In a line

- **Every order block of the primer is now sailed as printed,** chapter 24's since section 6, on a ship with her
  people aboard and the real evolutions, each order worked to its end before the next is given.
- **The words are mended in nine files.** On the old words and the old code, 18 of the blocks fail the
  new test.
- **It stands on the words' follow-up,** which mends a fault the blocks found too: the lugger refused
  the very order that her own refusal advises. So it goes in after the follow-up.
- **Two more were found and are left,** for the lead to place (section 4).

## 1. The words

Most of the lines were good orders at the wrong moment, or alternatives set side by side and read
one after the other. Three things were done.

- **What must come first is said first.** A studding sail's boom is rigged out before the sail is set;
  the topgallant masts come down before the topmasts; a royal is unbent before a new one is bent.
- **A line she refuses is printed as refused, with her words:** `bend the jib` with the jib bent;
  `bend the storm trysail` with the mainsail in its place; `dip the foresail` with the lug to leeward.
- **`# or` in a block begins it again.** The orders under it are given instead of those above, to the
  ship as the block began. A reader is told so in the primer's README. It is used in chapters 1, 3, 13
  and 18.

| Chapter | What was refused as printed |
|---|---|
| 1 | four studding sails on a ship with no sail set; the brig's, its boom in; the cutter's `strike the topmast` |
| 2 | the lugger's two dips; `bend the taille-vent` |
| 3 | rigging in booms already in; `bend a new mizzen royal`; `bend the jib`; the schooner's two storm sails; `strike the topmasts`; `fid the topmasts`; the second loosing to dry |
| 4 | the other way: `ease the catharpins on the fore` was printed as refused, and she took it |
| 13 | nineteen lines, and no test had read the chapter: a second and a third coming to an anchor in one block, weighing with no anchor down. Seven or so were for the depth alone, as the ship lay in 48 fathoms |
| 18 | `veer to seventy fathoms`, sailed in 48 fathoms where the lesson has twelve |
| 24 | `blockade Brest` is no order at the prompt: it is the director's word for another ship, and is shown so |
| 28 | the bilander's dip |

## 2. The test

`tests/test_primer.py::test_orders_block` gave each block to a stand-in that takes every order and
applies its end at once. It now makes the block's ship as the game does (`crewed_world`), in fifteen
knots of steady wind, and a line fails if she refuses it, or if she takes it and its work fails.

- **A new word in a fence, `road`,** puts her off Falmouth in some twelve fathoms, for the anchor's
  orders.
- **Chapters 13 and 19 are read by it for the first time.** Chapter 24 is still left out, since its
  orders to keep station want a squadron in company.
- **Five small cases hold the test itself:** a refused line printed as taken fails, and a taken one
  printed as refused; and `# or` does what it says.
- **The stand-in stays** for the thousand forms of the tables, which ask only whether a form is
  understood. Nothing is removed.
- **The cost:** about 610 seconds of one processor for the blocks, where it was 400; a minute here on
  sixteen workers.

## Pin moved, old beside new

| Pin | Old | New | Cause |
|---|---|---|---|
| `tests/test_agents.py`, chapter 3's size as the library tells it to a model (in two tests) | "about 11,750 tokens" | "about 11,860 tokens" | the chapter's added lines: the refusals' words, and what must come first |

## 3. The order a refusal advises

`shift the mainsail for the taille-vent` was refused with "There is no sail called the taille vent",
one line after the lugger had advised it. The words' follow-up mends it in `_sail_named`
(`freesail/evolutions/scripts.py`), as its own reader's third finding. I had mended it apart, less
widely, and took mine out.

**Held here for every ship:** `tests/test_canvas.py` asks each for every sail of hers that is bent in
another's place, and gives her the order that her refusal advises. Of 28 such sails the lugger's was
the only one refused for its words, on the trunk; with the follow-up none is.

## 4. Found and left, for the lead to place

1. **The merchant brig can never bend her storm trysail (carried fault 229).** Her file has the sail, and says it is "in the
   sail room"; her sail room's list has it not. My pick: put it in her list, after the gate, since it is
   a ship's file with its own pins. The test names her as the one exception, so its mend is told there.
2. **A wear ordered the moment a tack ends goes into irons (carried fault 230).** The frigate in 13 to 17 knots,
   with under three knots of way on her: a quarter of an hour's work, and then "Could not wear: she came
   round and lies 22° off the wind in irons". Left five minutes to gather way she wears in every trial, and
   so do eight other ships left fifteen (the corvette, the razee, the 64, the 74, the three-decker, the
   polacre, the brigs). It is fair that she fails with no way on; what is wanting is a word at the
   order, as `tack ship` has ("She has not way enough on her to stay"). My pick: carried, after the gate.
   The lesson's block now has the wear in place of the tack and not after it, as its text means.

## 5. Runs, all here

**On the hash that is named,** which is the words' follow-up at 86819b35 with this work on it:

| What | Result |
|---|---|
| Lint and format | clean |
| `tests/test_primer.py`: every block, and the small cases beside them | 177 passed |
| The same file's forms, and the rest of it | 949 passed |
| `tests/test_canvas.py`, fast tier | 57 passed |
| The grammar's book, the kinds of helm, the server, the agents, in-world and parity | 315 passed, 1 expected failure; the two of the size's pin failed and were moved, then the agents' file whole: 94 passed, 1 expected failure |
| The crew's orders, found on the way, the driver and the evolutions | 213 passed |
| `tests/test_canvas.py`, its slow tests | 3 passed |
| Every other test file that names the primer: the model's server, the director, the local runner, the officer, the captain, knowledge and readings | 256 passed |
| The same: the crews, the date and war, the map, standing, the tackle's orders, the downloads and the harbour | 384 passed, 16 skipped (13 want a browser, 3 are of a launcher that is bash alone), 1 failed: truth 7-808 makes a symbolic link, which this machine doesn't allow on any tree |
| `tests/test_known_truths.py`, the ones of the primer, the library, the chapters and the lessons | 6 passed |

**On 86819b35 itself,** whose code this hash has unchanged: `tests/test_orders.py`, 727 passed; in-world
and the tartane, 161.

**With the xebec (fcf59ce0) and the sails' keys merged in as well, on a trial tree:** the order that a
refusal advises, on every ship and both xebecs, and the blocks of the chapters those two branches
change, 45 passed.

## 6. After the reader (nudge 371): one hash on `d5c95294`

The reader passed `d5c95294` with one must and five shoulds. All are done, chapter 24 with them, and
the mays. Nothing of the game itself is changed.

### The must: an order taken and never done

Chapter 6 gave the schooner `send the fore topmen aloft to loose the fore topsail`. She took it, and
the work waited for hands for as long as anyone sailed her on.

- **The words:** all hands are called first, and the chapter says why, with the line she says when they
  are not.
- **The test:** after each order's work it asks that nothing is still in hand, and tells what the ship
  is waiting for if something is. No other line of the book needed a change for it.

### Chapter 24 is sailed whole, and is no longer an exception

- **A fence may name a scenario,** `convoy-six` or `squadron`: the block is then sailed in it, begun as
  a driver begins it, with the ship and the wind the scenario has. A fence that names another ship than
  the scenario's fails, and so does one that adds a state or a tack.
- **The readings and the signals** are the *Harpy*'s, with her convoy of six.
- **Keeping station:** no shipped scenario puts the player's own ship under a flag. So the block is the
  *Amazon*'s in `squadron.yaml`, and shows both: in no squadron the bare order is refused and a ship
  must be named; joined to the Channel squadron by a `world:` line, she takes the bare order. The test
  gives a `world:` line as the console does, and fails if the world refuses it.
- **`blockade <port>`** is out of the table of what you say, and among the director's forms.
- **Her standing orders are belayed before a scenario's block,** so that what she does is by the block's
  lines. With them kept, one harmless line came between: the book's `tend the sheets` fell while the
  spanker was being taken in, and said "Could not trim the spanker sheet: The spanker is in the gear;
  there is no sail to trim."

### The shoulds

| Should | What was done |
|---|---|
| Chapter 18's opening | It says "or off Falmouth where the block says `road`", and no longer that orders at anchor are refused |
| The wind | The README says fifteen knots of steady wind, or the scenario's own, and that in a light air or a hard blow she may refuse some of it |
| The ship under all sail | Her booms are rigged out, her yards square and the wind two points on her quarter. All four blocks sail as printed |
| A refusal of words alone | A line printed as refused must be an order that one of the primer's ships knows. Five are printed to teach the words themselves, and are listed in the test: `by and large`, `club haul`, `as you were`, `set the mizzen topgallant studdingsail`, and the standing order with a misspelt sail. A line on the list that no chapter prints fails, and so does one that some ship knows. **It doesn't see** an order she knows, said wrongly after its verb |
| The shifts' advice | It must be of the sail asked for |

**The mays:** a sentence under chapter 18's `# or`; a clause on `# or` in chapter 13; the lug's lee side
"until the wind crosses her bow or her stern"; and `# Or` with a capital begins a block again.

### The test's own small cases, twelve where there were five

New: the topmen's order never done, and done with all hands; `frobnicate the binnacle` and `set the
frobnicator`; another ship's sail, and words the book teaches; `# Or`; and a `world:` line the world
refuses. **The last caught a fault of mine:** the world logs an order it refuses under the same kind as
one it takes, so my first check passed any.

### Runs on this hash, all here

| What | Result |
|---|---|
| Lint and format | clean |
| `tests/test_primer.py`, whole: every block, the small cases, every form of the tables | 1,136 passed |
| `tests/test_canvas.py`, both tiers | 57 and 3 passed |
| Every other test file that names the primer, 25 of them, `test_orders.py`, `test_agents.py` and `test_server.py` among them | 2,437 passed, 16 skipped (13 want a browser, 3 are of a launcher that is bash alone), 1 expected failure, 1 failed: truth 7-808 makes a symbolic link, which this machine doesn't allow on any tree |
| `tests/test_known_truths.py`, the ones of the primer, the library, the chapters and the lessons | 6 passed |

**No pin moves.** Chapter 3 isn't touched, so its size in `tests/test_agents.py` stays as `d5c95294` has it.

## 7. The reader's three shoulds on `1e169901` (nudge 384), 2026-12-22

The reader passed `1e169901` with no must. This is the one small commit more, on it. Nothing of the
game itself is changed.

| Should | What was done |
|---|---|
| Chapter 6's last line taught nothing: the fore topsail was set by then, so she answered that it was | Her two refused lines come first in the schooner's block. She now says "There are no marines in this ship." and "There are no main topmen in this ship." The frigate's marines and her main topsail are put first in their block too: "The marines do not go aloft; send topmen, or a watch, to work aloft." |
| The check on work in hand passed work given up | A line fails if the log says that work was belayed after it (`evolution.belayed` or `work.belayed`), unless the line is itself a belay. No line of the book does |
| Chapter 24 didn't say that her standing orders are belayed first | It says so, with the order that does it, and what is different with her own book kept |

**The mays:**
- The signals' block has a sentence of its own on the *Harpy* and her convoy of six, with the scenario's
  file.
- In the *Amazon*'s block the flagship's station is refused after a station has been named, and taken
  right after the `world:` line. So it is that line that changes the answer.
- The ship under all sail keeps her ringtail boom in, as her ringtail isn't set.

**Plants, each caught:** a standing order that belays all work each minute (kept as a small case, the
thirteenth); and the schooner's block without `call all hands`, still red in her own words.

### Runs, all here

| What | Result |
|---|---|
| Lint and format | clean |
| `tests/test_primer.py`, whole | 1,137 passed |
| `tests/test_canvas.py`, both tiers | 57 and 3 passed |
| The 25 other test files that name the primer | 2,437 passed, 16 skipped, 1 expected failure, 1 failed: truth 7-808 again, which makes a symbolic link |
| `tests/test_known_truths.py`, the ones of the primer, the library, the chapters and the lessons | 6 passed |

No pin moves.

## 8. After the reader of 5d615747: a tack that misses stays (nudge 393)

The reader passed `5d615747` with no must and one should. It is done here, in the test alone.

- **What got by:** the blocks' test looked for `evolution.failed`, and a tack that misses stays is
  logged as `ship.missed_stays` and `ship.fell_off`. So a block of `tack ship` that missed was green.
- **What it does now:** `ship.fell_off` counts as a failure too. Of the evolutions in
  `data/evolutions`, `tack.yaml` is the only one whose failure has a kind of its own.
- **Held by** a small test: under plain sail the frigate goes about in 15 knots, and misses stays in 34.
  Without the change it fails.
- No line of the book misses stays: `tests/test_primer.py`, whole, 1,139 passed. Lint and format are
  clean, and no pin moves.
- The reader's may is left, as the lead has it: any line that begins with `belay` is let off the check
  on work given up.
