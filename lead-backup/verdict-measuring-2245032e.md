PASS WITH FINDINGS (two musts, both small; I would not merge it before they are mended)

Read: 2245032e1, on the stage 92f7b32f, against be8fab3c. Nine new files, nothing existing touched. Every run was in a copy of my own, since removed; the stage was not changed.

# MUSTS

**M1. `midserve.py` silently passes over a road that a refusal names, so it does not measure what the page says.** (run)
- `roads.orders_named` knows the verbs runs, shifts, takes, sets, reefs, lets and fills. The game also says "'wear ship' **brings** her round" when `tack ship` is refused for want of way (`freesail/evolutions/runner.py` line 3121). `tack ship` is one of the script's own five orders.
- `midserve.py polacre --knots 45 --state "" --waits 3 --orders "tack ship"` prints "0 roads named, 0 served" and nothing else.
- My probe (seed 7, three seconds in) met that refusal 8 times in 8 with the polacre at 45 knots and 2 times with the merchant xebec at 45. No other quoted order went unread for those two ships, the xebec at 35 or the brig at 45.
- So a tally such as "73 of 74 served" can leave out roads that were named and never tried, and `wear ship` is the order the report says did not serve.
- Least mend: add `brings` to the verbs, with a case for that sentence in the parametrized test. Better as well: print any refusal that quotes an order the reader did not read, so the next new verb is not lost in silence.

**M2. The tests pass while scripts print wrong figures.** (planted, one at a time, each run twice with the same outcome)

| Planted | The tests |
|---|---|
| `with_work_in_hand` yields nothing (measures nothing) | caught, 3 fail |
| `two_trees.py` writes in the parent of its `--out` folder | caught, 1 fails (the file is missing where it should be) |
| `midwork.py` gives every order to one world, not to copies | caught |
| way unsigned (sternway read as headway) | caught |
| `two_trees.py` does not put the tree on PYTHONPATH (run once) | caught |
| `two_trees.py` also writes a stray file into the new tree | **missed** |
| `two_trees.py` treats a run cut off by the limit as whole (so two cut off are "the same") | **missed** |
| `berths.py`: metres doubled | **missed** |
| `scud_warning.py`: crossings of her stern always 0 | **missed** |
| `scud_warning.py`: gaps ten times too long | **missed** |
| `scud_warning.py`: most strain always 0 | **missed** |
| `scud_warning.py`: the gale never comes on | **missed** |
| `scud_warning.py`: a tried order's count includes what was said before it | **missed** |
| `scud_warning.py`: orders tried from the hour's end, not the first warning | **missed** |
| `astray.py`: the gale never comes on in the copies laid to | **missed** |
| `astray.py`: the orders a refusal names are never followed | **missed** |
| `midserve.py`: every road ending in `scud` serves | **missed** |
| way printed in metres a second, called knots | **missed** |

- 13 of 18 missed. The builder's "18 planted, all caught" may be true of those 18; it does not show that the printed figures are held.
- Least mend, the ones that matter most:
  - a two-trees case with a script that sleeps past a small `--limit`, expecting NOT WHOLE and 2. This is the page's own second way of being misled;
  - Morlaix's metres in a band about 61;
  - a small made-up log for `scud_warning.py`, or its count, gap, crossings and strain checked against the world's log;
  - the wind's strength checked in `scud_warning.py` and `astray.py`;
  - one named order in `astray.py`'s output;
  - one `scud` road that does not serve;
  - way checked against `units.ms_to_knots(d.u)`;
  - both trees' file lists unchanged after a `two_trees.py` run.

# SHOULDS

**S1. The page does not say that a second checkout is measured with the first one's game.** (run)
- The page says "from the repository's root, with the installed command done". The install is editable and points at one checkout. In my copy, with a change planted in its game, `python tools/measuring/midwork.py ...` from the copy's root showed the change 0 times; with `PYTHONPATH=.` it showed it 3 times.
- The ships' files come from the current folder, so such a run mixes one build's game with another's ships and says nothing. `two_trees.py` is safe from this. The docstring of `roads.py` says it; the page, which tells a builder to make a second checkout, does not.
- Least mend: `PYTHONPATH=.` in the page's commands with a sentence why. Better: each script prints, on stderr, where its `freesail` came from, or refuses one that is not under the current folder.
- It is a should and not a must because the page is true in the checkout where the install was made.

**S2. `two_trees.py` can say "the same" of two builds that differ, when given a script that lies at a tree's root.** (run)
- It takes "a path to one", and Python puts the script's own folder before PYTHONPATH. `midwork.py` and `roads.py` copied to the new tree's root ran the new tree's game on both sides: "the same", code 0, where this folder's own script said DIFFERS on the same road. `its_own_game` asks with `-c` and cannot see it.
- Least mend: refuse a script whose folder holds a `freesail`, or make the check from the script's own folder.

**S3. `scud_warning.py` prints the worst strain beside another warning's words.** (run)
- "the most strain 2.27 of its rating: Fore yard working under the press of sail ..." gives the first warning's text, whose own ratio is 1.26. The 2.27 belongs to "The fore mast and yard bending like whips ... she will carry them away". A reader of fault 233 would think the mild line was said at 2.27.
- Least mend: print the text of the warning with the greatest ratio, or label the text "the first".

