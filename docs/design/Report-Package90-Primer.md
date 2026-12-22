# Package 90, carried fault 227: the primer's orders are orders the ship carries out (report)

The ships session, 22 December 2026, for the lead. Placed by nudge 355: the words mended, and the
test made to sail the blocks on a crewed ship, before the cut if it is small. It is small: words in
nine files, two tests, and one pinned size. Nothing of the game itself is changed.

## In a line

- **Every order block of the primer but chapter 24's is now sailed as printed,** on a ship with her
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
