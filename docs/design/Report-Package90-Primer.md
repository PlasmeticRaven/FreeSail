# Package 90, carried fault 227: the primer's orders are orders the ship carries out (report)

The ships session, 22 December 2026, for the lead. Placed by nudge 355: the words mended, and the
test made to sail the blocks on a crewed ship, before the cut if it is small. It is small: words in
nine chapters, one test, and one line of the game.

## In a line

- **Every order block of the primer but chapter 24's is now sailed as printed,** on a ship with her
  people aboard and the real evolutions, each order worked to its end before the next is given.
- **The words are mended in nine files.** On the old words and the old code, 18 of the blocks fail the
  new test.
- **One fault of the game was found by it, and is mended:** the lugger refused the very order that
  her own refusal advises.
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

## 3. The game's one line

`shift the mainsail for the taille-vent` was refused with "There is no sail called the taille vent",
one line after the lugger had advised it. An order's hyphens are read as spaces, and the sail was
sought by its name with one. `_sail_named` (`freesail/evolutions/scripts.py`) now reads both alike.

**Held at the level of its cause:** `tests/test_canvas.py` asks every ship for every sail of hers that
is bent in another's place, and gives her the order that her refusal advises. Of 28 such sails the
lugger's was the only one refused for its words.

## 4. Found and left, for the lead to place

1. **The merchant brig can never bend her storm trysail.** Her file has the sail, and says it is "in the
   sail room"; her sail room's list has it not. My pick: put it in her list, after the gate, since it is
   a ship's file with its own pins. The test names her as the one exception, so its mend is told there.
2. **The frigate, in one narrow case, wears into irons.** In fifteen knots, topsails single-reefed and
   topgallants in, she tacks, and then `wear ship` ends "Could not wear: she came round and lies 22°
   off the wind in irons". With no tack before it, or no reef, or in 20 or 25 knots, she wears; so do the
   brig and the 74. Ten cases were tried and one fails. My pick: carried, after the gate.

## 5. Runs, all here

| What | Result |
|---|---|
| Lint and format | clean |
| `tests/test_primer.py`: every block, and the five small cases | 183 passed |
| The same file's forms, and the rest of it | 954 passed |
| `tests/test_orders.py` | 726 passed |
| The canvas, the driver, the crew's orders, the evolutions and found on the way, fast tier | 270 passed |
| The grammar's book, the kinds of helm, the server, in-world and parity | 223 passed |