**S4. `midserve.py --beside X` takes X out of the count where a refusal names it too.** (run)
- `--orders "box her off"` gave "3 roads named, 3 served"; with `--beside "wear ship"` added, "2 roads named, 2 served". A named road that fails would also leave the "not:" list.
- Least mend: count a road unless "not named" is all that names it.

# MAYS

1. `--out` file names can collide: `xebec --ports cadiz` and `xebec --ports 'cadiz'` write one file, the later over the earlier, without a word (run). A very long road would exceed a file name's length (read).
2. An unclosed quote in a road ends in a traceback; with `--out`, files already written stay (run).
3. An empty or truncated file is kept in `--out` for a road NOT WHOLE, with no mark in it (run).
4. The page does not say how long a road takes. Here: `midserve.py` 132 s, `midwork.py` on the polacre 272 s and 670 KB of output, `astray.py` on the brig 264 s, on a loaded machine.
5. The page gives no whole command for `berths.py` or `astray.py`, and does not name the control ship for `astray.py`; `--help` does both.

# THE TERMS

| Term | Found |
|---|---|
| Only reads and prints | **Kept.** The only write in the folder is `two_trees.py --out`, `old-NAME.txt` and `new-NAME.txt` directly in the folder given; slashes in a road become `_`, and `../../x` stayed inside. An audit hook on file writes, removals, subprocesses and sockets logged nothing for the eight direct script runs, and my copy's files had the same sums after as before. |
| `two_trees.py`'s subprocess | This Python, an argument list and no shell, in each tree's root, with the tree on PYTHONPATH. It runs `-c "import freesail; ..."` (60 s limit), then the script with the road's arguments (1,800 s unless `--limit`). A road cannot change the program run. The script argument may be any Python file, by design, and what that file does is the caller's affair. The limit works: `--limit 3` gave NOT WHOLE and 2. |
| The game's state on disk | **None changed.** With an empty home folder, nothing was put in it. No save, setting or consent record is touched. |
| Network, an agent program, a model | None, by reading and by the audit log. |
| Linted | **Kept.** At the pinned 0.15.8 and at the machine's 0.16.9, `ruff check` and `ruff format --check` are clean on the folder and the test; at 0.15.8 on the whole tree too. |
| A small test each, in the fast tier | Each has one, with no slow mark. What they check is too little: M2. |
| No path of a machine, no save | **Kept,** by search and by reading. |
| A page | There, and good; see S1 and M1. |

# DO THEY MEASURE WHAT THE PAGE SAYS

| Run | Printed | True measure? |
|---|---|---|
| `scud_warning.py xebec --seed 2 --gusts 0.3 --knots 45` | 1,067 warnings, every 3 s, 358 crossings, 2.27; shift refused; two points to starboard, 0 | Yes, the builder's figures exactly. My own count from the log also gave 1,067. But S3 |
| the same, `--knots 40` | 630, every 4 s; shift taken, then 9 | Yes, the same as the builder's |
| `scud_warning.py xebec --seed 7 --knots 45` | 0; 165 off | Yes, the same |
| `midserve.py xebec --knots 45 --gusts 0.3 --seed 2` | 73 roads named, 73 served | Of the roads it reads, yes; not of all named: M1 |
| `midwork.py polacre --state "" --state "take in the jib; take in the mizen"` | 600 orders, each with its lines | Yes; 60 states of 10 orders |
| `astray.py xebec --knots 40` | on record 0, told 0 | Yes |
| `astray.py brig --knots 35` | on record 22 of 36, told 34 | Yes, the control differs |
| `berths.py xebec merchant-xebec` | Dartmouth 638, Morlaix 61, Lisbon 125, Oporto 623 for both | Yes; it bears out the stale 667 in `test_laid_afloat.py` |
| `two_trees.py`, stage and copy, two roads | the same, 0 | Yes |
| `two_trees.py`, a change planted in the copy | DIFFERS, 1 | Yes |
| `two_trees.py`, a folder with no game | refused, in words | Yes |

# THE TESTS

- The command as asked, but with the project's own `-q` taken out so that the counts show: 15 passed in 21.4 s, one worker, other runs beside it. The longest: `astray` 5.5 s, `berths` 5.0 s, `midserve` 4.0 s.
- In reverse order: 15 passed, 22.9 s. On two workers: 15 passed, 24.9 s.
- Speed, order, leftovers: none found. Every count is in the game's seconds; the only real clocks are the 60 s and 1,800 s limits. The one test that writes uses its own temporary folder.
- The page alone is enough to run each script with its `--help`, but for S1.
- The disk was full from about 01:14 to 01:16 UTC, during my first round of planted faults. I ran that round again after it, all but the PYTHONPATH fault, with the same outcomes and no disk error. That one was caught late in the first round and not run again. `midserve.py` ended and `midwork.py` began within that time; both ended in 0 with whole output, and I did not repeat them.

# NOT CHECKED

- The page's old build 21d38e8c, and the report's comparisons across it (25 and 26 lines; 299 tellings; 926 of 927).
- The merchant xebec's 73 of 74 at 45 knots, seed 2.
- The builder's own 18 faults.
- Windows, a Mac, and the cloud's run.
- The rest of the suite beside these tests.
- Every refusal in the game against `orders_named`: a probe of four ships and a search of the source, no more.
